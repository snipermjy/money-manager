@echo off
chcp 65001 >nul
echo ================================
echo 开始打包副业管理工具
echo ================================
echo.

echo 1. 检查PyInstaller...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo PyInstaller未安装，正在安装...
    pip install pyinstaller
) else (
    echo PyInstaller已安装
)

echo.
echo 2. 开始打包...
pyinstaller --name="副业管理工具" ^
    --windowed ^
    --onefile ^
    --add-data "ui;ui" ^
    --hidden-import=PIL._tkinter_finder ^
    --collect-all customtkinter ^
    --collect-all tkcalendar ^
    main.py

echo.
echo ================================
echo 打包完成！
echo 可执行文件位置：dist\副业管理工具.exe
echo ================================
pause

