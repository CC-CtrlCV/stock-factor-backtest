from __future__ import annotations

import argparse
import json
import mimetypes
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from .dashboard_data import dashboard_summary, dataframe_records, load_dashboard_data
from .paths import PROJECT_ROOT


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Serve a local dynamic dashboard and open it in the browser.")
    parser.add_argument("--config", default="config.yaml", help="Path to YAML configuration file.")
    parser.add_argument("--host", default="127.0.0.1", help="Host for local dashboard server.")
    parser.add_argument("--port", type=int, default=8765, help="Port for local dashboard server.")
    parser.add_argument("--no-open", action="store_true", help="Start server without opening a browser.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    data = load_dashboard_data(args.config)
    handler = build_handler(data)
    server = ThreadingHTTPServer((args.host, args.port), handler)
    url = f"http://{args.host}:{args.port}/"

    print("Local dashboard server is running.")
    print(f"URL: {url}")
    print("Press Ctrl+C to stop.")

    if not args.no_open:
        threading.Thread(target=_open_browser, args=(url,), daemon=True).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nDashboard server stopped.")
    finally:
        server.server_close()


def build_handler(data):
    class DashboardRequestHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802 - required by BaseHTTPRequestHandler
            parsed = urlparse(self.path)
            path = unquote(parsed.path)

            if path == "/":
                self._send_html(DASHBOARD_HTML)
                return
            if path == "/api/summary":
                self._send_json(dashboard_summary(data))
                return
            if path == "/api/model-metrics":
                self._send_json(dataframe_records(data.model_metrics))
                return
            if path == "/api/backtest-metrics":
                self._send_json(dataframe_records(data.backtest_metrics))
                return
            if path == "/api/nav":
                self._send_json(dataframe_records(data.portfolio))
                return
            if path == "/api/artifacts":
                self._send_json({name: str(path) for name, path in data.paths.items()})
                return
            if path.startswith("/reports/"):
                self._send_static_file(PROJECT_ROOT / path.lstrip("/"))
                return

            self.send_error(404, "Not found")

        def log_message(self, format: str, *args) -> None:
            return

        def _send_html(self, html: str) -> None:
            encoded = html.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def _send_json(self, payload) -> None:
            encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def _send_static_file(self, file_path: Path) -> None:
            resolved = file_path.resolve()
            reports_root = (PROJECT_ROOT / "reports").resolve()
            if not str(resolved).startswith(str(reports_root)) or not resolved.exists():
                self.send_error(404, "File not found")
                return

            content_type = mimetypes.guess_type(resolved.name)[0] or "application/octet-stream"
            data_bytes = resolved.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data_bytes)))
            self.end_headers()
            self.wfile.write(data_bytes)

    return DashboardRequestHandler


def _open_browser(url: str) -> None:
    time.sleep(0.8)
    webbrowser.open(url)


