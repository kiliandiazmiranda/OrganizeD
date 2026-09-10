@echo off
setlocal
cd /d "%~dp0"

echo ========================================
echo          OrganizeD - Iniciando
echo ========================================
echo.

REM Verifica que Python este disponible en PATH.
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python no esta instalado o no esta en PATH.
    pause
    exit /b 1
)

REM Crea el entorno virtual si todavía no existe.
if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Creando entorno virtual...
    python -m venv .venv

    if errorlevel 1 (
        echo [ERROR] No se pudo crear el entorno virtual.
        pause
        exit /b 1
    )
) else (
    echo [1/3] Entorno virtual encontrado.
)

echo.
echo [2/3] Instalando/verificando dependencias...
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo [ERROR] No se pudieron instalar las dependencias.
    pause
    exit /b 1
)

echo.
echo [3/3] Ejecutando OrganizeD...
echo.

.venv\Scripts\python.exe main.py

if errorlevel 1 (
    echo.
    echo ========================================
    echo        OrganizeD tuvo un error
    echo ========================================
    echo.
    pause
)

endlocal