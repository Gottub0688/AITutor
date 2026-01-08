@echo off
chcp 65001 >nul
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║                                                            ║
echo ║     📚 AI题库助手 - 智能题目检索系统                        ║
echo ║                                                            ║
╚════════════════════════════════════════════════════════════╝
echo.

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未检测到Python，请先安装
    pause
    exit /b 1
)

echo ✓ Python已安装
echo.

:: 检查Flask
pip show flask >nul 2>&1
if errorlevel 1 (
    echo 正在安装Flask...
    pip install flask
)

echo ✓ 依赖已就绪
echo.
echo ════════════════════════════════════════════════════════════
echo.
echo 正在启动服务器...
echo.
echo 请在浏览器中打开: http://localhost:5000
echo.
echo 按 Ctrl+C 停止服务器
echo.
echo ════════════════════════════════════════════════════════════
echo.

python app.py

pause
