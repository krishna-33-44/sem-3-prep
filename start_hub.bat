@echo off
setlocal
rem ---- change these two lines if your llama.cpp / model live somewhere else ----
set "LLAMA=C:\llm\llama.cpp\llama-server.exe"
set "MODEL=C:\llm\models\Qwen3.5-0.8B-Q4_K_M.gguf"

cd /d "%~dp0"
if not exist "%LLAMA%" (echo Cannot find %LLAMA% & pause & exit /b 1)
if not exist "%MODEL%" (echo Cannot find %MODEL% & pause & exit /b 1)
set "PY="
where py >nul 2>&1 && set "PY=py -3"
if not defined PY where python >nul 2>&1 && set "PY=python"
if not defined PY (echo Python is not installed or not on PATH. & pause & exit /b 1)
set "HUB="
for %%F in ("%~dp0*.html") do if not defined HUB set "HUB=%%~fF"
if not defined HUB (echo No .html file found next to this script. & pause & exit /b 1)

powershell -NoProfile -Command "try{Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8081/health -TimeoutSec 2 | Out-Null}catch{exit 1}" >nul 2>&1
if errorlevel 1 (
  echo Starting the AI model...
  start "Qwen model" /min "%LLAMA%" -m "%MODEL%" --port 8081 -c 4096
) else (
  echo The AI model is already running.
)
echo Starting the hub helper...
start "Hub helper" /min %PY% "%~dp0server.py"

set /a tries=0
:waithub
timeout /t 1 /nobreak >nul
set /a tries+=1
if %tries% gtr 20 (echo The hub helper did not start. Open the "Hub helper" window to see the error. & pause & exit /b 1)
powershell -NoProfile -Command "try{Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8002/api/ping -TimeoutSec 2 | Out-Null}catch{exit 1}" >nul 2>&1
if errorlevel 1 goto waithub

echo Waiting for the AI model to finish loading...
set /a tries=0
:waitai
set /a tries+=1
if %tries% gtr 45 (echo The model is slow to load, opening the hub anyway. & goto open)
powershell -NoProfile -Command "try{Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8081/health -TimeoutSec 2 | Out-Null}catch{exit 1}" >nul 2>&1
if errorlevel 1 (timeout /t 2 /nobreak >nul & goto waitai)

:open
start "" "%HUB%"
echo Hub opened. To stop everything, close the minimized windows: Qwen model and Hub helper.
timeout /t 5 >nul
