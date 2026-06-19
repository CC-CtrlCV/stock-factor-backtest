@echo off
cd /d "%~dp0"
call conda activate stock-factor
python -m src.local_csv_tools check --config config_local_multi.yaml
pause