DASHBOARD_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Multi-Factor Research Dashboard</title>
  <style>
    :root {
      --bg: #f4f7fb;
      --panel: #ffffff;
      --panel-soft: #f8fbfd;
      --ink: #14212d;
      --muted: #607282;
      --line: #d7e1ea;
      --blue: #255f8f;
      --green: #35754f;
      --red: #9b3f3f;
      --gold: #80612a;
      --shadow: 0 10px 28px rgba(20, 33, 45, 0.08);
    }
    * { box-sizing: border-box; }
    body { margin: 0; background: var(--bg); color: var(--ink); font-family: "Segoe UI", Arial, sans-serif; line-height: 1.45; }
    header { background: #102a43; color: #fff; padding: 24px 32px 22px; }
    .hero { width: min(1280px, 100%); margin: 0 auto; display: grid; grid-template-columns: 1fr auto; gap: 20px; align-items: center; }
    header h1 { margin: 0 0 6px; font-size: 28px; letter-spacing: 0; }
    header p { margin: 0; color: #d9e2ec; max-width: 840px; }
    main { width: min(1280px, calc(100% - 32px)); margin: 22px auto 48px; }
    .status { color: var(--muted); }
    .grid { display: grid; gap: 16px; }
    .kpis { grid-template-columns: repeat(4, minmax(0, 1fr)); }
    .charts { grid-template-columns: repeat(2, minmax(0, 1fr)); margin-top: 16px; }
    .panel { background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 16px; box-shadow: var(--shadow); }
    .panel h2 { margin: 0 0 12px; font-size: 18px; letter-spacing: 0; }
    .label { color: var(--muted); font-size: 13px; margin-bottom: 6px; }
    .value { font-size: 25px; font-weight: 750; }
    .note { color: var(--muted); font-size: 13px; margin-top: 4px; }
    .warning { border-left: 4px solid var(--gold); background: #fffaf0; color: #4f3f11; box-shadow: none; margin-top: 16px; }
    img { width: 100%; display: block; border: 1px solid var(--line); border-radius: 6px; background: #fff; }
    table { width: 100%; border-collapse: collapse; font-size: 14px; }
    th, td { padding: 9px 8px; border-bottom: 1px solid var(--line); text-align: right; white-space: nowrap; }
    th:first-child, td:first-child { text-align: left; }
    th { color: var(--muted); background: #f8fafc; }
    .tables { grid-template-columns: 1fr; margin-top: 16px; }
    .actions, .controls { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; margin-bottom: 16px; }
    button, .button, select {
      min-height: 38px;
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 8px 12px;
      background: var(--panel);
      color: var(--ink);
      font-weight: 650;
      text-decoration: none;
      cursor: pointer;
    }
    button.primary, .button.primary { background: var(--blue); color: #fff; border-color: var(--blue); }
    button.active { background: #e6f0f7; border-color: #9cc4df; color: #123e5f; }
    button:hover, .button:hover, select:hover { border-color: #9cc4df; }
    .mode-toggle { display: inline-flex; gap: 6px; padding: 4px; border: 1px solid rgba(255,255,255,0.25); border-radius: 8px; background: rgba(255,255,255,0.1); }
    .mode-toggle button { min-height: 32px; color: #fff; border-color: transparent; background: transparent; }
    .mode-toggle button.active { color: #102a43; background: #fff; }
    .section { display: none; }
    .section.active { display: block; }
    .meta { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 10px; margin: 16px 0; }
    .meta-item { border: 1px solid var(--line); border-radius: 6px; padding: 10px; background: var(--panel-soft); }
    .meta-item span { display: block; color: var(--muted); font-size: 12px; margin-bottom: 4px; }
    .codebox { background: #0f1720; color: #d9e2ec; border-radius: 8px; padding: 14px; overflow: auto; font-family: Consolas, monospace; font-size: 13px; }
    .toast { position: fixed; right: 18px; bottom: 18px; padding: 10px 14px; background: #102a43; color: white; border-radius: 6px; opacity: 0; transform: translateY(8px); transition: 0.2s ease; }
    .toast.show { opacity: 1; transform: translateY(0); }
    .developer-only { display: none; }
    body.dev .developer-only { display: block; }
    @media (max-width: 900px) {
      .hero { grid-template-columns: 1fr; }
      .kpis, .charts, .meta { grid-template-columns: 1fr; }
      main { width: min(100% - 20px, 1280px); }
      header { padding: 22px 18px; }
      table { font-size: 12px; }
      th, td { padding: 7px 6px; }
    }
  </style>
</head>
<body>
  <header>
    <div class="hero">
      <div>
        <h1>Multi-Factor Stock Research Dashboard</h1>
        <p>Interactive local view for model ranking quality, Top-N portfolio backtests, benchmark comparison, and generated artifacts.</p>
      </div>
      <div class="mode-toggle" aria-label="Mode toggle">
        <button id="user-mode" class="active" type="button">User</button>
        <button id="dev-mode" type="button">Developer</button>
      </div>
    </div>
  </header>
  <main>
    <div class="actions">
      <a class="button primary" href="/reports/research_report.html" target="_blank">Open Report</a>
      <a class="button" href="/reports/backtest_metrics.csv" target="_blank">Backtest CSV</a>
      <a class="button" href="/reports/model_metrics.csv" target="_blank">Model CSV</a>
      <button id="refresh" type="button">Refresh Data</button>
      <button id="copy-sample" type="button">Copy Sample Run</button>
      <button id="copy-real" type="button">Copy Real-Data Run</button>
    </div>
    <div class="controls">
      <button class="tab active" data-tab="overview" type="button">Overview</button>
      <button class="tab" data-tab="charts" type="button">Charts</button>
      <button class="tab" data-tab="tables" type="button">Tables</button>
      <select id="model-filter" aria-label="Select model"></select>
    </div>
    <div id="status" class="status">Loading dashboard data...</div>

    <section id="overview" class="section active">
      <section class="grid kpis" id="kpis"></section>
      <section class="meta" id="meta"></section>
      <section class="panel warning">If this was generated with sample data, use it for workflow validation only. Use real-data metrics for resumes.</section>
    </section>

    <section id="charts" class="section">
      <section class="grid charts">
        <div class="panel"><h2>Normalized NAV</h2><img src="/reports/nav_curve.png" alt="NAV curve"></div>
        <div class="panel"><h2>Drawdown</h2><img src="/reports/drawdown_curve.png" alt="Drawdown curve"></div>
        <div class="panel"><h2>Model Metrics</h2><img src="/reports/model_metrics.png" alt="Model metrics"></div>
        <div class="panel"><h2>Backtest Metrics</h2><img src="/reports/backtest_metrics.png" alt="Backtest metrics"></div>
      </section>
    </section>

    <section id="tables" class="section">
      <section class="grid tables">
        <div class="panel"><h2>Backtest Metrics</h2><div id="backtest-table"></div></div>
        <div class="panel"><h2>Model Metrics</h2><div id="model-table"></div></div>
      </section>
    </section>

    <section class="panel developer-only">
      <h2>Developer API</h2>
      <div class="codebox" id="developer-panel">Loading artifacts...</div>
    </section>
  </main>
  <div class="toast" id="toast">Copied</div>
  <script>
    const pct = value => `${(Number(value) * 100).toFixed(2)}%`;
    const num = (value, digits = 4) => Number(value).toFixed(digits);
    let state = { summary: null, backtest: [], model: [], artifacts: {}, selectedModel: 'all' };

    async function getJson(url) {
      const response = await fetch(url);
      if (!response.ok) throw new Error(`${url} failed`);
      return response.json();
    }

    function selectedRows(rows) {
      return state.selectedModel === 'all' ? rows : rows.filter(row => row.model === state.selectedModel);
    }

    function renderKpis(summary) {
      const selectedBacktest = selectedRows(state.backtest);
      const selectedModelMetrics = selectedRows(state.model);
      const row = selectedBacktest.length ? selectedBacktest[0] : null;
      const signalRow = selectedModelMetrics.length ? selectedModelMetrics[0] : null;
      const cards = [
        ['Selected Model', state.selectedModel === 'all' ? summary.best_sharpe_model : state.selectedModel, state.selectedModel === 'all' ? `Best Sharpe ${num(summary.best_sharpe, 2)}` : 'Manual selection'],
        ['Cumulative Return', pct(row ? row.cumulative_return : summary.best_model_cumulative_return), `Benchmark ${pct(row ? row.benchmark_cumulative_return : summary.benchmark_cumulative_return)}`],
        ['Max Drawdown', pct(row ? row.max_drawdown : summary.best_model_max_drawdown), 'Lower drawdown is better'],
        ['RankIC Mean', signalRow ? num(signalRow.rank_ic_mean) : num(summary.best_rank_ic), `Signal model ${signalRow ? signalRow.model : summary.best_rank_ic_model}`],
      ];
      document.getElementById('kpis').innerHTML = cards.map(([label, value, note]) => `
        <div class="panel">
          <div class="label">${label}</div>
          <div class="value">${value}</div>
          <div class="note">${note}</div>
        </div>
      `).join('');
      document.getElementById('status').textContent =
        `Period ${summary.start_date} to ${summary.end_date} | Benchmark ${summary.benchmark} | Top-${summary.top_n} | Rebalance ${summary.rebalance_frequency}`;
      document.getElementById('meta').innerHTML = [
        ['Benchmark', summary.benchmark],
        ['Models', summary.models.join(', ')],
        ['Top-N', summary.top_n],
        ['Rebalance', summary.rebalance_frequency],
        ['Cost', summary.transaction_cost],
      ].map(([label, value]) => `<div class="meta-item"><span>${label}</span>${value}</div>`).join('');
    }

    function renderBacktestTable(rows) {
      rows = selectedRows(rows);
      document.getElementById('backtest-table').innerHTML = `
        <table><thead><tr>
          <th>Model</th><th>Cumulative</th><th>Annualized</th><th>Sharpe</th><th>Max DD</th><th>Excess</th><th>Win Rate</th>
        </tr></thead><tbody>
          ${rows.map(row => `<tr>
            <td>${row.model}</td>
            <td>${pct(row.cumulative_return)}</td>
            <td>${pct(row.annualized_return)}</td>
            <td>${num(row.sharpe_ratio, 2)}</td>
            <td>${pct(row.max_drawdown)}</td>
            <td>${pct(row.excess_cumulative_return)}</td>
            <td>${pct(row.win_rate)}</td>
          </tr>`).join('')}
        </tbody></table>`;
    }

    function renderModelTable(rows) {
      rows = selectedRows(rows);
      document.getElementById('model-table').innerHTML = `
        <table><thead><tr>
          <th>Model</th><th>MSE</th><th>MAE</th><th>Directional</th><th>RankIC</th><th>RankIC IR</th>
        </tr></thead><tbody>
          ${rows.map(row => `<tr>
            <td>${row.model}</td>
            <td>${num(row.mse)}</td>
            <td>${num(row.mae)}</td>
            <td>${pct(row.directional_accuracy)}</td>
            <td>${num(row.rank_ic_mean)}</td>
            <td>${num(row.rank_ic_ir)}</td>
          </tr>`).join('')}
        </tbody></table>`;
    }

    function renderModelFilter(models) {
      const select = document.getElementById('model-filter');
      const current = select.value || 'all';
      select.innerHTML = `<option value="all">All models</option>` + models.map(model => `<option value="${model}">${model}</option>`).join('');
      select.value = models.includes(current) ? current : 'all';
      state.selectedModel = select.value;
    }

    function renderDeveloperPanel() {
      const endpoints = ['/api/summary', '/api/model-metrics', '/api/backtest-metrics', '/api/nav', '/api/artifacts'];
      document.getElementById('developer-panel').textContent =
        'Endpoints:\n' + endpoints.map(item => `  ${item}`).join('\n') +
        '\n\nArtifacts:\n' + Object.entries(state.artifacts).map(([name, path]) => `  ${name}: ${path}`).join('\n');
    }

    function renderAll() {
      renderModelFilter(state.summary.models);
      renderKpis(state.summary);
      renderBacktestTable(state.backtest);
      renderModelTable(state.model);
      renderDeveloperPanel();
    }

    async function loadData() {
      try {
        const [summary, backtest, model, artifacts] = await Promise.all([
          getJson('/api/summary'),
          getJson('/api/backtest-metrics'),
          getJson('/api/model-metrics'),
          getJson('/api/artifacts'),
        ]);
        state = { ...state, summary, backtest, model, artifacts };
        renderAll();
      } catch (error) {
        document.getElementById('status').textContent = `Failed to load dashboard: ${error.message}`;
      }
    }

    function showToast(message) {
      const toast = document.getElementById('toast');
      toast.textContent = message;
      toast.classList.add('show');
      setTimeout(() => toast.classList.remove('show'), 1600);
    }

    async function copyText(text) {
      await navigator.clipboard.writeText(text);
      showToast('Copied command');
    }

    document.querySelectorAll('.tab').forEach(button => {
      button.addEventListener('click', () => {
        document.querySelectorAll('.tab').forEach(item => item.classList.remove('active'));
        document.querySelectorAll('.section').forEach(item => item.classList.remove('active'));
        button.classList.add('active');
        document.getElementById(button.dataset.tab).classList.add('active');
      });
    });
    document.getElementById('user-mode').addEventListener('click', () => {
      document.body.classList.remove('dev');
      document.getElementById('user-mode').classList.add('active');
      document.getElementById('dev-mode').classList.remove('active');
    });
    document.getElementById('dev-mode').addEventListener('click', () => {
      document.body.classList.add('dev');
      document.getElementById('dev-mode').classList.add('active');
      document.getElementById('user-mode').classList.remove('active');
    });
    document.getElementById('model-filter').addEventListener('change', event => {
      state.selectedModel = event.target.value;
      renderAll();
    });
    document.getElementById('refresh').addEventListener('click', loadData);
    document.getElementById('copy-sample').addEventListener('click', () => copyText('python -m src.run_full_pipeline --config config.yaml --sample-data'));
    document.getElementById('copy-real').addEventListener('click', () => copyText('python -m src.run_full_pipeline --config config.yaml --force-download'));
    loadData();
  </script>
</body>
</html>"""


if __name__ == "__main__":
    main()
