@echo off
setlocal EnableExtensions
cd /d "%~dp0"
set "LOG=%CD%\sudoku_execucao.log"

echo Verificando Python...
where py >nul 2>nul
if not errorlevel 1 goto usar_py
where python >nul 2>nul
if not errorlevel 1 goto usar_python

echo Python 3 nao foi encontrado.
echo Instale Python em https://www.python.org/downloads/ e marque Add Python to PATH.
pause
exit /b 1

:usar_py
echo Python encontrado pelo launcher py.
echo Iniciando Sudoku...
py -3 "%CD%\main.py"
if errorlevel 1 goto erro
echo.
echo O Sudoku foi encerrado.
pause
exit /b 0

:usar_python
echo Python encontrado pelo comando python.
echo Iniciando Sudoku...
python "%CD%\main.py"
if errorlevel 1 goto erro
echo.
echo O Sudoku foi encerrado.
pause
exit /b 0

:erro
echo.
echo Ocorreu um erro. Detalhes:
echo ----------------------------------------
if exist "%LOG%" type "%LOG%"
echo ----------------------------------------
echo Log salvo em: %LOG%
pause
exit /b 1
