@echo off
echo ========================================================
echo Innovation Engine - Database Initialization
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
echo ? Found PostgreSQL %PG_VERSION% at: %PSQL_PATH%
echo.

REM ============================================
REM Find PostgreSQL User
REM ============================================

set PG_USER=

echo [1/6] Detecting PostgreSQL user...

REM Try postgres (standard)
"%PSQL_PATH%\psql.exe" -U postgres -d postgres -c "SELECT 1;" >nul 2>&1
if not errorlevel 1 (
    set PG_USER=postgres
    echo ? Found user: postgres
    goto :user_found
)

REM Try current Windows username
"%PSQL_PATH%\psql.exe" -U %USERNAME% -d postgres -c "SELECT 1;" >nul 2>&1
if not errorlevel 1 (
    set PG_USER=%USERNAME%
    echo ? Found user: %USERNAME%
    goto :user_found
)

REM Try admin
"%PSQL_PATH%\psql.exe" -U admin -d postgres -c "SELECT 1;" >nul 2>&1
if not errorlevel 1 (
    set PG_USER=admin
    echo ? Found user: admin
    goto :user_found
)

REM User not found - prompt
echo [ERROR] Could not auto-detect PostgreSQL user!
echo.
echo Please enter your PostgreSQL username:
echo (This was set during PostgreSQL installation)
echo.
set /p PG_USER="PostgreSQL Username: "

if "%PG_USER%"=="" (
    echo [ERROR] No username provided!
    pause
    exit /b 1
)

REM Test provided username
"%PSQL_PATH%\psql.exe" -U %PG_USER% -d postgres -c "SELECT 1;" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Could not connect with username: %PG_USER%
    echo.
    echo Please check:
    echo   1. Username is correct
    echo   2. Password is correct
    echo   3. PostgreSQL service is running
    pause
    exit /b 1
)

:user_found
echo.
echo ========================================================
echo PostgreSQL User: %PG_USER%
echo ========================================================
echo.

REM ============================================
REM Create postgres user if it doesn't exist
REM ============================================

if not "%PG_USER%"=="postgres" (
    echo [2/6] Creating standard 'postgres' superuser...
    "%PSQL_PATH%\psql.exe" -U %PG_USER% -d postgres -c "CREATE ROLE postgres WITH SUPERUSER LOGIN PASSWORD 'postgres';" 2>nul
    if errorlevel 1 (
        echo Note: 'postgres' user might already exist or creation failed
    ) else (
        echo ? Created 'postgres' superuser
        set PG_USER=postgres
    )
    echo.
)

REM ============================================
REM Check if database exists
REM ============================================

echo [3/6] Checking if database exists...
"%PSQL_PATH%\psql.exe" -U %PG_USER% -lqt 2>nul | findstr /i "innovation_engine" >nul 2>&1

if errorlevel 1 (
    echo Database not found. Creating...
    echo [4/6] Creating database: innovation_engine
    "%PSQL_PATH%\psql.exe" -U %PG_USER% -d postgres -c "CREATE DATABASE innovation_engine;"
    
    if errorlevel 1 (
        echo [ERROR] Failed to create database!
        pause
        exit /b 1
    )
    echo ? Database created
) else (
    echo ? Database already exists
)

echo.
echo [5/6] Enabling extensions...
"%PSQL_PATH%\psql.exe" -U %PG_USER% -d innovation_engine -c "CREATE EXTENSION IF NOT EXISTS vector;"
"%PSQL_PATH%\psql.exe" -U %PG_USER% -d innovation_engine -c "CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\";"
"%PSQL_PATH%\psql.exe" -U %PG_USER% -d innovation_engine -c "CREATE EXTENSION IF NOT EXISTS pg_trgm;"
"%PSQL_PATH%\psql.exe" -U %PG_USER% -d innovation_engine -c "CREATE EXTENSION IF NOT EXISTS btree_gin;"

if errorlevel 1 (
    echo [ERROR] Failed to create extensions!
    pause
    exit /b 1
)
echo ? Extensions enabled

echo.
echo [6/6] Saving configuration...

REM Save username to config file for other scripts
echo %PG_USER% > ..\db\.pguser
echo ? Configuration saved

echo.
echo ========================================================
echo ? Database initialization complete!
echo ========================================================
echo.
echo Database: innovation_engine
echo User: %PG_USER%
echo Extensions: vector, uuid-ossp, pg_trgm, btree_gin
echo PostgreSQL Version: %PG_VERSION%
echo.
echo Configuration saved to: db\.pguser
echo.
echo Next steps:
echo   1. Create: db\migrations\V001__foundation.sql
echo   2. Run: scripts\run-migration.bat
echo.
pause