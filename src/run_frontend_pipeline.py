from __future__ import annotations

import argparse
from dataclasses import dataclass
from html import escape
from pathlib import Path
from typing import Any

import pandas as pd

from .backtester import build_backtest_config
from .config import load_config
from .model_trainer import build_model_config
from .paths import ensure_parent_dir, resolve_project_path
from .visualizer import build_report_config


@dataclass(frozen=True)
class FrontendConfig:
    output_path: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a static dashboard frontend.")
    parser.add_argument("--config", default="config.yaml", help="Path to YAML configuration file.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config(args.config)
    frontend_config = build_frontend_config(config.raw)
    model_config = build_model_config(config.raw)
    backtest_config = build_backtest_config(config.raw)
    report_config = build_report_config(config.raw)

    model_metrics = pd.read_csv(resolve_project_path(model_config.metrics_path))
    backtest_metrics = pd.read_csv(resolve_project_path(backtest_config.metrics_path))
    portfolio = pd.read_csv(resolve_project_path(backtest_config.portfolio_path), parse_dates=["date"])

    output_path = generate_dashboard(
        model_metrics=model_metrics,
        backtest_metrics=backtest_metrics,
        portfolio=portfolio,
        output_path=frontend_config.output_path,
        report_config=report_config,
        raw_config=config.raw,
    )
    print(f"Frontend dashboard: {output_path}")


def build_frontend_config(raw_config: dict[str, Any]) -> FrontendConfig:
    frontend = raw_config.get("frontend", {})
    if not isinstance(frontend, dict):
        raise ValueError("Configuration field 'frontend' must be a mapping.")
    return FrontendConfig(output_path=str(frontend.get("output_path", "frontend/index.html")))


def generate_dashboard(
    model_metrics: pd.DataFrame,
    backtest_metrics: pd.DataFrame,
    portfolio: pd.DataFrame,
    output_path: str | Path,
    report_config: Any,
    raw_config: dict[str, Any],
) -> Path:
    output = ensure_parent_dir(output_path)
    best_model = backtest_metrics.sort_values("sharpe_ratio", ascending=False).iloc[0]
    best_signal = model_metrics.sort_values("rank_ic_mean", ascending=False).iloc[0]
    dates = pd.to_datetime(portfolio["date"])
    backtest = raw_config.get("backtest", {})
    data_config = raw_config.get("data", {})

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Stock Factor Research Dashboard</title>
  <style>
    :root {{
      --bg: #f6f8fb;
      --panel: #ffffff;
      --ink: #16202a;
      --muted: #617182;
      --line: #d9e2ec;
      --blue: #285e8e;
      --green: #427a45;
      --red: #9d3d3d;
      --gold: #8a6d2f;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: Inter, "Segoe UI", Arial, sans-serif;
      line-height: 1.45;
    }}
    header {{
      background: #102a43;
      color: #fff;
      padding: 28px 32px 24px;
    }}
    header h1 {{
      margin: 0 0 8px;
      font-size: 28px;
      letter-spacing: 0;
    }}
    header p {{
      margin: 0;
      color: #d9e2ec;
      max-width: 980px;
    }}
    main {{
      width: min(1280px, calc(100% - 32px));
      margin: 24px auto 48px;
    }}
    .toolbar {{
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      margin-bottom: 18px;
    }}
    .link-button {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      min-height: 38px;
      padding: 8px 12px;
      border: 1px solid var(--line);
      border-radius: 6px;
      background: var(--panel);
      color: var(--ink);
      text-decoration: none;
      font-weight: 600;
    }}
    .grid {{
      display: grid;
      gap: 16px;
    }}
    .kpis {{
      grid-template-columns: repeat(4, minmax(0, 1fr));
    }}
    .charts {{
      grid-template-columns: repeat(2, minmax(0, 1fr));
      margin-top: 16px;
    }}
    .panel {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 16px;
    }}
    .panel h2 {{
      margin: 0 0 12px;
      font-size: 18px;
      letter-spacing: 0;
    }}
    .kpi-label {{
      color: var(--muted);
      font-size: 13px;
      margin-bottom: 6px;
    }}
    .kpi-value {{
      font-size: 26px;
      font-weight: 750;
      letter-spacing: 0;
    }}
    .kpi-note {{
      color: var(--muted);
      font-size: 13px;
      margin-top: 4px;
    }}
    img {{
      width: 100%;
      height: auto;
      display: block;
      border: 1px solid var(--line);
      border-radius: 6px;
      background: #fff;
    }}
    table {{
      border-collapse: collapse;
      width: 100%;
      font-size: 14px;
    }}
    th, td {{
      border-bottom: 1px solid var(--line);
      padding: 9px 8px;
      text-align: right;
      white-space: nowrap;
    }}
    th:first-child, td:first-child {{
      text-align: left;
    }}
    th {{
      color: var(--muted);
      font-weight: 700;
      background: #f8fafc;
    }}
    .tables {{
      grid-template-columns: 1fr;
      margin-top: 16px;
    }}
    .meta {{
      display: grid;
      grid-template-columns: repeat(5, minmax(0, 1fr));
      gap: 10px;
      margin-top: 16px;
    }}
    .meta-item {{
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 10px;
      background: #fbfdff;
    }}
    .meta-item span {{
      display: block;
      color: var(--muted);
      font-size: 12px;
      margin-bottom: 4px;
    }}
    .warning {{
      border-left: 4px solid var(--gold);
      background: #fffaf0;
      color: #4f3f11;
      margin-top: 16px;
    }}
    @media (max-width: 900px) {{
      .kpis, .charts, .meta {{ grid-template-columns: 1fr; }}
      header {{ padding: 22px 18px; }}
      main {{ width: min(100% - 20px, 1280px); }}
      table {{ font-size: 12px; }}
      th, td {{ padding: 7px 6px; }}
    }}
  </style>
