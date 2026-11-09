@echo off
chcp 65001 >nul
setlocal EnableExtensions EnableDelayedExpansion
cd /d "%~dp0"
set "REPOURL=https://github.com/phuctamancontact-dotcom/phucvia-media-website.git"
echo ==================================================
echo PHUCVIA MEDIA - DUA WEBSITE LEN GITHUB
echo Repo: phuctamancontact-dotcom/phucvia-media-website
echo ==================================================
where git >nul 2>nul
if errorlevel 1 (
    echo MAY CHUA CAI GIT FOR WINDOWS.
    echo https://git-scm.com/downloads/win
    pause
    exit /b 1
)
if not exist ".git" (
    git init
    if errorlevel 1 goto :err
)
git branch -M main
if errorlevel 1 goto :err
git add public scripts .github README_HUONG_DAN_TIEN_G_VIET.md DAY_WEBSITE_LEN_GITHUB.bat
if errorlevel 1 goto :err
git diff --cached --quiet
if errorlevel 1 (
    git -c user.name="PHUCVIA MEDIA" -c user.email="340917091+phuctamancontact-dotcom@users.noreply.github.com" commit -m "Website PHUCVIA MEDIA va dong bo YouTube Cloudflare"
    if errorlevel 1 goto :err
)
rem Kiem tra remote voi delayed expansion de tranh bao nham origin.
set "CURRENT_REMOTE="
git remote get-url origin >nul 2>nul
if errorlevel 1 (
    git remote add origin "%REPOURL%"
    if errorlevel 1 goto :err
) else (
    for /f "delims=" %%R in ('git remote get-url origin') do set "CURRENT_REMOTE=%%R"
    echo Origin hien tai: !CURRENT_REMOTE!
    if /I not "!CURRENT_REMOTE!"=="%REPOURL%" (
        echo CANH BAO: origin dang tro toi repository KHAC.
        echo Repo can dung: %REPOURL%
        echo KHONG duoc day ma nguon len repo sai.
        echo Vui long chup lai man hinh va gui ChatGPT.
        pause
        exit /b 2
    )
)
echo Dang day ma nguon len GitHub...
echo Neu GitHub hoi dang nhap, chon tai khoan co quyen voi repo phuctamancontact-dotcom.
git push -u origin main
if errorlevel 1 goto :err
echo ==================================================
echo THANH CONG: MA NGUON DA LEN GITHUB.
echo ==================================================
pause
exit /b 0
:err
echo THAT BAI: Chup lai thong bao tren cua so nay de kiem tra.
pause
exit /b 1
