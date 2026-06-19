# Local CSV Usage

You can run the project with manually downloaded Stooq CSV files.

## Single Ticker Example

The repository supports this local file:

```text
data/aapl_us_d.csv
```

Run:

```powershell
conda activate stock-factor
python -m src.run_full_pipeline --config config_local_aapl.yaml
python -m src.serve_dashboard --config config_local_aapl.yaml
```

Or double-click:

```text
run_aapl_local.bat
```

This is useful for checking that a real downloaded CSV can flow through the system.

## Multi-Ticker Portfolio Example

For a proper cross-sectional Top-N portfolio, download one CSV per ticker from Stooq and put them under `data/`.

Example:

```text
data/aapl_us_d.csv
data/msft_us_d.csv
data/spy_us_d.csv
```

Then configure:

```yaml
data:
  source: local_csv
  tickers: [AAPL, MSFT, SPY]
  benchmark: SPY
  local_files:
    AAPL: data/aapl_us_d.csv
    MSFT: data/msft_us_d.csv
    SPY: data/spy_us_d.csv
```

Stooq CSV files usually contain:

```text
Date,Open,High,Low,Close,Volume
```

The project maps `Close` to `adj_close` for local Stooq-style CSV files.

## Check Missing Files

Use:

```powershell
python -m src.local_csv_tools check --config config_local_multi.yaml
```

Or double-click:

```text
check_local_csv.bat
```

## Run Multi-Ticker Local CSV Version

After all files are present:

```powershell
python -m src.run_full_pipeline --config config_local_multi.yaml
python -m src.serve_dashboard --config config_local_multi.yaml
```

Or double-click:

```text
run_local_multi.bat
```

## Regenerate Local Multi Config

```powershell
python -m src.local_csv_tools generate-config --output config_local_multi.yaml --tickers AAPL MSFT GOOGL AMZN META NVDA JPM XOM UNH SPY --benchmark SPY
```
