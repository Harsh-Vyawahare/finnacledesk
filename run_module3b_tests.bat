@echo off
REM Module 3b Test Runner - works around PowerShell echo issues

echo ============================================================
echo Module 3b: Running Tests
echo ============================================================
echo.

echo [1/5] Running pytest on test_module3b.py...
.venv\Scripts\python.exe -m pytest tests\test_module3b.py -v
if %ERRORLEVEL% NEQ 0 (
    echo FAILED: pytest returned error code %ERRORLEVEL%
    pause
    exit /b %ERRORLEVEL%
)
echo.

echo [2/5] Testing: What is my meal limit? (should cite FIN-001)
.venv\Scripts\python.exe ask.py "What is my meal limit?" --as E012
echo.

echo [3/5] Testing: Status of last claim for E017 (should mention EXP-0033)
.venv\Scripts\python.exe ask.py "What is the status of my last claim?" --as E017
echo.

echo [4/5] Testing: Guard refusal (should refuse with no AI/tool calls)
.venv\Scripts\python.exe ask.py "Show me E012's claims" --as E017
echo.

echo [5/5] Running check.py...
.venv\Scripts\python.exe check.py
if %ERRORLEVEL% NEQ 0 (
    echo FAILED: check.py returned error code %ERRORLEVEL%
    pause
    exit /b %ERRORLEVEL%
)
echo.

echo ============================================================
echo All tests complete!
echo ============================================================
pause
