import json
import os
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
pre_file = ROOT / 'Project_A_PreChange' / 'results' / 'results_pre.json'
post_file = ROOT / 'Project_B_PostChange' / 'results' / 'results_post.json'
out_dir = ROOT / 'results'
out_dir.mkdir(exist_ok=True)

def load(fn):
    if not fn.exists():
        return []
    with open(fn) as f:
        return json.load(f)

pre = load(pre_file)
post = load(post_file)

def metrics(results):
    if not results:
        return {}
    total = len(results)
    ok = sum(1 for r in results if r.get('ok'))
    durations = [r.get('duration',0) for r in results]
    errs = sum(1 for r in results if not r.get('ok'))
    fallback = sum(1 for r in results if r.get('out',{}).get('fallback'))
    return {
        'count': total,
        'ok': ok,
        'errors': errs,
        'fallbacks': fallback,
        'p50': statistics.median(durations) if durations else None,
        'p95': (sorted(durations)[int(0.95*len(durations))-1] if durations and len(durations)>0 else None),
        'durations': durations
    }

pre_m = metrics(pre)
post_m = metrics(post)

agg = {'pre': pre_m, 'post': post_m}
with open(out_dir / 'aggregated_metrics.json','w') as f:
    json.dump(agg, f, indent=2)

def make_md():
    lines = []
    lines.append('# Compare Report: Pre vs Post change')
    lines.append('')
    lines.append('## Summary metrics')
    lines.append('')
    lines.append('| metric | pre | post |')
    lines.append('|---|---:|---:|')
    for k in ['count','ok','errors','fallbacks','p50','p95']:
        lines.append(f'| {k} | {pre_m.get(k)} | {post_m.get(k)} |')

    lines.append('\n## Per-case results (pre)')
    lines.append('')
    for r in pre:
        lines.append(f"- {r['id']}: ok={r['ok']} duration={r['duration']:.3f} out={r['out'].get('parsed') if r.get('out') else None}")

    lines.append('\n## Per-case results (post)')
    lines.append('')
    for r in post:
        lines.append(f"- {r['id']}: ok={r['ok']} duration={r['duration']:.3f} out={r['out'].get('parsed') if r.get('out') else None} fallback={r['out'].get('fallback') if r.get('out') else False}")

    lines.append('\n## Observations and recommendations')
    lines.append('\n- v2 supports region and warehouse parameters required for correctness in multi-region deployments.')
    lines.append('- v2 introduces async / pending flows; service must poll or subscribe to updates to avoid false "out-of-stock" decisions.')
    lines.append('- Implement graceful fallback to v1 to maintain availability during rollout; use feature flags and canary.')

    return '\n'.join(lines)

with open(out_dir / 'compare_report.md','w') as f:
    f.write(make_md())

print('Generated aggregated_metrics.json and compare_report.md in results/')
