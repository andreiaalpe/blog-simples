@echo off

cls

echo =====================================
echo     ATENCAO! OPERACAO DESTRUTIVA!
echo =====================================
echo.
echo Isso ira apagar:
echo.
echo  - O banco de dados db.sqlite3
echo  - As migrations numeradas do app blog
echo.
set /p CONFIRMA=Deseja continuar? (sim/nao): 

if /i "%CONFIRMA%"=="sim" (
    echo.
    echo Confirmado!
) else (
    echo.
    echo Operacao cancelada!
    pause
    exit /b 0
)

echo.
echo Apagando banco de dados...
del /Q db.sqlite3
echo Apagado!

echo.
echo Limpando migrations...

cd /d "%~dp0"

for %%N in (0 1 2 3 4 5 6 7 8 9) do (
    del /Q "blog\migrations\%%N*.py" 2>nul
)

echo Limpeza concluida!

echo.
echo Restaurando banco de dados fake...

python manage.py makemigrations
python manage.py migrate
python manage.py populate
python manage.py setup_groups

echo.
echo Feito! Testa!

pause