import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
PRE_PROJ = ROOT / "Project_A_PreChange"
POST_PROJ = ROOT / "Project_B_PostChange"
RESULTS_ROOT = ROOT / "results"
RESULTS_ROOT.mkdir(exist_ok=True)


def run_tests_pytest(project_dir: Path, test_path: Path):
    print(f"[run_all] Running pytest {test_path}")
    subprocess.run([sys.executable, "-m", "pytest", str(test_path)], cwd=project_dir, check=True)


def load_json(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    # Ensure dependencies are present (optional); assume user installed from root requirements
    pre_test = Path("tests") / "test_pre_change.py"
    post_test = Path("tests") / "test_post_change.py"

    run_tests_pytest(PRE_PROJ, pre_test)
    run_tests_pytest(POST_PROJ, post_test)

    pre_results_path = PRE_PROJ / "results" / "results_pre.json"
    pre_metrics_path = PRE_PROJ / "results" / "metrics_pre.json"
    post_results_path = POST_PROJ / "results" / "results_post.json"
    post_metrics_path = POST_PROJ / "results" / "metrics_post.json"

    # Copy to root results
    shutil.copy(pre_results_path, RESULTS_ROOT / "results_pre.json")
    shutil.copy(post_results_path, RESULTS_ROOT / "results_post.json")

    pre_metrics = load_json(pre_metrics_path)
    post_metrics = load_json(post_metrics_path)

    aggregated = {
        "pre": pre_metrics,
        "post": post_metrics,
    }
    with open(RESULTS_ROOT / "aggregated_metrics.json", "w", encoding="utf-8") as f:
        json.dump(aggregated, f, indent=2)

    # Generate compare report
    compare_report_path = ROOT / "compare_report.md"
    compare_content = render_report(pre_metrics, post_metrics)
    compare_report_path.write_text(compare_content, encoding="utf-8")
    print(f"[run_all] Report written to {compare_report_path}")


def render_report(pre, post) -> str:
    def fmt_latency(m):
        lat = m.get("latency_ms", {}) if m else {}
        return lat.get("p50"), lat.get("p95"), lat.get("min"), lat.get("max")

    pre_p50, pre_p95, pre_min, pre_max = fmt_latency(pre)
    post_p50, post_p95, post_min, post_max = fmt_latency(post)

    pre_acc = (pre.get("passes", 0) / pre.get("cases", 1)) if pre else 0
    post_acc = (post.get("passes", 0) / post.get("cases", 1)) if post else 0

    post_retries = post.get("retries", {}) if post else {}
    post_polls = post.get("polls", {}) if post else {}
    post_fallbacks = post.get("fallbacks", 0) if post else 0

    # Simple bar chart rendering for latencies
    def bar(v, scale=1.0):
        if v is None:
            return ""
        length = int((v / scale)) if scale else 0
        return "█" * min(length, 50)

    scale = max([v for v in [pre_p95, post_p95, pre_max, post_max] if v is not None] or [100])
    scale = max(scale, 1)

    def fmt(v):
        return f"{v:.1f}" if v is not None else "n/a"

    report = f"""
# Feature & Improvement – API Change Comparison

## ✅ Summary
 - Pre-change accuracy: **{pre.get('passes',0)}/{pre.get('cases',0)} ({pre_acc:.0%})**
 - Post-change accuracy: **{post.get('passes',0)}/{post.get('cases',0)} ({post_acc:.0%})**
 - Latency (p50/p95 ms): **pre {fmt(pre_p50)}/{fmt(pre_p95)}**, **post {fmt(post_p50)}/{fmt(post_p95)}**
- Post-change fallbacks: **{post_fallbacks}**

## 📊 Latency Comparison
| Metric | Pre (ms) | Post (ms) |
|--------|----------|-----------|
| p50    | {fmt(pre_p50)} | {fmt(post_p50)} |
| p95    | {fmt(pre_p95)} | {fmt(post_p95)} |
| min    | {fmt(pre_min)} | {fmt(post_min)} |
| max    | {fmt(pre_max)} | {fmt(post_max)} |

```
pre  p50 {bar(pre_p50, scale)}
pre  p95 {bar(pre_p95, scale)}
post p50 {bar(post_p50, scale)}
post p95 {bar(post_p95, scale)}
```

## 🔁 Retries & Polling (Post)
- Avg retries: **{post_retries.get('avg',0):.2f}**, max retries: **{post_retries.get('max',0)}**
- Avg polls: **{post_polls.get('avg',0):.2f}**, max polls: **{post_polls.get('max',0)}**
- Fallbacks invoked: **{post_fallbacks}**

## 🧪 Notes
- Pending handling: post-change polls up to configurable `max_poll_attempts` with `poll_interval`.
- Fallback: enabled when v2 errors/timeout; leverages v1.
- Error handling: input validation returns `status=error` without hitting upstreams.

## 🚀 Rollout Recommendations
- Deploy with feature flag to toggle v2/v1.
- Canary by region/warehouse group; monitor latency p95 and fallback rate.
- Add circuit breaker around v2 when error rate > threshold.
- Expand monitoring: log `availabilityStatus`, polling attempts, fallback triggers.

## ⚠️ Limitations
- Mocks approximate network latency; real-world variance not fully captured.
- Webhook/eventual consistency flows not modeled; only polling.
- No TLS or auth simulated.
"""
    return report


if __name__ == "__main__":
    main()
