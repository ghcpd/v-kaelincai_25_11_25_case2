#!/usr/bin/env python3
import json, os

def percent_change(before, after):
    try:
        return (float(before) - float(after)) / float(before) * 100.0
    except Exception:
        return None

root = os.getcwd()
pre_path = os.path.join(root,'Project_A_PreImprove_UI','results','results_pre.json')
post_path = os.path.join(root,'Project_B_PostImprove_UI','results','results_post.json')
outpath = os.path.join(root,'compare_report.md')

with open(pre_path) as f: pre = json.load(f)
with open(post_path) as f: post = json.load(f)

thresholds = {'modal_load_ms': 30, 'task_create_ms': 20, 'title_visible_bool': 95}

lines = ['# Compare Report\n','## Executive Summary\n']
lines.append('This report compares pre-improvement (Project A) and post-improvement (Project B) metrics for the Create Task modal.\n')

lines.append('### Success thresholds\n')
lines.append('* modal_load_ms reduced by >=30%\n')
lines.append('* task_create_ms reduced by >=20%\n')
lines.append('* title first-field visibility >=95%\n')

lines.append('\n## Per Case Metrics\n')
for cid, p in pre.items():
    q = post.get(cid, {})
    lines.append(f'### {cid}\n')
    lines.append('|Metric|Pre|Post|% Change|Pass?|\n')
    lines.append('|---|---:|---:|---:|---:|\n')
    for m in ['modal_load_ms','title_visible_ms','task_create_ms']:
        pre_v = p.get(m)
        post_v = q.get(m)
        pct = percent_change(pre_v, post_v) if pre_v and post_v else None
        pass_str = 'N/A'
        if m=='modal_load_ms' and pct is not None:
            pass_str = 'PASS' if pct >= thresholds['modal_load_ms'] else 'FAIL'
        elif m=='task_create_ms' and pct is not None:
            pass_str = 'PASS' if pct >= thresholds['task_create_ms'] else 'FAIL'
        elif m=='title_visible_ms' and pct is not None:
            pass_str = 'PASS' if (100 - pct) >= thresholds['title_visible_bool'] else 'FAIL'
        lines.append(f'|{m}|{pre_v}|{post_v}|{(f"{pct:.2f}%" if pct is not None else "-")}|{pass_str}|\n')

lines.append('\n## Summary & Recommendations\n')
lines.append('* Improvements should be gradually rolled out with telemetry and A/B tests.\n')
lines.append('* Monitor ARIA/accessibility changes and run axe-core checks in CI.\n')

with open(outpath, 'w') as f:
    f.writelines(lines)
print('Wrote', outpath)
