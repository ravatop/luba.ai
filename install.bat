@echo off
echo ========================================
echo    Установка Любы - AI Ассистента
echo ========================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo ОШИБКА: Python не найден!
    echo Установи Python 3.10+ с https://python.org
    pause
    exit /b 1
)

echo [1/4] Обновляем pip...
python -m pip install --upgrade pip

echo [2/4] Устанавливаем зависимости...
pip install -r requirements.txt

echo [3/4] Создаём папки...
mkdir data\logs data\memory data\knowledge data\cache data\office_output data\screenshots 2>nul

echo [4/4] Проверяем...
python -c "import tkinter; print('GUI OK')"

echo.
echo ========================================
echo    Установка завершена!
echo    Запусти: python main.py
echo    Или:     start.bat
echo ========================================
pause
