@echo off
echo ========================================================
echo !!! CAUTION: UNINSTALL WIZARD !!!
echo ========================================================
echo This will delete the virtual environment (venv) and all installed settings.
echo.
set /p "WARN1=Are you SURE you want to uninstall? (Y/N): "
if /i "!WARN1!" neq "Y" goto :cancel

echo.
echo !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
echo LAST WARNING: This action CANNOT be undone.
echo This will wipe all project dependencies and environment files.
echo !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
set /p "WARN2=Type 'DELETE' to confirm full wipe: "
if "!WARN2!" neq "DELETE" goto :cancel

echo Uninstalling...
if exist venv (
    echo Deleting virtual environment...
    rmdir /s /q venv
)
if exist .env (
    echo Deleting configuration...
    del /f .env
)
if exist pipeline.log (
    del /f pipeline.log
)

echo.
echo [SUCCESS] System wiped. Note: Base projects/ directory was preserved.
pause
exit /b 0

:cancel
echo.
echo Uninstall aborted. No files were changed.
pause
exit /b 0
