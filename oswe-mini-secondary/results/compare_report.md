# Compare Report: Pre vs Post change

## Summary metrics

| metric | pre | post |
|---|---:|---:|
| count | 5 | 5 |
| ok | 5 | 5 |
| errors | 0 | 0 |
| fallbacks | 0 | 0 |
| p50 | 0.013610363006591797 | 0.028925418853759766 |
| p95 | 0.01562047004699707 | 1.0801653861999512 |

## Per-case results (pre)

- case_normal: ok=True duration=0.006 out={'sku': 'ABC123', 'available': True, 'quantity': 12, 'note': 'v1'}
- case_zero: ok=True duration=0.014 out={'sku': 'ZERO', 'available': False, 'quantity': 0, 'note': 'v1'}
- case_error: ok=True duration=0.016 out=None
- case_timeout: ok=True duration=2.031 out=None
- case_reserve: ok=True duration=0.003 out={'sku': 'RESERVE', 'available': True, 'quantity': 2, 'note': 'v1'}

## Per-case results (post)

- case_normal_v2: ok=True duration=0.029 out={'sku': 'ABC123', 'available': True, 'quantity': 12, 'note': 'v2-confirmed'} fallback=False
- case_zero_v2: ok=True duration=0.025 out={'sku': 'ZERO', 'available': False, 'quantity': 0, 'note': 'v2-confirmed'} fallback=False
- case_pending_v2: ok=True duration=1.080 out={'sku': 'PENDING_SKU', 'available': True, 'quantity': 5, 'note': 'v2-confirmed-after-poll'} fallback=False
- case_invalid_v2: ok=True duration=0.016 out=None fallback=False
- case_timeout_v2: ok=True duration=3.044 out=None fallback=None

## Observations and recommendations

- v2 supports region and warehouse parameters required for correctness in multi-region deployments.
- v2 introduces async / pending flows; service must poll or subscribe to updates to avoid false "out-of-stock" decisions.
- Implement graceful fallback to v1 to maintain availability during rollout; use feature flags and canary.