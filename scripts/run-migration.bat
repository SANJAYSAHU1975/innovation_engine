@echo off
echo ========================================================
echo Innovation Engine - Run Database Migrations
echo ========================================================
echo.

REM ============================================
REM Find PostgreSQL Installation
REM ============================================

set PSQL_PATH=
set PG_VERSION=

for %%v in (18 17 16 15 14 13) do (
    if exist "C:\Program Files\PostgreSQL\%%v\bin\psql.exe" (
        set PSQL_PATH=C:\Program Files\PostgreSQL\%%v\bin
        set PG_VERSION=%%v
        goto :found
    )
)

echo [ERROR] PostgreSQL not found!
pause
exit /b 1

:found
echo ? Using PostgreSQL %PG_VERSION%
echo.

REM ============================================
REM Load PostgreSQL User
REM ============================================

cd /d "%~dp0"

if exist "..\db\.pguser" (
    set /p PG_USER=<..\db\.pguser
    echo ? Using saved user: %PG_USER%
) else (
    echo [WARNING] User configuration not found
    echo Please run init-db.bat first
    echo.
    set /p PG_USER="PostgreSQL Username: "
)

echo.

REM ============================================
REM Check migration file exists
REM ============================================

set MIGRATION_FILE=..\db\migrations\V001__foundation.sql

if not exist "%MIGRATION_FILE%" (
    echo [ERROR] Migration file not found!
    echo.
    echo Expected: D:\Innovation-engine\db\migrations\V001__foundation.sql
    echo.
    pause
    exit /b 1
)

echo ? Found migration file
echo.

REM ============================================
REM Run migration
REM ============================================

echo Running migration: V001__foundation.sql
echo This may take a few moments...
echo.

"%PSQL_PATH%\psql.exe" -U %PG_USER% -d innovation_engine -f "%MIGRATION_FILE%"

if errorlevel 1 (
    echo.
    echo [ERROR] Migration failed!
    pause
    exit /b 1
)

echo.
echo ========================================================
echo ? Migration completed successfully!
echo ========================================================
echo.

REM ============================================
REM Verify
REM ============================================

echo [1] Table Count:
"%PSQL_PATH%\psql.exe" -U %PG_USER% -d innovation_engine -c "SELECT count(*) as total FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE';"

echo.
echo [2] Database Size:
"%PSQL_PATH%\psql.exe" -U %PG_USER% -d innovation_engine -c "SELECT pg_size_pretty(pg_database_size('innovation_engine')) as size;"

echo.
pause