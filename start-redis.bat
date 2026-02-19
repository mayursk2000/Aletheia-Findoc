@echo off
echo Starting Redis in Docker...
echo.

REM Check if Redis container exists
docker ps -a | findstr /C:"redis" >nul
if %errorlevel% equ 0 (
    echo Redis container exists, starting...
    docker start redis
) else (
    echo Creating and starting Redis container...
    docker run -d -p 6379:6379 --name redis redis:latest
)

timeout /t 2 >nul

REM Test connection
docker exec redis redis-cli ping >nul
if %errorlevel% equ 0 (
    echo.
    echo SUCCESS: Redis is running and accessible!
    echo.
    echo Test connection:
    docker exec redis redis-cli ping
    echo.
    echo Redis will keep running until you stop it with: docker stop redis
) else (
    echo ERROR: Redis failed to start
)

pause


