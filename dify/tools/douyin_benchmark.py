from collections.abc import Generator
from typing import Any

import requests
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from linkdigest_client import LinkDigestClient, LinkDigestError


class DouyinBenchmarkTool(Tool):
    """抖音对标 · Douyin creator benchmark (POST /api/v1/benchmark, 2026-12-17): one creator's
    videos read in full, each opening with a link to the second, opening formats, cadence,
    the 对标 report and three next-video ideas with shot-by-shot scripts.
    Start with `creator`; if it is still running, call again with `benchmark_id`."""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        api_key = str(self.runtime.credentials.get("api_key") or "").strip()
        creator = str(tool_parameters.get("creator") or "").strip()
        benchmark_id = str(tool_parameters.get("benchmark_id") or "").strip()
        try:
            videos = int(tool_parameters.get("videos") or 8)
        except (TypeError, ValueError):
            videos = 8
        videos = min(max(videos, 3), 20)
        dry_run = tool_parameters.get("dry_run") in (True, "true", "True", 1, "1")

        if not api_key:
            yield self.create_text_message("LinkDigest API key is not configured")
            return
        if not creator and not benchmark_id:
            yield self.create_text_message("Give a 抖音 creator (profile link, one of their video links, or their name) to start, or a benchmark_id to fetch one")
            return

        client = LinkDigestClient(api_key)
        try:
            out = client.benchmark_result(benchmark_id) if benchmark_id else client.benchmark(creator, videos, dry_run)
        except LinkDigestError as exc:
            # The API's own words: no such creator, too few videos, or the credits and pay link.
            yield self.create_text_message(f"LinkDigest: {exc}")
            return
        except requests.RequestException:
            yield self.create_text_message("Could not reach linkdigest.dev")
            return

        if dry_run and not benchmark_id:
            yield self.create_json_message(out)
            yield self.create_text_message(f"Price check only, nothing was spent: {out}")
            return
        status = out.get("status")
        bid = out.get("benchmark_id")
        if status == "done":
            yield self.create_text_message(out.get("markdown") or "")
        elif status == "failed":
            yield self.create_text_message(f"LinkDigest: the benchmark did not finish; a report that was not written was not charged.\n\n{out.get('markdown') or ''}")
        else:
            yield self.create_text_message(
                f"Benchmark {bid} is still running ({status}). New videos take a few minutes to read. "
                f"Call this tool again with benchmark_id={bid} to get the report."
            )
        yield self.create_json_message({"benchmark_id": bid, "status": status})
