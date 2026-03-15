@echo off
echo ============================================
echo   Ngrok Runner for AI Calling Agent
echo ============================================
echo.

REM Check if ngrok.exe exists in current directory
if exist ngrok.exe (
    echo Found ngrok.exe in current folder
    goto :run
)

REM Check in Downloads folder
if exist "%USERPROFILE%\Downloads\ngrok.exe" (
    echo Found ngrok.exe in Downloads
    cd /d "%USERPROFILE%\Downloads"
    goto :run
)

REM Check in common locations
if exist "C:\ngrok\ngrok.exe" (
    echo Found ngrok.exe in C:\ngrok
    cd /d C:\ngrok
    goto :run
)

echo.
echo ERROR: ngrok.exe not found!
echo.
echo Please download ngrok from: https://ngrok.com/download
echo.
echo OR
echo.
echo Try searching for ngrok in Windows Search
echo.
pause
exit

:run
echo.
echo Starting ngrok tunnel to localhost:8000...
echo.
echo IMPORTANT: Copy the HTTPS URL that appears below!
echo.
ngrok.exe http 8000

pause
