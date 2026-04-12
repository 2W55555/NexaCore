@echo off
chcp 65001 >nul
echo ============================================
echo   4S店智能口播脚本生成系统 - 启动脚本
echo ============================================
echo.

cd /d "%~dp0"

echo [1/4] 检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装 Python 3.10+
    pause
    exit /b 1
)
echo [OK] Python环境正常

echo.
echo [2/4] 检查Node.js环境...
node --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Node.js，请先安装 Node.js 18+
    pause
    exit /b 1
)
echo [OK] Node.js环境正常

echo.
echo [3/4] 准备后端虚拟环境...
cd backend
if not exist ".venv" (
    echo    创建虚拟环境...
    python -m venv .venv
)
echo [OK] 虚拟环境就绪

call .venv\Scripts\activate.bat
pip install -q -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
if errorlevel 1 (
    echo [错误] 后端依赖安装失败
    pause
    exit /b 1
)
echo [OK] 后端依赖就绪

echo.
echo [4/4] 准备前端依赖...
cd ..\frontend
if not exist "node_modules" (
    echo    安装前端依赖...
    npm install
    if errorlevel 1 (
        echo [错误] 前端依赖安装失败
        pause
        exit /b 1
    )
)
echo [OK] 前端依赖就绪

echo.
echo ============================================
echo   所有准备就绪！正在启动服务...
echo ============================================
echo.

start "Backend API" cmd /c "cd /d %~dp0backend && call .venv\Scripts\activate.bat && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
timeout /t 3 /nobreak >nul

start "Frontend Dev" cmd /c "cd /d %~dp0frontend && npm run dev"
timeout /t 3 /nobreak >nul

echo.
echo ============================================
echo   ✅ 系统启动完成！
echo ============================================
echo.
echo    默认账号: admin   密码: admin123
echo.
echo    前端地址: http://localhost:5173 (或 5174)
echo    后端API: http://localhost:8000
echo    API文档: http://localhost:8000/docs
echo.
echo 按任意键退出本窗口（服务将继续运行）...
pause >nul
