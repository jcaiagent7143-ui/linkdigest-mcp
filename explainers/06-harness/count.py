"""The honest numbers: the same model, the same job, four ways, many times.

    AI="ollama run qwen3" python count.py 10
"""
import csv, json, os, re, shutil, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import harness

HERE = Path(__file__).parent
JOB, RIGHT = HERE / "jobs/bills", json.loads((HERE / "right.json").read_text())


def marks(folder):
    """Against the right table: is every line right, and the total?"""
    try:
        rows = [r for r in csv.reader((folder / "bills.csv").read_text().splitlines()) if r]
        got = {r[0]: (r[1], round(float(r[3]) * 100)) for r in rows[1:-1]}
        lines = sum(got.get(n) == (t["date"], t["cents"]) for n, t in RIGHT.items())
        return lines, len(rows) - 2 == len(RIGHT), round(float(rows[-1][3]) * 100) == sum(t["cents"] for t in RIGHT.values())
    except Exception:
        return 0, False, False


def once(way):
    with tempfile.TemporaryDirectory() as tmp:
        job, log, t = Path(tmp) / "bills", [], time.time()
        shutil.copytree(JOB, job)
        (job / "files/bills.csv").unlink(missing_ok=True)
        if way in ("chat", "paste"):
            text = (job / "task.md").read_text()
            if way == "paste":
                text += "\n\n" + "\n".join(f"--- {p.name}\n{p.read_text()}" for p in sorted((job / "files").glob("bill-*.txt")))
            answer = harness.ask(text + "\nAnswer with the contents of bills.csv only.")
            log.append(answer)
            (job / "files/bills.csv").write_text(re.sub(r"^```\w*$", "", answer, flags=re.M).strip() + "\n")
            steps = 1
        else:
            steps = harness.run(job, checked=way == "check", say=log.append)
        lines, count, total = marks(job / "files")
        table = job / "files/bills.csv"
        return {"way": way, "lines": lines, "right": lines == len(RIGHT) and count and total, "total": total, "steps": steps, "seconds": round(time.time() - t), "log": log, "csv": table.read_text() if table.exists() else ""}


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    ways = sys.argv[2:] or ["chat", "paste", "tools", "check"]
    kept = HERE / "runs.jsonl"  # every run is kept; the numbers below are over all of them
    have = [json.loads(line)["way"] for line in kept.read_text().splitlines()] if kept.exists() else []
    with ThreadPoolExecutor(int(os.environ.get("AT_ONCE", 2))) as pool, kept.open("a") as out:
        for job in as_completed([pool.submit(once, w) for k in range(n) for w in ways if k >= have.count(w)]):
            try:
                r = job.result()
            except SystemExit as problem:  # the service said no: that is not a mistake of the model, so it is not counted
                print("  not counted:", problem, flush=True)
                continue
            out.write(json.dumps(r) + "\n")
            out.flush()
            print(f"  {r['way']:<6} lines {r['lines']:2}/24  total {'right' if r['total'] else 'wrong'}  steps {r['steps']}  {r['seconds']} s", flush=True)
    runs = [json.loads(line) for line in kept.read_text().splitlines()]
    for w in ways:
        mine = [r for r in runs if r["way"] == w]
        print(f"{w:<6} all right {sum(r['right'] for r in mine):2} of {len(mine)}   total right {sum(r['total'] for r in mine):2}   lines right {sorted(r['lines'] for r in mine)}   steps {sorted(r['steps'] or 99 for r in mine)}   seconds {sorted(r['seconds'] for r in mine)[len(mine)//2]}")
