@echo off
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.
echo Virtual environment activated!
echo You should see (venv) in your prompt.
echo.
echo Current Python location:
python -c "import sys; print(sys.executable)"
echo.
cmd /k


