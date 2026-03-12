@echo off
TITLE HealthFlow - 體重及健康管理工具
SETLOCAL

echo.
echo ==========================================
echo    HealthFlow 啟動器 (健康管理工具)
echo ==========================================
echo.

:: 檢查是否有 uv 指令
where uv >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [錯誤] 找不到 uv。請確保已安裝 uv 環境。
    pause
    exit /b
)

echo [1/2] 正在檢查虛擬環境...
if not exist ".venv" (
    echo [初始化] 偵測到尚未建立虛擬環境，正在初始化...
    uv venv
    uv sync
)

echo [2/2] 正在啟動後端伺服器 (FastAPI)...
echo.
echo 應用程式將運行於: http://127.0.0.1:8000
echo (按住 Ctrl+C 可停止伺服器)
echo.

uv run uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

pause
