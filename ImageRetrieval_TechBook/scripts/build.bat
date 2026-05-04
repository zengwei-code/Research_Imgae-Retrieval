@echo off
setlocal
cd /d "%~dp0\.."
xelatex main
if errorlevel 1 exit /b %errorlevel%
bibtex main
if errorlevel 1 exit /b %errorlevel%
makeindex main
if errorlevel 1 exit /b %errorlevel%
tools\zhmakeindex.exe main
if errorlevel 1 exit /b %errorlevel%
xelatex main
if errorlevel 1 exit /b %errorlevel%
xelatex main
if errorlevel 1 exit /b %errorlevel%
endlocal
