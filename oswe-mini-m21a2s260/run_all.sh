@echo off
echo Starting pre-improvement test
cd Project_A_PreImprove_UI
start /B setup.sh
timeout /t 3 >nul
.venv\Scripts\python.exe server\server.py >..\shared\logs_pre.txt 2>&1 &
timeout /t 1 >nul
.venv\Scripts\python.exe -m pytest -q Project_A_PreImprove_UI/tests/test_pre_pytest.py
cd ..
echo Starting post-improvement test
cd Project_B_PostImprove_UI
start /B setup.sh
timeout /t 3 >nul
.venv\Scripts\python.exe server\server.py >..\shared\logs_post.txt 2>&1 &
timeout /t 1 >nul
.venv\Scripts\python.exe -m pytest -q Project_B_PostImprove_UI/tests/test_post_pytest.py
cd ..
echo Aggregating results
copy Project_A_PreImprove_UI\results\results_pre.json shared\results_pre.json
copy Project_B_PostImprove_UI\results\results_post.json shared\results_post.json
echo Compare report is written to shared\compare_report.md
