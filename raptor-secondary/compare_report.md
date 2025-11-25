
# Feature & Improvement – API Change Comparison

## ✅ Summary
 - Pre-change accuracy: **5/5 (100%)**
 - Post-change accuracy: **5/5 (100%)**
 - Latency (p50/p95 ms): **pre 67.2/1756.6**, **post 220.8/3359.7**
- Post-change fallbacks: **1**

## 📊 Latency Comparison
| Metric | Pre (ms) | Post (ms) |
|--------|----------|-----------|
| p50    | 67.2 | 220.8 |
| p95    | 1756.6 | 3359.7 |
| min    | 14.9 | 0.0 |
| max    | 2069.7 | 3666.2 |

```
pre  p50 
pre  p95 
post p50 
post p95 
```

## 🔁 Retries & Polling (Post)
- Avg retries: **0.20**, max retries: **1**
- Avg polls: **0.20**, max polls: **1**
- Fallbacks invoked: **1**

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
