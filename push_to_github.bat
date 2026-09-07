@echo off
title Push Marathon Alert to GitHub
cd /d "%~dp0"

echo ===================================================
echo   Pushing Marathon Alert to GitHub
echo   Target: https://github.com/Sarthakbotmfs/Marathon-Alert
echo ===================================================
echo.
echo Make sure you have created the empty repo at:
echo https://github.com/new (Name: Marathon-Alert)
echo.
echo If a GitHub sign-in window appears, please authorize it.
echo.

git push -u origin main

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ===================================================
    echo   SUCCESS! Your project is now live on GitHub:
    echo   https://github.com/Sarthakbotmfs/Marathon-Alert
    echo ===================================================
) else (
    echo.
    echo [NOTE] If the push failed, please verify that you created the repository 'Marathon-Alert' at https://github.com/new first!
)

echo.
pause
