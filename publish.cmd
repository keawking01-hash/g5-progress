@echo off
rem Called by the G5 workbook macro PublishOnline: send status + progress data to GitHub Pages.
cd /d "%~dp0"
git add g5_status.js g5_progress.js || exit /b 1
git diff --cached --quiet && exit /b 0
git commit -q -m "Update status" || exit /b 1
rem the photo-sync GitHub Action also commits to main: rebase onto it before pushing
git pull -q --rebase --autostash origin main || exit /b 1
git push -q origin main
