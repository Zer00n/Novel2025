@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

:: 小说阅读网站 - 一键启动脚本 (Windows)
:: 用法: start.bat [dev|stable|prod]

set MODE=%1
if "%MODE%"=="" set MODE=dev

cd /d "%~dp0"

echo ============================================
echo   小说阅读网站 - 启动脚本
echo ============================================

:: 检查Python
echo [检查] Python环境...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未找到Python，请先安装Python 3
    pause
    exit /b 1
)
echo [通过] Python环境正常

:: 检查依赖
echo [检查] Python依赖...
python -c "import flask, flask_sqlalchemy" >nul 2>&1
if %errorlevel% neq 0 (
    echo [提示] 缺少依赖，正在安装...
    pip install flask flask_sqlalchemy chardet -q
    if %errorlevel% neq 0 (
        echo [错误] 依赖安装失败
        pause
        exit /b 1
    )
    echo [完成] 依赖安装成功
)
echo [通过] 依赖检查完成

:: 初始化数据库
echo.
if not exist "novel.db" (
    echo [初始化] 首次运行，正在初始化数据库...
    python deploy\init_database.py
    if %errorlevel% neq 0 (
        echo [错误] 数据库初始化失败
        pause
        exit /b 1
    )
) else (
    echo [跳过] 数据库文件已存在
)

:: 启动应用
echo.
echo [启动] 正在启动应用 (模式: %MODE%)...
echo [访问] http://127.0.0.1:5000
echo [提示] 按 Ctrl+C 停止服务
echo.

python run_server.py %MODE%

pause