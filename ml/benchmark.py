"""Sequential synthetic benchmark. Run from ml with the local venv."""
import argparse
import hashlib
import json
import math
import random
import re
import resource
import subprocess
import time
from http.client import HTTPConnection
from pathlib import Path

import router
import prompt_v2
import prompt_v3

PROMPTS = {"v1": router.SYSTEM, "v2": prompt_v2.SYSTEM, "v3": prompt_v3.SYSTEM}

MODEL = "qwen3.5:4b"
MODELS = (MODEL, "qwen3.5:2b", "gemma4:e2b", "ministral-3:8b-instruct-2512-q4_K_M")
OPTIONS = dict(seed=42, temperature=0, num_predict=512, num_ctx=4096)
DATA = router.ROOT / "development.jsonl"
LOCAL = router.ROOT / ".venv"


def api(path, payload=None):
    conn = HTTPConnection("127.0.0.1", 11434, timeout=180)
    try:
        conn.request("POST" if payload else "GET", "/api/" + path,
                     json.dumps(payload) if payload else None, {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"{path} HTTP {response.status}")
        return json.loads(response.read())
    finally:
        conn.close()


def chat(ctx, model=MODEL, constrained=False, prompt="v1"):
    messages = router.messages(ctx)
    messages[0]["content"] = PROMPTS[prompt]
    result = api("chat", dict(model=model, messages=messages,
                              options=OPTIONS, stream=False, think=False, format=router.SCHEMA if constrained else "json"))
    msg = result["message"]
    if msg.get("thinking") or "<think>" in msg["content"]:
        raise RuntimeError("Unexpected thinking output")
    return msg["content"], result.get("done_reason")


def rules(ctx):
    msg = ctx["messages"][-1]
    s = msg["text"].lower().strip()
    def answer(route, tool=None, **args):
        return json.dumps(dict(route=route, tool=tool, arguments=args))

    if not re.match(r"^(hey )?kitty\s+\w", s):
        return answer("ignore")
    if re.search(r"\b(limit|online|buy|recurring|item|subscribe)\b", s):
        return answer("fallback")
    for pattern, tool in [(r"spend|recap", "spending_summary"),
                          (r"who owes", "net_debts"), (r"settle", "settle_up")]:
        if re.search(pattern, s):
            return answer("tool", tool)
    if re.search(r"\b(split|divide)\b", s):
        amounts = re.findall(r"\$(\d+)(?:\.(\d{2}))?(?![\d.,])", s)
        if (len(amounts) == 1 and " my " in s and "equally" in s
                and re.search(r"\b(everyone|all of us|us three|all three)\b", s)
                and ("three" not in s or len(ctx["members"]) == 3)):
            dollars, cents = amounts[0]
            total = int(dollars)*100 + int(cents or 0)
            if total and len(ctx["members"]) >= 2:
                return answer("tool", "propose_reimbursement", payer=msg["sender"],
                              participants=sorted(ctx["members"]), amount_cents=total)
        return answer("clarify")
    return answer("conversation")


def run(model, limit, constrained=False, data=DATA, prompt="v1"):
    data = Path(data).resolve()
    name = (model + ("-schema" if constrained else "") +
            (f"-{data.stem}" if data != DATA else "") +
            (f"-prompt-{prompt}" if prompt != "v1" else ""))
    rows = router.dataset(data)
    ids = list(range(1, len(rows)+1))
    if limit:
        ids = random.Random(OPTIONS["seed"]).sample(ids, limit)
    rows = [rows[i-1] for i in ids]
    system = PROMPTS[prompt]
    report = dict(model=model, constrained=constrained, prompt_version=prompt, ids=ids, data_file=data.name,
                  data_sha256=hashlib.sha256(data.read_bytes()).hexdigest(),
                  prompt_sha256=hashlib.sha256(system.encode()).hexdigest(),
                  seed=OPTIONS["seed"], retries=0)
    sizes = []
    rss = []
    if model in MODELS:
        show = api("show", {"model": model})
        digest = next(m["digest"] for m in api("tags")["models"] if m["name"] == model)
        report.update(version=api("version")["version"], digest=digest, options=OPTIONS,
                      quantization=show["details"]["quantization_level"], think=False,
                      capabilities=show["capabilities"])
    start = time.perf_counter()
    with (LOCAL / f"{name}.jsonl").open("w") as log:
        def timed(ctx, i):
            t = time.perf_counter()
            raw, reason = chat(ctx, model, constrained, prompt) if model in MODELS else (rules(ctx), "stop")
            ms = (time.perf_counter()-t)*1000
            if model in MODELS:
                sizes.append(next(m["size"] for m in api("ps")["models"] if m["digest"] == digest))
                processes = subprocess.check_output(["ps", "-axo", "rss=,comm="], text=True)
                rss.append(sum(int(line.split()[0])*1024 for line in processes.splitlines()
                               if line.split() and line.split()[-1].split("/")[-1] == "ollama"))
            print(json.dumps(dict(line=i, raw=raw, done_reason=reason, ms=ms)), file=log, flush=True)
            return (raw if reason == "stop" else ""), ms

        first, latency = timed(rows[0]["input"], ids[0])
        try:
            router.check(json.loads(first), rows[0]["input"]["members"])
            report["warmup_valid"] = True
        except (ValueError, TypeError, router.ValidationError):
            report["warmup_valid"] = False
        print("Warmup valid", report["warmup_valid"], latency, flush=True)
        report["warmup_ms"] = latency
        times = []
        lines = iter(ids)
        def measured(ctx):
            raw, ms = timed(ctx, next(lines))
            times.append(ms)
            return raw

        report.update(router.score(rows, measured))
    report.update(seconds=time.perf_counter()-start, peak_model_bytes=max(sizes, default=None),
                  sampled_ollama_rss_bytes=max(rss, default=None),
                  mac_client_peak_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  warm_p50_ms=sorted(times)[math.ceil(.5*len(times))-1],
                  warm_p95_ms=sorted(times)[math.ceil(.95*len(times))-1])
    report["missed_lines"] = [ids[i-1] for i in report["missed_lines"]]
    print(json.dumps(report, indent=2))
    (LOCAL / f"{name}.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("model", choices=["rules", *MODELS])
    parser.add_argument("--limit", type=int, choices=range(1, 51))
    parser.add_argument("--schema", action="store_true")
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--prompt", choices=PROMPTS, default="v1")
    args = parser.parse_args()
    run(args.model, args.limit, args.schema, args.data, args.prompt)
