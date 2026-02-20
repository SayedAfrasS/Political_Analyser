@echo off
echo Starting Next.js Frontend on http://localhost:3000
echo.
cd /d "%~dp0\frontend"
call npm run dev
