@echo off
chcp 65001 > nul
title Push Qureo Telegram Bot App to GitHub
color 0B

echo ==============================================================================
echo         Push Qureo Telegram Bot Android App to GitHub for APK Build
echo ==============================================================================
echo.
echo Steps:
echo 1. Create a new repository on GitHub (e.g. qureo-bot-android).
echo 2. Copy the repository URL (e.g. https://github.com/your-username/qureo-bot-android.git).
echo.

set /p REPO_URL="[?] Enter your GitHub repository URL: "

if "%REPO_URL%"=="" (
    echo [!] No URL provided. Aborted.
    pause
    exit /b
)

echo.
echo [+] Initializing Git and pushing code...
cd /d "%~dp0"
git init 2>nul
git config user.name "Qureo Developer"
git config user.email "qureo@autosolver.local"
git remote remove origin 2>nul
git remote add origin %REPO_URL%
git add .
git commit -m "Qureo Telegram Bot Android App v1.0"
git branch -M main
git push -u origin main --force

if %errorlevel% neq 0 (
    echo.
    echo [X] Push failed. Make sure you are authenticated with GitHub.
    pause
    exit /b
)

echo.
echo ==============================================================================
echo [OK] Pushed successfully!
echo [OK] Open your repository on GitHub -> Actions tab to track the APK build.
echo [OK] When finished, download QureoTelegramBotApp.apk from Releases or Artifacts!
echo ==============================================================================
pause
