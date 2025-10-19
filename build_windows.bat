@echo off
chcp 65001 >nul
echo ========================================
echo JSON Viewer V2 - Windows 打包脚本
echo ========================================
echo.

REM 检查 Python 是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python，请先安装 Python 3.7+
    pause
    exit /b 1
)

echo [1/4] 检查 PyInstaller...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo [安装] 正在安装 PyInstaller...
    pip install pyinstaller
)

echo.
echo [2/4] 清理旧文件...
if exist "build" rmdir /s /q build
if exist "dist" rmdir /s /q dist
if exist "*.spec" del /q *.spec

echo.
echo [3/4] 开始打包...
pyinstaller --name="JSON_Viewer_V2" ^
    --onefile ^
    --windowed ^
    --add-data="themes.py;." ^
    --hidden-import=tkinter ^
    --hidden-import=json ^
    json_viewer.py

if errorlevel 1 (
    echo.
    echo [错误] 打包失败！
    pause
    exit /b 1
)

echo.
echo [4/4] 打包完成！
echo.
echo 可执行文件位置: dist\JSON_Viewer_V2.exe
echo 文件大小: 
dir dist\JSON_Viewer_V2.exe | find "JSON_Viewer_V2.exe"
echo.
echo ========================================
echo 打包成功！
echo ========================================
pause
