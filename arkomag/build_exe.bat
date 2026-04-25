@echo off
chcp 65001 >nul
echo ========================================================
echo   Сборка игры "Аркомаг" в EXE-файл (Windows)
echo ========================================================
echo.

REM Проверка наличия Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ОШИБКА] Python не найден!
    echo Пожалуйста, установите Python с https://www.python.org/downloads/
    echo Не забудьте поставить галочку "Add Python to PATH" при установке.
    pause
    exit /b 1
)

echo [1/4] Python найден. Установка зависимостей...
pip install pygame pyinstaller --quiet
if errorlevel 1 (
    echo [ОШИБКА] Не удалось установить библиотеки. Проверьте подключение к интернету.
    pause
    exit /b 1
)

echo [2/4] Зависимости установлены. Запуск сборки...
echo Это может занять несколько минут...
echo.

REM Сборка exe файла
REM --onefile: создать один файл вместо папки
REM --windowed: скрыть консольное окно
REM --name: имя файла
REM --icon: иконка (пока нет, можно добавить позже)
pyinstaller --onefile --windowed --name "Arkomag" --clean main.py

if errorlevel 1 (
    echo [ОШИБКА] Сборка не удалась. Проверьте логи выше.
    pause
    exit /b 1
)

echo.
echo ========================================================
echo [УСПЕХ] Игра успешно собрана!
echo Ваш файл находится здесь: dist\Arkomag.exe
echo ========================================================
echo.
echo Теперь вы можете скопировать Arkomag.exe в любое место
echo и запустить игру даже на компьютере без Python.
echo.
pause
