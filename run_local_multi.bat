@echo off
cd /d "%~dp0"
call conda activate stock-factor
python -m src.run_full_pipeline --config config_local_multi.yaml
python -m src.serve_dashboard --config config_local_multi.yaml

