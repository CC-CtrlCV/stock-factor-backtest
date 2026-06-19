@echo off
cd /d "%~dp0"
call conda activate stock-factor
python -m src.cli_summary --config config.yaml

