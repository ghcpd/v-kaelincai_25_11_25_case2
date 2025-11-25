# Compare Report
## Executive Summary
This report compares pre-improvement (Project A) and post-improvement (Project B) metrics for the Create Task modal.
### Success thresholds
* modal_load_ms reduced by >=30%
* task_create_ms reduced by >=20%
* title first-field visibility >=95%

## Per Case Metrics
### normal
|Metric|Pre|Post|% Change|Pass?|
|---|---:|---:|---:|---:|
|modal_load_ms|11|None|-|N/A|
|title_visible_ms|None|None|-|N/A|
|task_create_ms|None|None|-|N/A|
### heavy_data
|Metric|Pre|Post|% Change|Pass?|
|---|---:|---:|---:|---:|
|modal_load_ms|4|None|-|N/A|
|title_visible_ms|None|None|-|N/A|
|task_create_ms|None|None|-|N/A|
### slow_network
|Metric|Pre|Post|% Change|Pass?|
|---|---:|---:|---:|---:|
|modal_load_ms|3|None|-|N/A|
|title_visible_ms|None|None|-|N/A|
|task_create_ms|None|None|-|N/A|
### malformed_inputs
|Metric|Pre|Post|% Change|Pass?|
|---|---:|---:|---:|---:|
|modal_load_ms|4|None|-|N/A|
|title_visible_ms|None|None|-|N/A|
|task_create_ms|None|None|-|N/A|
### accessibility
|Metric|Pre|Post|% Change|Pass?|
|---|---:|---:|---:|---:|
|modal_load_ms|4|None|-|N/A|
|title_visible_ms|None|None|-|N/A|
|task_create_ms|None|None|-|N/A|

## Summary & Recommendations
* Improvements should be gradually rolled out with telemetry and A/B tests.
* Monitor ARIA/accessibility changes and run axe-core checks in CI.
