@echo off
title AnsibleOps Dashboard - Start
color 0A
echo.
echo  ====================================================
echo   AnsibleOps Dashboard Starting...
echo   URL: http://127.0.0.1:5000
echo  ====================================================
echo.
cd /d "c:\Users\HP\Documents\DEVOPS PROJECT\ansible-web-server"
python app.py
pause
