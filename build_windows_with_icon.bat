@echo off
chcp 65001 >nul
echo ========================================
echo JSON Viewer V2 - Windows 打包脚本（带图标）
echo ========================================
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python
    pause
    exit /b 1
)

echo [1/5] 检查依赖...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo [安装] PyInstaller...
    pip install pyinstaller
)

pip show Pillow >nul 2>&1
if errorlevel 1 (
    echo [安装] Pillow...
    pip install Pillow
)

echo.
echo [2/5] 生成图标...
if not exist "icon.ico" (
    python create_icon.py
    if errorlevel 1 (
        echo [警告] 图标生成失败，将使用默认图标
    )
)

echo.
echo [3/5] 清理旧文件...
if exist "build" rmdir /s /q build
if exist "dist" rmdir /s /q dist
if exist "*.spec" del /q *.spec

echo.
echo [4/5] 开始打包...
if exist "icon.ico" (
    echo [使用自定义图标]
    pyinstaller --name="JSON_Viewer_V2" ^
        --onefile ^
        --windowed ^
        --icon=icon.ico ^
        --add-data="themes.py;." ^
        --hidden-import=tkinter ^
        --hidden-import=json ^
        json_viewer.py
) else (
    echo [使用默认图标]
    pyinstaller --name="JSON_Viewer_V2" ^
        --onefile ^
        --windowed ^
        --add-data="themes.py;." ^
        --hidden-import=tkinter ^
        --hidden-import=json ^
        json_viewer.py
)

if errorlevel 1 (
    echo.
    echo [错误] 打包失败！
    pause
    exit /b 1
)

echo.
echo [5/5] 打包完成！
echo.
echo 可执行文件: dist\JSON_Viewer_V2.exe
dir dist\JSON_Viewer_V2.exe | find "JSON_Viewer_V2.exe"
echo.
echo ========================================
echo 打包成功！可以分发 dist\JSON_Viewer_V2.exe
echo ========================================
pause