</head>
<body>
  <header>
    <h1>Multi-Factor Stock Return Prediction Dashboard</h1>
    <p>Model comparison, Top-N portfolio backtest, benchmark comparison, and research report artifacts.</p>
  </header>
  <main>
    <nav class="toolbar">
      <a class="link-button" href="../reports/research_report.html">Open Research Report</a>
      <a class="link-button" href="../reports/backtest_metrics.csv">Backtest CSV</a>
      <a class="link-button" href="../reports/model_metrics.csv">Model CSV</a>
    </nav>

    <section class="grid kpis">
      <div class="panel">
        <div class="kpi-label">Best Sharpe Model</div>
        <div class="kpi-value">{escape(str(best_model["model"]))}</div>
        <div class="kpi-note">Sharpe {float(best_model["sharpe_ratio"]):.2f}</div>
      </div>
      <div class="panel">
        <div class="kpi-label">Cumulative Return</div>
        <div class="kpi-value">{_pct(best_model["cumulative_return"])}</div>
        <div class="kpi-note">Benchmark {_pct(best_model["benchmark_cumulative_return"])}</div>
      </div>
      <div class="panel">
        <div class="kpi-label">Max Drawdown</div>
        <div class="kpi-value">{_pct(best_model["max_drawdown"])}</div>
        <div class="kpi-note">Best Sharpe model</div>
      </div>
      <div class="panel">
        <div class="kpi-label">Best RankIC Model</div>
        <div class="kpi-value">{escape(str(best_signal["model"]))}</div>
        <div class="kpi-note">RankIC {float(best_signal["rank_ic_mean"]):.4f}</div>
      </div>
    </section>

    <section class="panel warning">
      Current artifacts may be generated from sample data. Use real-data metrics only after running Yahoo Finance or Stooq successfully.
    </section>

    <section class="meta">
      <div class="meta-item"><span>Benchmark</span>{escape(str(data_config.get("benchmark", "")))}</div>
      <div class="meta-item"><span>Backtest Dates</span>{dates.min().date()} to {dates.max().date()}</div>
      <div class="meta-item"><span>Top-N</span>{escape(str(backtest.get("top_n", "")))}</div>
      <div class="meta-item"><span>Rebalance</span>{escape(str(backtest.get("rebalance_frequency", "")))}</div>
      <div class="meta-item"><span>Cost</span>{escape(str(backtest.get("transaction_cost", "")))}</div>
    </section>

    <section class="grid charts">
      <div class="panel">
        <h2>Normalized NAV</h2>
        <img src="../reports/nav_curve.png" alt="Normalized NAV curve">
      </div>
      <div class="panel">
        <h2>Drawdown</h2>
        <img src="../reports/drawdown_curve.png" alt="Drawdown curve">
      </div>
      <div class="panel">
        <h2>Model Metrics</h2>
        <img src="../reports/model_metrics.png" alt="Model metrics chart">
      </div>
      <div class="panel">
        <h2>Backtest Metrics</h2>
        <img src="../reports/backtest_metrics.png" alt="Backtest metrics chart">
      </div>
    </section>

    <section class="grid tables">
      <div class="panel">
        <h2>Backtest Metrics</h2>
        {_backtest_table(backtest_metrics)}
      </div>
      <div class="panel">
        <h2>Model Metrics</h2>
        {_model_table(model_metrics)}
      </div>
    </section>
  </main>
</body>
</html>
"""
    output.write_text(html, encoding="utf-8")
    return output


def _pct(value: Any) -> str:
    return f"{float(value) * 100:.2f}%"


def _num(value: Any, digits: int = 4) -> str:
    return f"{float(value):.{digits}f}"


def _backtest_table(data: pd.DataFrame) -> str:
    columns = [
        "model",
        "cumulative_return",
        "annualized_return",
        "sharpe_ratio",
        "max_drawdown",
        "excess_cumulative_return",
        "win_rate",
    ]
    rows = []
    for _, row in data[columns].iterrows():
        rows.append(
            "<tr>"
            f"<td>{escape(str(row['model']))}</td>"
            f"<td>{_pct(row['cumulative_return'])}</td>"
            f"<td>{_pct(row['annualized_return'])}</td>"
            f"<td>{_num(row['sharpe_ratio'], 2)}</td>"
            f"<td>{_pct(row['max_drawdown'])}</td>"
            f"<td>{_pct(row['excess_cumulative_return'])}</td>"
            f"<td>{_pct(row['win_rate'])}</td>"
            "</tr>"
        )
    return (
        "<table><thead><tr>"
        "<th>Model</th><th>Cumulative</th><th>Annualized</th><th>Sharpe</th>"
        "<th>Max Drawdown</th><th>Excess</th><th>Win Rate</th>"
        "</tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table>"
    )


def _model_table(data: pd.DataFrame) -> str:
    columns = ["model", "mse", "mae", "directional_accuracy", "rank_ic_mean", "rank_ic_ir"]
    rows = []
    for _, row in data[columns].iterrows():
        rows.append(
            "<tr>"
            f"<td>{escape(str(row['model']))}</td>"
            f"<td>{_num(row['mse'])}</td>"
            f"<td>{_num(row['mae'])}</td>"
            f"<td>{_pct(row['directional_accuracy'])}</td>"
            f"<td>{_num(row['rank_ic_mean'])}</td>"
            f"<td>{_num(row['rank_ic_ir'])}</td>"
            "</tr>"
        )
    return (
        "<table><thead><tr>"
        "<th>Model</th><th>MSE</th><th>MAE</th><th>Directional</th><th>RankIC</th><th>RankIC IR</th>"
        "</tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table>"
    )


if __name__ == "__main__":
    main()

