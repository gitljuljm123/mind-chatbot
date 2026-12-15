@echo off
setlocal
pushd "%~dp0" || exit /b 1
chcp 65001 >nul
set "CHAT_MODE=openai"
set "PYTHON_DOTENV_DISABLED=0"
if not exist ".venv\Scripts\python.exe" (
  echo 가상환경을 찾지 못했습니다. README.md의 설치 방법을 확인하세요.
  goto fail
)
".venv\Scripts\python.exe" -X utf8 -m scripts.run_local
if errorlevel 1 goto fail
popd
exit /b 0
:fail
echo 실행 오류입니다. 위 오류와 README.md를 확인하세요.
pause
popd
exit /b 1
