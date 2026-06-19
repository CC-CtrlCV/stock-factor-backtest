@echo off
cd /d "%~dp0"
call conda activate stock-factor
python -m src.serve_dashboard --config config.yaml

