@echo off
setlocal
set CASINO_HOST=0.0.0.0
set CASINO_PORT=20130

cd /d "%~dp0"

if not defined CASINO_DB_TOKEN (
  if exist "access_token.txt" (
    set /p CASINO_DB_TOKEN=<access_token.txt
  )
)

if not defined CASINO_DB_TOKEN (
  C:\Python314\python.exe generate_token.py
  set /p CASINO_DB_TOKEN=<access_token.txt
)

echo Servidor Casino compartido en puerto %CASINO_PORT%
echo Token guardado en %~dp0access_token.txt
echo No expongas este servidor a internet.
C:\Python314\python.exe server.py
endlocal
