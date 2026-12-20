"""A thin client for the hosted LinkDigest REST API.

This plugin runs nothing locally. Every request goes to https://linkdigest.dev
with the user's own API key; the engine, the media fetch, the transcription and
the image reading all happen there. That is why the package is small and why
the only network domain in the manifest is linkdigest.dev.

Two shapes the API can answer with, both handled here:

- 200 with the digest. Cached links come back in about a second.
- 202 with a job id. Long media exceeds a single request (the site's edge caps
  origin responses at ~30 s, and a 17-image Xiaohongshu note takes ~120 s), so
  the API hands back a job to poll. This client polls until the digest is
  ready or a deadline passes.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import requests

BASE_URL = "https://linkdigest.dev"
# The poll endpoint tells us how long to wait; this is the fallback and floor.
POLL_SECONDS = 10
# Measured: 119 s for a 17-image Xiaohongshu note, ~150-170 s for a long Douyin
# video. Leave headroom, but do not sit on a hung job forever.
DEADLINE_SECONDS = 210
# A radar (POST /api/v1/radar) usually takes 10-20 minutes; a Dify tool waits
# this long, then answers with the started run's id to fetch later.
RADAR_WAIT_SECONDS = 100
# A 抖音 benchmark takes ~35 s on videos already read, minutes on new ones; same idea.
BENCHMARK_WAIT_SECONDS = 150


class LinkDigestError(Exception):
    """A response the caller should show to the user as-is."""

    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


@dataclass
class Digest:
    """Either structured JSON or a Markdown document, never both."""

    json: dict[str, Any] | None
    markdown: str | None
    cached: bool
    credits: int | None


class LinkDigestClient:
    def __init__(self, api_key: str, base_url: str = BASE_URL, session: requests.Session | None = None):
        self._key = api_key.strip()
        self._base = base_url.rstrip("/")
        self._s = session or requests.Session()

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._key}", "Accept": "application/json, text/markdown"}

    def check_key(self) -> None:
        """Validate the key without spending a credit.

        The poll endpoint authenticates before it looks up the job, so a bad key
        is a 401 and a good key is anything else. No digest is started.
        """
        r = self._s.get(f"{self._base}/api/v1/digest/credential-check", headers=self._headers(), timeout=20)
        if r.status_code == 401:
            raise LinkDigestError("invalid API key — issue one at https://linkdigest.dev/signin?ref=dify&next=/app/keys", 401)

    def digest(
        self,
        url: str,
        fmt: str = "markdown",
        translate_to: str | None = None,
        breakdown: bool = False,
        insight: bool = False,
    ) -> Digest:
        body: dict[str, Any] = {"url": url, "format": fmt}
        if translate_to:
            # Optional; omitted entirely when unset so the API's cache key for
            # the plain digest is unaffected.
            body["translate_to"] = translate_to
        if breakdown:
            # 爆款拆解 (+1 credit): sent only when asked, for the same reason.
            body["breakdown"] = True
        if insight:
            # 消费者洞察 (+1 credit): sent only when asked, for the same reason.
            body["insight"] = True
        r = self._s.post(
            f"{self._base}/api/v1/digest",
            headers={**self._headers(), "Content-Type": "application/json"},
            json=body,
            timeout=40,
        )
        if r.status_code == 202:
            body = r.json()
            return self._poll(str(body["jobId"]), int(body.get("retryAfter") or POLL_SECONDS), fmt)
        return self._finish(r, fmt)

    def _poll(self, job_id: str, retry_after: int, fmt: str) -> Digest:
        deadline = time.monotonic() + DEADLINE_SECONDS
        wait = max(retry_after, POLL_SECONDS)
        while True:
            time.sleep(wait)
            r = self._s.get(
                f"{self._base}/api/v1/digest/{job_id}",
                params={"format": fmt},
                headers=self._headers(),
                timeout=40,
            )
            if r.status_code != 202:
                return self._finish(r, fmt)
            if time.monotonic() > deadline:
                raise LinkDigestError(
                    f"still processing after {DEADLINE_SECONDS}s; the job id is {job_id} — "
                    f"call again with that id, or the link is longer than this plan allows",
                    202,
                )
            wait = max(int(r.headers.get("Retry-After") or wait), POLL_SECONDS)

    def radar(self, topic: str, market: str = "cn", size: str = "quick", language: str = "zh-CN", wait_seconds: int = RADAR_WAIT_SECONDS) -> dict[str, Any]:
        """Start a 痛点雷达 (Pain-Point Radar, 2026-11-07) and wait up to
        `wait_seconds` for it. A run usually takes 10-20 minutes (its reads
        queue on the engine), longer than a Dify tool call may block, so the
        common answer is the started run: its radar_id, to fetch later with
        radar_result()."""
        r = self._s.post(
            f"{self._base}/api/v1/radar",
            headers={**self._headers(), "Content-Type": "application/json"},
            json={"topic": topic, "market": market, "size": size, "language": language},
            timeout=60,
        )
        if r.status_code not in (200, 202):
            self._finish(r, "json")  # raises with the API's own message (402 carries the pay link)
        started = r.json()
        radar_id = str(started.get("radar_id") or "")
        deadline = time.monotonic() + max(0, wait_seconds)
        summary = started
        while summary.get("status") not in ("done", "failed") and time.monotonic() < deadline:
            time.sleep(POLL_SECONDS)
            summary = self.radar_result(radar_id, markdown=False)
        return summary

    def benchmark(self, creator: str, videos: int = 8, dry_run: bool = False, wait_seconds: int = BENCHMARK_WAIT_SECONDS) -> dict[str, Any]:
        """Start a 抖音 对标 benchmark (POST /api/v1/benchmark, 2026-12-17) and wait up to
        `wait_seconds` for it. On videos already read it takes about 35 s; new videos take
        longer than a Dify call may block, so the answer may be the started run: its
        benchmark_id, to fetch later with benchmark_result()."""
        body: dict[str, Any] = {"creator": creator, "videos": videos, "wait": True}
        if dry_run:
            body["dry_run"] = True
        r = self._s.post(
            f"{self._base}/api/v1/benchmark",
            headers={**self._headers(), "Content-Type": "application/json"},
            json=body,
            timeout=60,
        )
        if r.status_code not in (200, 202):
            self._finish(r, "json")  # raises with the API's own message (402 carries the pay link)
        started = r.json()
        if dry_run:
            return started
        bid = str(started.get("benchmark_id") or "")
        deadline = time.monotonic() + max(0, wait_seconds)
        out = self.benchmark_result(bid)
        while out.get("status") not in ("done", "failed") and time.monotonic() < deadline:
            time.sleep(POLL_SECONDS)
            out = self.benchmark_result(bid)
        return out

    def benchmark_result(self, benchmark_id: str) -> dict[str, Any]:
        """One poll of a benchmark (each GET moves it one step). Returns
        {benchmark_id, status, markdown}; markdown is the whole report once done."""
        r = self._s.get(
            f"{self._base}/api/v1/benchmark/{benchmark_id}",
            params={"format": "md"},
            headers=self._headers(),
            timeout=70,
        )
        if r.status_code not in (200, 202):
            self._finish(r, "json")
        return {"benchmark_id": benchmark_id, "status": r.headers.get("X-Benchmark-Status") or ("done" if r.status_code == 200 else "running"), "markdown": r.text}

    def radar_result(self, radar_id: str, markdown: bool = False) -> dict[str, Any]:
        """One look at a radar: the summary JSON, plus its Markdown report when done and asked."""
        r = self._s.get(f"{self._base}/api/v1/radar/{radar_id}", headers=self._headers(), timeout=40)
        if r.status_code not in (200, 202):
            self._finish(r, "json")
        summary = r.json()
        if markdown and summary.get("status") == "done":
            md = self._s.get(f"{self._base}/api/v1/radar/{radar_id}", params={"format": "md"}, headers=self._headers(), timeout=40)
            if md.status_code == 200:
                summary["markdown"] = md.text
        return summary

    @staticmethod
    def _finish(r: requests.Response, fmt: str) -> Digest:
        if r.status_code == 401:
            raise LinkDigestError("invalid API key — issue one at https://linkdigest.dev/signin?ref=dify&next=/app/keys", 401)
        if r.status_code == 402:
            # The API says why (the free credits are spent, or this link costs
            # more than is left) and, when buying would help, gives a pay link
            # that opens checkout for this key's account with no sign-in.
            try:
                payload = r.json()
            except ValueError:
                payload = {}
            why = payload.get("error") or "out of credits"
            pay = payload.get("buy_url") or payload.get("subscribe_url") or "https://linkdigest.dev/pricing"
            raise LinkDigestError(f"{why} Pay here (no sign-in): {pay}", 402)
        if r.status_code == 429:
            raise LinkDigestError("rate limited; try again shortly", 429)
        if r.status_code >= 400:
            try:
                msg = r.json().get("error") or r.text
            except ValueError:
                msg = r.text
            # 502 is the API saying "the engine could not read this link": a
            # dead post, a blocked platform, a private account. Not a transport
            # failure, and the message names which.
            raise LinkDigestError(str(msg)[:500], r.status_code)

        ctype = r.headers.get("Content-Type", "")
        if fmt == "markdown" and "json" not in ctype:
            return Digest(json=None, markdown=r.text, cached=r.headers.get("X-Cached", "").lower() == "true", credits=None)
        body = r.json()
        return Digest(json=body, markdown=None, cached=bool(body.get("cached")), credits=body.get("credits"))
