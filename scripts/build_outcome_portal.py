#!/usr/bin/env python3
"""Generates both:
  1. `docs/index.html`    — English PoC Architecture, 2-Tier Token Diet & Outcome Verification Portal
  2. `docs/index_ko.html` — Korean Verification Portal (all technical nouns in original English)
from `benchmarks/scenario_benchmark_results.json`, featuring:
  - Live `As-Is` vs `To-Be` A/B comparisons across Scenarios S1–S5
  - Real `Vertex AI usage_metadata` (`prompt_token_count`) measurements
  - Token development over the S4 session and a list-price cost calculator, both from measured data
"""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BENCHMARK_JSON = REPO_ROOT / "benchmarks" / "scenario_benchmark_results.json"
OUT_HTML_EN = REPO_ROOT / "docs" / "index.html"
OUT_HTML_KO = REPO_ROOT / "docs" / "index_ko.html"

SHARED_CSS = r"""
    :root {
      --bg: #F8F9FA;
      --surface: #FFFFFF;
      --surface-subtle: #F1F3F4;
      --border: #DADCE0;
      --border-strong: #BDC1C6;
      --text: #202124;
      --text-secondary: #5F6368;
      --blue: #1A73E8;
      --blue-soft: #E8F0FE;
      --green: #137333;
      --green-soft: #E6F4EA;
      --amber: #B06000;
      --amber-soft: #FEF7E0;
      --red: #C5221F;
      --red-soft: #FCE8E6;
      --code-bg: #1E222A;
      --code-text: #E8EAED;
      --radius: 10px;
      --shadow-sm: 0 1px 3px rgba(32,33,36,0.06);
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      max-width: 100%;
      overflow-x: hidden;
      scroll-behavior: smooth;
    }
    body {
      font-family: 'Inter', 'Noto Sans KR', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.68;
      font-size: 15px;
      word-break: keep-all;
      overflow-wrap: break-word;
      -webkit-font-smoothing: antialiased;
    }
    code, pre, .mono {
      font-family: 'Roboto Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    }
    p code, li code, td code, .kpi-sub .mono, .sub-box .mono, .info-card .mono, .route-trace {
      overflow-wrap: anywhere;
      word-break: break-word;
    }

    .topbar {
      position: sticky;
      top: 0;
      z-index: 100;
      background: rgba(255, 255, 255, 0.96);
      backdrop-filter: blur(8px);
      border-bottom: 1px solid var(--border);
    }
    .topbar-inner {
      max-width: 1240px;
      margin: 0 auto;
      padding: 12px 24px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
      font-weight: 700;
      font-size: 14.5px;
      color: var(--text);
      text-decoration: none;
      min-width: 0;
    }
    .brand-mark {
      flex-shrink: 0;
      display: inline-flex;
      width: 10px;
      height: 24px;
      border-radius: 3px;
      background: linear-gradient(180deg, #4285F4 0 25%, #EA4335 25% 50%, #FBBC04 50% 75%, #34A853 75% 100%);
    }
    .nav-links { display: flex; gap: 4px; flex-wrap: wrap; }
    .nav-links a {
      text-decoration: none;
      color: var(--text-secondary);
      font-size: 13px;
      font-weight: 600;
      padding: 6px 10px;
      border-radius: 6px;
      transition: background 0.15s, color 0.15s;
    }
    .nav-links a:hover { background: var(--blue-soft); color: var(--blue); }
    .topbar-right { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
    .gh-link {
      text-decoration: none;
      font-size: 12px;
      font-weight: 700;
      padding: 5px 11px;
      border-radius: 7px;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--text);
      transition: border-color 0.15s, color 0.15s;
    }
    .gh-link:hover { border-color: var(--blue); color: var(--blue); }
    .lang-switch {
      display: inline-flex;
      border: 1px solid var(--border);
      border-radius: 7px;
      overflow: hidden;
      background: var(--surface-subtle);
    }
    .lang-switch a {
      text-decoration: none;
      font-size: 12px;
      font-weight: 700;
      padding: 5px 10px;
      color: var(--text-secondary);
    }
    .lang-switch a.active { background: var(--blue); color: #FFFFFF; }
    .lang-switch a:not(.active):hover { color: var(--blue); background: #FFFFFF; }
    .env-pill {
      font-size: 12px;
      font-weight: 600;
      padding: 5px 10px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      color: var(--text-secondary);
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }
    .status-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--green); flex-shrink: 0; }

    .container {
      width: 100%;
      max-width: 1240px;
      margin: 0 auto;
      padding: 32px 24px 72px;
    }
    section { margin-bottom: 52px; scroll-margin-top: 76px; width: 100%; min-width: 0; }
    .eyebrow {
      display: inline-block;
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--blue);
      background: var(--blue-soft);
      padding: 4px 10px;
      border-radius: 4px;
      margin-bottom: 12px;
    }
    h1 { font-size: 29px; line-height: 1.3; font-weight: 700; letter-spacing: -0.02em; margin-bottom: 14px; max-width: 1020px; }
    h2 { font-size: 22px; line-height: 1.34; font-weight: 700; letter-spacing: -0.01em; margin-bottom: 8px; }
    h3 { font-size: 16px; line-height: 1.4; font-weight: 700; margin-bottom: 8px; }
    .lead { font-size: 15.6px; color: var(--text-secondary); max-width: 980px; margin-bottom: 24px; }
    .section-desc { color: var(--text-secondary); max-width: 960px; margin-bottom: 20px; font-size: 14.5px; }

    .hero-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 28px;
      box-shadow: var(--shadow-sm);
      width: 100%;
      min-width: 0;
    }
    .meta-strip {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-bottom: 24px;
      padding-bottom: 20px;
      border-bottom: 1px solid var(--border);
    }
    .meta-chip {
      font-size: 12.5px;
      background: var(--surface-subtle);
      border: 1px solid var(--border);
      padding: 5px 11px;
      border-radius: 6px;
      max-width: 100%;
      overflow-wrap: anywhere;
    }
    .meta-chip strong { color: var(--text-secondary); font-weight: 600; margin-right: 4px; }

    /* Safe CSS Grids (`minmax(0, 1fr)` + `min-width: 0` on all children) */
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 16px;
      margin-top: 8px;
    }
    @media (max-width: 1080px) { .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    @media (max-width: 600px) { .kpi-grid { grid-template-columns: minmax(0, 1fr); } }

    .two-col {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 16px;
      margin-bottom: 18px;
    }
    @media (max-width: 960px) { .two-col { grid-template-columns: minmax(0, 1fr); } }

    /* Vertical Stack List (아래로 리스팅하는 구조) for text-heavy / table-heavy content */
    .stack-list {
      display: flex;
      flex-direction: column;
      gap: 16px;
      margin-bottom: 18px;
      width: 100%;
      min-width: 0;
    }

    .kpi-grid > *, .two-col > *, .stack-list > *, .metric-ribbon > *, .calc-grid > *, .story-grid > * {
      min-width: 0;
      max-width: 100%;
    }

    .story-grid {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 16px;
      margin-top: 20px;
    }
    @media (max-width: 1040px) { .story-grid { grid-template-columns: minmax(0, 1fr); } }

    .story-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-top: 3px solid var(--blue);
      border-radius: var(--radius);
      padding: 20px 22px;
      box-shadow: var(--shadow-sm);
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .story-card.pain { border-top-color: var(--red); }
    .story-card.approach { border-top-color: var(--blue); }
    .story-card.outcome { border-top-color: var(--green); }
    .story-intro {
      font-size: 13.6px;
      color: var(--text);
      line-height: 1.56;
    }
    .story-list {
      font-size: 13.4px;
      padding-left: 18px;
      color: var(--text-secondary);
      line-height: 1.58;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .story-list strong { color: var(--text); }
    .jump-chip-row {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: auto;
      padding-top: 12px;
      border-top: 1px solid var(--surface-subtle);
    }
    .jump-chip {
      appearance: none;
      border: 1px solid #C2D7FA;
      background: #F8FAFD;
      color: #174EA6;
      border-radius: 6px;
      padding: 5px 9px;
      font-size: 12px;
      font-weight: 600;
      font-family: inherit;
      cursor: pointer;
      transition: background 0.15s, border-color 0.15s;
    }
    .jump-chip:hover {
      background: var(--blue-soft);
      border-color: var(--blue);
    }
    .btn-jump-wb {
      margin-left: auto;
      text-decoration: none;
      font-size: 12.5px;
      font-weight: 700;
      padding: 5px 12px;
      border-radius: 6px;
      background: var(--blue);
      color: #FFFFFF;
      border: 1px solid var(--blue);
      transition: opacity 0.15s;
      white-space: nowrap;
    }
    .btn-jump-wb:hover { opacity: 0.9; }
    @media (max-width: 640px) { .btn-jump-wb { margin-left: 0; white-space: normal; } }

    .kpi-card {
      background: var(--bg);
      border: 1px solid var(--border);
      border-top: 3px solid var(--blue);
      border-radius: 8px;
      padding: 18px;
    }
    .kpi-card.green { border-top-color: var(--green); }
    .kpi-card.amber { border-top-color: var(--amber); }
    .kpi-label { font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; color: var(--text-secondary); margin-bottom: 6px; }
    .kpi-value { font-size: 28px; font-weight: 700; color: var(--text); letter-spacing: -0.02em; line-height: 1.15; margin-bottom: 6px; }
    .kpi-card.green .kpi-value { color: var(--green); }
    .kpi-card.blue .kpi-value { color: var(--blue); }
    .kpi-sub { font-size: 12.8px; color: var(--text-secondary); line-height: 1.52; }

    .info-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 22px;
      box-shadow: var(--shadow-sm);
      width: 100%;
      min-width: 0;
    }
    .tag {
      display: inline-block;
      font-size: 11.5px;
      font-weight: 700;
      padding: 3px 9px;
      border-radius: 4px;
      margin-bottom: 8px;
      max-width: 100%;
    }
    .tag-red { background: var(--red-soft); color: var(--red); }
    .tag-green { background: var(--green-soft); color: var(--green); }
    .tag-blue { background: var(--blue-soft); color: var(--blue); }
    .tag-amber { background: var(--amber-soft); color: var(--amber); }

    .tab-bar { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 16px; }
    .tab-btn {
      appearance: none;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text-secondary);
      padding: 9px 14px;
      border-radius: 8px;
      font-size: 13.3px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s;
      font-family: inherit;
      text-align: left;
    }
    .tab-btn:hover { border-color: var(--blue); color: var(--blue); }
    .tab-btn.active {
      background: var(--blue);
      border-color: var(--blue);
      color: #FFFFFF;
      box-shadow: 0 2px 6px rgba(26, 115, 232, 0.24);
    }

    .diagram-frame {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 20px;
      box-shadow: var(--shadow-sm);
      width: 100%;
      min-width: 0;
    }
    .diagram-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 16px;
      margin-bottom: 14px;
      padding-bottom: 12px;
      border-bottom: 1px solid var(--surface-subtle);
      flex-wrap: wrap;
    }
    .diagram-header > div { flex: 1 1 520px; min-width: 0; }
    .diagram-canvas {
      width: 100%;
      overflow-x: auto;
      background: #FFFFFF;
      border: 1px solid var(--surface-subtle);
      border-radius: 8px;
      padding: 12px;
      text-align: center;
    }
    .diagram-canvas img { max-width: 100%; height: auto; display: block; margin: 0 auto; cursor: zoom-in; }

    /* Tables: wrap cleanly inside container; scroll horizontally ONLY inside .table-wrap when needed */
    .table-wrap {
      width: 100%;
      max-width: 100%;
      overflow-x: auto;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow-sm);
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13.3px;
    }
    th {
      background: var(--surface-subtle);
      color: var(--text);
      font-weight: 700;
      text-align: left;
      padding: 11px 13px;
      border-bottom: 1px solid var(--border);
      white-space: normal;
      line-height: 1.45;
      overflow-wrap: anywhere;
    }
    td {
      padding: 11px 13px;
      border-bottom: 1px solid #ECEFF1;
      vertical-align: top;
      line-height: 1.55;
      overflow-wrap: anywhere;
    }
    .matrix-table {
      table-layout: fixed;
      min-width: 760px;
    }
    .matrix-table th:nth-child(1), .matrix-table td:nth-child(1) { width: 17%; }
    .matrix-table th:nth-child(2), .matrix-table td:nth-child(2) { width: 26%; }
    .matrix-table th:nth-child(3), .matrix-table td:nth-child(3) { width: 25%; }
    .matrix-table th:nth-child(4), .matrix-table td:nth-child(4) { width: 32%; }

    .data-table th { white-space: nowrap; }
    .data-table td { white-space: normal; }
    tr:last-child td { border-bottom: none; }
    tr.highlight-row td { background: #F4F8FE; }

    .scenario-shell {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 24px;
      box-shadow: var(--shadow-sm);
      width: 100%;
      min-width: 0;
    }
    .scenario-top {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 14px;
      flex-wrap: wrap;
      padding-bottom: 16px;
      border-bottom: 1px solid var(--border);
      margin-bottom: 18px;
    }
    .scenario-top > div {
      flex: 1 1 560px;
      min-width: 0;
    }
    .route-trace {
      font-size: 12.2px;
      background: var(--blue-soft);
      color: #174EA6;
      padding: 7px 12px;
      border-radius: 6px;
      display: block;
      width: 100%;
      margin-top: 8px;
      font-weight: 500;
      line-height: 1.5;
    }
    .btn-live {
      flex-shrink: 0;
      appearance: none;
      border: 1px solid var(--green);
      background: var(--green);
      color: #FFFFFF;
      font-family: inherit;
      font-size: 13px;
      font-weight: 600;
      padding: 9px 16px;
      border-radius: 7px;
      cursor: pointer;
    }
    .btn-live:hover { opacity: 0.92; }
    .btn-live:disabled { background: var(--surface-subtle); border-color: var(--border); color: var(--text-secondary); cursor: not-allowed; }
    .btn-outline {
      flex-shrink: 0;
      appearance: none;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--text);
      font-family: inherit;
      font-size: 12.5px;
      font-weight: 600;
      padding: 6px 12px;
      border-radius: 6px;
      cursor: pointer;
    }
    .btn-outline:hover { border-color: var(--blue); color: var(--blue); }

    .sub-box {
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 15px 18px;
      width: 100%;
      min-width: 0;
    }
    .sub-box.asis-border { border-left: 4px solid var(--red); }
    .sub-box.tobe-border { border-left: 4px solid var(--green); }
    .sub-box-title {
      font-size: 11.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--text-secondary);
      margin-bottom: 6px;
    }

    /* Vertical 4-Scope State Rows */
    .scope-list {
      display: flex;
      flex-direction: column;
      gap: 8px;
      margin-bottom: 18px;
      width: 100%;
    }
    .scope-row {
      display: grid;
      grid-template-columns: 220px minmax(0, 1fr);
      gap: 14px;
      align-items: baseline;
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 11px 16px;
      font-size: 13.3px;
    }
    @media (max-width: 720px) {
      .scope-row { grid-template-columns: minmax(0, 1fr); gap: 4px; }
    }
    .scope-key {
      font-size: 12px;
      font-weight: 700;
      color: var(--text-secondary);
      text-transform: uppercase;
      letter-spacing: 0.03em;
    }

    .prompt-box {
      background: #F8FAFD;
      border: 1px solid #C2D7FA;
      border-left: 4px solid var(--blue);
      border-radius: 8px;
      padding: 14px 16px;
      margin-bottom: 18px;
      font-size: 14.2px;
      font-weight: 500;
      width: 100%;
      min-width: 0;
    }

    .metric-ribbon {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 12px;
      margin-bottom: 18px;
    }
    @media (max-width: 900px) { .metric-ribbon { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    @media (max-width: 520px) { .metric-ribbon { grid-template-columns: minmax(0, 1fr); } }
    .metric-cell { background: var(--surface-subtle); border-radius: 8px; padding: 11px 14px; }
    .metric-cell .m-k { font-size: 11.5px; color: var(--text-secondary); font-weight: 600; }
    .metric-cell .m-v { font-size: 16.5px; font-weight: 700; color: var(--text); margin-top: 3px; overflow-wrap: anywhere; }
    .metric-cell .m-v.good { color: var(--green); }

    pre.sql-block {
      width: 100%;
      max-width: 100%;
      background: var(--code-bg);
      color: var(--code-text);
      padding: 14px 16px;
      border-radius: 8px;
      font-size: 12.2px;
      line-height: 1.58;
      overflow-x: auto;
      white-space: pre;
      max-height: 340px;
    }
    .answer-box {
      background: #FFFFFF;
      border: 1px solid var(--border);
      border-left: 4px solid var(--green);
      border-radius: 8px;
      padding: 16px 18px;
      font-size: 14px;
      width: 100%;
      min-width: 0;
    }
    .answer-box p { margin-bottom: 8px; }
    .answer-box ul { margin-left: 20px; margin-bottom: 8px; }

    .evidence-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
      margin-bottom: 8px;
    }
    .evidence-header .tag { margin-bottom: 0; }

    .live-output {
      margin-top: 16px;
      background: #F0FDF4;
      border: 1px solid #86EFAC;
      border-radius: 8px;
      padding: 16px;
      display: none;
      width: 100%;
      min-width: 0;
    }
    .live-output.visible { display: block; }

    /* Progressive S1->S5 Architecture & Live Token Tracker */
    .prog-tracker-card {
      background: var(--surface);
      border: 1px solid #C2D7FA;
      border-top: 4px solid var(--blue);
      border-radius: var(--radius);
      padding: 20px 22px;
      margin-bottom: 18px;
      box-shadow: var(--shadow-sm);
      width: 100%;
      min-width: 0;
    }
    .prog-tracker-head {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 14px;
      padding-bottom: 12px;
      border-bottom: 1px solid var(--surface-subtle);
    }
    .prog-step-strip {
      display: grid;
      grid-template-columns: repeat(5, minmax(0, 1fr));
      gap: 8px;
      margin-bottom: 16px;
    }
    @media (max-width: 960px) { .prog-step-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    @media (max-width: 560px) { .prog-step-strip { grid-template-columns: minmax(0, 1fr); } }
    .prog-step-pill {
      border: 1px solid var(--border);
      background: var(--bg);
      border-radius: 8px;
      padding: 10px 12px;
      cursor: pointer;
      transition: all 0.15s;
      min-width: 0;
    }
    .prog-step-pill:hover { border-color: var(--blue); }
    .prog-step-pill.active-step {
      border-color: var(--blue);
      background: #F4F8FE;
      box-shadow: 0 1px 4px rgba(26, 115, 232, 0.16);
    }
    .prog-step-pill.live-done {
      border-color: #86EFAC;
      background: #F0FDF4;
    }
    .prog-bar-rows {
      display: flex;
      flex-direction: column;
      gap: 10px;
      width: 100%;
    }
    .prog-bar-row {
      display: grid;
      grid-template-columns: 185px minmax(0, 1fr) 195px;
      gap: 12px;
      align-items: center;
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 9px 13px;
      font-size: 12.5px;
    }
    @media (max-width: 860px) {
      .prog-bar-row { grid-template-columns: minmax(0, 1fr); gap: 6px; }
    }
    .dual-bar-track {
      display: flex;
      flex-direction: column;
      gap: 5px;
      width: 100%;
      min-width: 0;
    }
    .bar-line {
      display: flex;
      align-items: center;
      gap: 8px;
      width: 100%;
    }
    .bar-fill-asis {
      height: 8px;
      background: #EA4335;
      border-radius: 4px;
      min-width: 4px;
      transition: width 0.35s ease;
    }
    .bar-fill-tobe {
      height: 8px;
      background: #137333;
      border-radius: 4px;
      min-width: 4px;
      transition: width 0.35s ease;
    }

    /* Interactive Evaluator Prompt Workbench inside Scenario Detail */
    .workbench-box {
      background: #F4F8FE;
      border: 1px solid #AECBFA;
      border-left: 4px solid var(--blue);
      border-radius: 10px;
      padding: 18px 20px;
      margin-bottom: 20px;
      width: 100%;
      min-width: 0;
    }
    .wb-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
      margin-bottom: 10px;
    }
    .preset-row {
      display: flex;
      gap: 7px;
      flex-wrap: wrap;
      margin-bottom: 10px;
    }
    .preset-chip {
      appearance: none;
      border: 1px solid #C2D7FA;
      background: #FFFFFF;
      color: #174EA6;
      font-family: inherit;
      font-size: 12px;
      font-weight: 600;
      padding: 5px 10px;
      border-radius: 999px;
      cursor: pointer;
      text-align: left;
    }
    .preset-chip:hover { background: var(--blue); color: #FFFFFF; border-color: var(--blue); }
    .wb-textarea {
      width: 100%;
      min-height: 78px;
      resize: vertical;
      border: 1px solid var(--border-strong);
      border-radius: 8px;
      padding: 11px 13px;
      font-family: inherit;
      font-size: 13.8px;
      line-height: 1.52;
      color: var(--text);
      background: #FFFFFF;
      margin-bottom: 10px;
    }
    .wb-textarea:focus { outline: 2px solid var(--blue); border-color: var(--blue); }
    .wb-actions {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }
    .wb-btn-group {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      align-items: center;
    }
    .btn-next-step {
      appearance: none;
      border: 1px solid var(--blue);
      background: #FFFFFF;
      color: var(--blue);
      font-family: inherit;
      font-size: 12.8px;
      font-weight: 600;
      padding: 8px 14px;
      border-radius: 7px;
      cursor: pointer;
    }
    .btn-next-step:hover { background: var(--blue); color: #FFFFFF; }

    /* Live execution flow */
    .flow-box { margin: 14px 0 12px; background: #FFFFFF; border: 1px solid var(--border); border-radius: 10px; padding: 12px 14px; }
    .flow-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; flex-wrap: wrap; margin-bottom: 8px; }
    .flow-title { font-size: 13.5px; font-weight: 700; }
    .flow-desc { font-size: 12.3px; color: var(--text-secondary); margin-top: 2px; max-width: 860px; }
    .flow-svg-wrap { overflow-x: auto; }
    .flow-svg-wrap svg { width: 100%; min-width: 720px; height: auto; display: block; }
    .flow-status { font-size: 12px; margin-top: 6px; overflow-wrap: anywhere; color: var(--text-secondary); }
    .flow-status b { color: var(--text); }
    .flow-legend { display: flex; gap: 14px; flex-wrap: wrap; font-size: 11.6px; color: var(--text-secondary); margin-top: 8px; }
    .flow-chip { display: inline-block; width: 12px; height: 12px; border-radius: 3px; border: 2px solid #BDC1C6; margin-right: 5px; vertical-align: -2px; background: #FFFFFF; }
    .flow-chip.active { border-color: #1A73E8; background: #E8F0FE; }
    .flow-chip.done { border-color: #34A853; background: #F1F9F3; }
    .lf-node.lf-active .lf-box { stroke: #1A73E8; stroke-width: 3.4; fill: #E8F0FE; animation: lfPulse 1.1s ease-in-out infinite; }
    .lf-node.lf-done .lf-box { stroke: #34A853; stroke-width: 2.4; fill: #F1F9F3; }
    .lf-edge.lf-active .lf-line { stroke: #1A73E8; stroke-width: 3.4; stroke-dasharray: 8 6; animation: lfDash 0.7s linear infinite; }
    .lf-edge.lf-active .lf-head { fill: #1A73E8; }
    .lf-edge.lf-done .lf-line { stroke: #34A853; stroke-width: 2.6; }
    .lf-edge.lf-done .lf-head { fill: #34A853; }
    @keyframes lfPulse { 0%, 100% { stroke-opacity: 1; } 50% { stroke-opacity: 0.3; } }
    @keyframes lfDash { to { stroke-dashoffset: -14; } }

    .sse-log-box {
      background: #1E222A;
      color: #E8EAED;
      border-radius: 8px;
      padding: 12px 15px;
      font-size: 12.2px;
      line-height: 1.55;
      margin-top: 14px;
      max-height: 190px;
      overflow-y: auto;
      width: 100%;
    }
    .sse-item { margin-bottom: 4px; overflow-wrap: anywhere; }
    .sse-tag-asis { color: #FCA5A5; font-weight: 700; }
    .sse-tag-tobe { color: #86EFAC; font-weight: 700; }
    .sse-tag-both { color: #93C5FD; font-weight: 700; }
    .live-dual-card {
      margin-top: 14px;
      background: #FFFFFF;
      border: 2px solid #34A853;
      border-radius: 10px;
      padding: 18px 20px;
      width: 100%;
      min-width: 0;
    }
    .ref-divider {
      display: flex;
      align-items: center;
      gap: 10px;
      margin: 22px 0 14px;
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--text-secondary);
    }
    .ref-divider::after {
      content: "";
      flex: 1;
      height: 1px;
      background: var(--border);
    }

    .calc-grid {
      display: grid;
      grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr);
      gap: 20px;
      align-items: stretch;
    }
    @media (max-width: 960px) { .calc-grid { grid-template-columns: minmax(0, 1fr); } }
    .slider-group { margin-bottom: 16px; }
    .slider-head { display: flex; justify-content: space-between; gap: 10px; flex-wrap: wrap; font-size: 13.5px; font-weight: 600; margin-bottom: 6px; }
    input[type="range"] { width: 100%; accent-color: var(--blue); cursor: pointer; }
    .tco-result-box {
      background: #F4F8FE;
      border: 1px solid #C2D7FA;
      border-radius: var(--radius);
      padding: 22px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }
    .tco-tier-strip {
      border-top: 1px solid #C2D7FA;
      padding-top: 12px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      font-size: 13px;
    }
    .tco-tier-strip > div {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 12px;
      flex-wrap: wrap;
      background: #FFFFFF;
      border: 1px solid #DCE8FC;
      border-radius: 6px;
      padding: 8px 12px;
    }
    .savings-big { font-size: 32px; font-weight: 700; color: var(--green); letter-spacing: -0.02em; }

    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(32, 33, 36, 0.82);
      z-index: 999;
      display: none;
      align-items: center;
      justify-content: center;
      padding: 24px;
    }
    .modal-backdrop.open { display: flex; }
    .modal-box { background: #FFFFFF; border-radius: 10px; max-width: 96vw; max-height: 92vh; overflow: auto; padding: 20px; }
    .modal-box img { width: 100%; min-width: 980px; height: auto; display: block; }
    .footer {
      border-top: 1px solid var(--border);
      padding-top: 24px;
      color: var(--text-secondary);
      font-size: 13px;
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 12px;
    }
    .footer a { color: var(--blue); text-decoration: none; }

    /* --- 7-Slide Top-Fixed Selector Bar, TOC, Demo Guide & Stage Wizard --- */
    .topbar {
      box-shadow: 0 1px 4px rgba(32, 33, 36, 0.06);
    }
    .topbar-row-util {
      max-width: 1320px;
      margin: 0 auto;
      padding: 7px 22px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
      border-bottom: 1px solid #EEF0F4;
    }
    .brand {
      font-size: 13.8px;
      white-space: nowrap;
    }
    .topbar-right {
      gap: 8px;
    }
    .view-toggle-btn {
      appearance: none;
      font-family: inherit;
      font-size: 11.8px;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 6px;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--text);
      cursor: pointer;
      transition: border-color 0.15s, color 0.15s, background 0.15s;
      white-space: nowrap;
    }
    .view-toggle-btn:hover {
      border-color: var(--blue);
      color: var(--blue);
    }
    .view-toggle-btn.active-full {
      background: var(--blue-soft);
      border-color: var(--blue);
      color: var(--blue);
    }

    /* Row 2: Fixed-position Slide 1..7 Button Strip */
    .topbar-row-slides {
      background: #F8FAFD;
    }
    .topbar-row-slides-inner {
      max-width: 1320px;
      margin: 0 auto;
      padding: 6px 22px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      flex-wrap: wrap;
    }
    .slide-tab-strip {
      display: flex;
      align-items: center;
      gap: 5px;
      flex-wrap: wrap;
      flex: 1 1 auto;
      min-width: 0;
    }
    .slide-tab-btn {
      appearance: none;
      font-family: inherit;
      border: 1px solid #D5DCE6;
      background: #FFFFFF;
      color: var(--text-secondary);
      border-radius: 7px;
      padding: 5px 10px;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 12px;
      font-weight: 600;
      transition: background 0.15s, border-color 0.15s, color 0.15s, box-shadow 0.15s;
      white-space: nowrap;
    }
    .slide-tab-btn:hover {
      border-color: var(--blue);
      color: var(--blue);
      background: #F4F8FE;
    }
    .slide-tab-badge {
      font-size: 10.5px;
      font-weight: 700;
      padding: 1px 6px;
      border-radius: 4px;
      background: #EEF2F7;
      color: #3C4043;
      letter-spacing: 0.01em;
    }
    .slide-tab-btn.active {
      background: var(--blue);
      border-color: var(--blue);
      color: #FFFFFF;
      box-shadow: 0 1px 4px rgba(26, 115, 232, 0.28);
    }
    .slide-tab-btn.active .slide-tab-badge {
      background: rgba(255, 255, 255, 0.22);
      color: #FFFFFF;
    }
    .topbar-slide-arrows {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      flex-shrink: 0;
    }
    .top-arrow-btn {
      appearance: none;
      font-family: inherit;
      font-size: 12px;
      font-weight: 700;
      padding: 5px 11px;
      border-radius: 7px;
      border: 1px solid var(--border-strong);
      background: #FFFFFF;
      color: var(--text);
      cursor: pointer;
      transition: background 0.15s, border-color 0.15s, color 0.15s, opacity 0.15s;
      white-space: nowrap;
    }
    .top-arrow-btn:hover:not(:disabled) {
      border-color: var(--blue);
      color: var(--blue);
      background: #F4F8FE;
    }
    .top-arrow-btn.primary {
      background: var(--blue);
      border-color: var(--blue);
      color: #FFFFFF;
    }
    .top-arrow-btn.primary:hover:not(:disabled) {
      background: #1557B0;
      border-color: #1557B0;
      color: #FFFFFF;
    }
    .top-arrow-btn:disabled {
      opacity: 0.34;
      cursor: default;
    }
    body.scroll-mode .topbar-slide-arrows {
      display: none !important;
    }

    /* Slide visibility & directional transition in deck-mode */
    body.deck-mode .container {
      max-width: 1280px;
      padding-top: 14px;
      padding-bottom: 40px;
    }
    body.deck-mode section.portal-slide {
      display: none;
      margin-bottom: 18px;
    }
    body.deck-mode section.portal-slide.active-slide {
      display: block;
    }
    body.deck-mode section.portal-slide.anim-next {
      animation: deckSlideFromRight 0.22s cubic-bezier(0.22, 1, 0.36, 1);
    }
    body.deck-mode section.portal-slide.anim-prev {
      animation: deckSlideFromLeft 0.22s cubic-bezier(0.22, 1, 0.36, 1);
    }
    @keyframes deckSlideFromRight {
      from { opacity: 0; transform: translate3d(26px, 0, 0); }
      to   { opacity: 1; transform: translate3d(0, 0, 0); }
    }
    @keyframes deckSlideFromLeft {
      from { opacity: 0; transform: translate3d(-26px, 0, 0); }
      to   { opacity: 1; transform: translate3d(0, 0, 0); }
    }
    @media (prefers-reduced-motion: reduce) {
      body.deck-mode section.portal-slide.anim-next,
      body.deck-mode section.portal-slide.anim-prev,
      .stage-anim-next,
      .stage-anim-prev {
        animation: none !important;
      }
    }

    /* --- Slide 1: Cover Title + Brief Overview + Clickable Table of Contents --- */
    .onepager-shell {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px 24px;
      box-shadow: 0 2px 8px rgba(32, 33, 36, 0.05);
      display: flex;
      flex-direction: column;
      gap: 14px;
    }
    .op-header {
      border-bottom: 1px solid var(--border);
      padding-bottom: 11px;
    }
    .op-kicker-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
      margin-bottom: 6px;
    }
    .op-kicker {
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--blue);
      background: var(--blue-soft);
      padding: 3px 9px;
      border-radius: 4px;
    }
    .op-audience-note {
      font-size: 11.8px;
      font-weight: 600;
      color: var(--text-secondary);
      background: var(--surface-subtle);
      padding: 3px 9px;
      border-radius: 6px;
    }
    .op-title {
      font-size: 23px;
      line-height: 1.26;
      font-weight: 700;
      letter-spacing: -0.02em;
      color: var(--text);
      margin-bottom: 6px;
      max-width: 1140px;
    }
    .op-lead {
      font-size: 13.8px;
      line-height: 1.5;
      color: #3C4043;
      max-width: 1140px;
    }
    .op-summary-strip {
      display: grid;
      grid-template-columns: 1fr 1fr 1.05fr;
      gap: 12px;
    }
    @media (max-width: 980px) {
      .op-summary-strip { grid-template-columns: minmax(0, 1fr); }
    }
    .op-mini-box {
      border-radius: 9px;
      padding: 12px 14px;
      border: 1px solid var(--border);
      min-width: 0;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .op-mini-box.before {
      background: #FFFBFB;
      border-color: #F3C7C5;
    }
    .op-mini-box.after {
      background: #F7FBF8;
      border-color: #B7DFC2;
    }
    .op-mini-box.metrics {
      background: #F8FAFD;
      border-color: #D2E1F9;
    }
    .op-mini-title {
      font-size: 13.5px;
      font-weight: 700;
      color: var(--text);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
    }
    .op-mini-list {
      margin: 0;
      padding-left: 15px;
      font-size: 12.4px;
      line-height: 1.45;
      color: var(--text-secondary);
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .op-mini-list strong { color: var(--text); }
    .op-kpi-row {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 8px;
      margin-top: 2px;
    }
    .op-kpi-pill {
      background: #FFFFFF;
      border: 1px solid #DCE6F7;
      border-radius: 7px;
      padding: 7px 8px;
      text-align: center;
    }
    .op-kpi-pill .num {
      font-size: 15.5px;
      font-weight: 700;
      color: var(--green);
      line-height: 1.2;
    }
    .op-kpi-pill .lbl {
      font-size: 11px;
      color: var(--text-secondary);
      line-height: 1.3;
      margin-top: 2px;
    }

    /* Table of Contents Grid on Slide 1 */
    .toc-section-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
      margin-bottom: 8px;
    }
    .toc-section-title {
      font-size: 14px;
      font-weight: 700;
      color: var(--text);
      margin: 0;
    }
    .toc-grid {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 11px;
    }
    @media (max-width: 920px) {
      .toc-grid { grid-template-columns: minmax(0, 1fr); }
    }
    .toc-card {
      appearance: none;
      font-family: inherit;
      text-align: left;
      background: #FFFFFF;
      border: 1px solid var(--border);
      border-radius: 9px;
      padding: 12px 14px;
      cursor: pointer;
      display: flex;
      flex-direction: column;
      gap: 5px;
      transition: border-color 0.15s, box-shadow 0.15s, transform 0.12s, background 0.15s;
      min-width: 0;
    }
    .toc-card:hover {
      border-color: var(--blue);
      background: #F8FAFE;
      box-shadow: 0 3px 10px rgba(26, 115, 232, 0.10);
      transform: translateY(-1px);
    }
    .toc-card.featured {
      border-color: #90B8F8;
      background: #F4F8FE;
    }
    .toc-card-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
      width: 100%;
    }
    .toc-slide-num {
      font-size: 11px;
      font-weight: 700;
      color: var(--blue);
      background: var(--blue-soft);
      padding: 2px 8px;
      border-radius: 4px;
    }
    .toc-arrow {
      font-size: 12px;
      font-weight: 700;
      color: var(--blue);
    }
    .toc-card-title {
      font-size: 14px;
      font-weight: 700;
      color: var(--text);
      line-height: 1.3;
    }
    .toc-card-desc {
      font-size: 12.2px;
      color: var(--text-secondary);
      line-height: 1.42;
    }

    /* --- Slide 2: Live Demo Guide --- */
    .guide-shell {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 20px 24px;
      box-shadow: 0 2px 8px rgba(32, 33, 36, 0.05);
      display: flex;
      flex-direction: column;
      gap: 16px;
    }
    .guide-head {
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
      padding-bottom: 12px;
      border-bottom: 1px solid var(--border);
    }
    .guide-steps-grid {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 14px;
    }
    @media (max-width: 920px) {
      .guide-steps-grid { grid-template-columns: minmax(0, 1fr); }
    }
    .guide-step-card {
      background: #F8FAFD;
      border: 1px solid #D5E3F8;
      border-radius: 10px;
      padding: 14px 16px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .guide-step-num {
      display: inline-flex;
      align-items: center;
      width: fit-content;
      font-size: 11px;
      font-weight: 700;
      color: #FFFFFF;
      background: var(--blue);
      padding: 2px 8px;
      border-radius: 4px;
      letter-spacing: 0.04em;
    }
    .guide-step-title {
      font-size: 14.5px;
      font-weight: 700;
      color: var(--text);
    }
    .guide-step-desc {
      font-size: 12.6px;
      line-height: 1.48;
      color: var(--text-secondary);
    }
    .guide-step-desc strong { color: var(--text); }
    .guide-stages-grid {
      display: grid;
      grid-template-columns: repeat(5, minmax(0, 1fr));
      gap: 10px;
    }
    @media (max-width: 1060px) {
      .guide-stages-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    @media (max-width: 640px) {
      .guide-stages-grid { grid-template-columns: minmax(0, 1fr); }
    }
    .guide-stage-card {
      appearance: none;
      font-family: inherit;
      text-align: left;
      background: #FFFFFF;
      border: 1px solid var(--border);
      border-radius: 9px;
      padding: 12px 13px;
      cursor: pointer;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 8px;
      transition: border-color 0.15s, background 0.15s, box-shadow 0.15s;
      min-width: 0;
    }
    .guide-stage-card:hover {
      border-color: var(--blue);
      background: #F4F8FE;
      box-shadow: 0 2px 8px rgba(26, 115, 232, 0.10);
    }
    .guide-stage-cta {
      font-size: 11.8px;
      font-weight: 700;
      color: var(--blue);
    }

    /* --- Slide 3: Horizontal Stage Wizard Bar & Top-Placed Workbench --- */
    .stage-wizard-bar {
      background: var(--surface);
      border: 1px solid #C6D8F8;
      border-radius: 10px;
      padding: 10px 14px;
      margin-bottom: 12px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
      box-shadow: 0 1px 4px rgba(26, 115, 232, 0.08);
    }
    .stage-pill-row {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
      flex: 1 1 auto;
      justify-content: center;
    }
    .stage-wiz-pill {
      appearance: none;
      font-family: inherit;
      font-size: 11.8px;
      font-weight: 600;
      padding: 5px 9px;
      border-radius: 7px;
      border: 1px solid var(--border-strong);
      background: #FFFFFF;
      color: var(--text-secondary);
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      transition: all 0.15s;
      white-space: nowrap;
    }
    .stage-wiz-pill:hover {
      border-color: var(--blue);
      color: var(--blue);
      background: #F4F8FE;
    }
    .stage-wiz-pill.active {
      background: #174EA6;
      border-color: #174EA6;
      color: #FFFFFF;
      font-weight: 700;
    }
    .stage-wiz-pill .stage-done-dot {
      font-size: 10px;
      font-weight: 700;
      padding: 1px 5px;
      border-radius: 999px;
      background: var(--green-soft);
      color: var(--green);
    }
    .stage-wiz-pill.active .stage-done-dot {
      background: rgba(255, 255, 255, 0.24);
      color: #FFFFFF;
    }
    .stage-compact-banner {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
      padding: 10px 14px;
      background: #F8FAFD;
      border: 1px solid var(--border);
      border-radius: 8px;
      margin-bottom: 12px;
    }
    .stage-why-details {
      margin-bottom: 12px;
      border: 1px solid var(--border);
      border-radius: 8px;
      background: var(--surface);
      padding: 8px 14px;
      font-size: 13px;
    }
    .stage-why-details summary {
      cursor: pointer;
      font-weight: 700;
      color: var(--blue);
      font-size: 12.8px;
    }
    .stage-anim-next {
      animation: deckSlideFromRight 0.22s cubic-bezier(0.22, 1, 0.36, 1);
    }
    .stage-anim-prev {
      animation: deckSlideFromLeft 0.22s cubic-bezier(0.22, 1, 0.36, 1);
    }

    /* === v3 Web UI Design Pattern & Best Practice Polish === */

    /* 4. Global Tabular Numerals for zero jitter & aligned numeric columns */
    code, pre, .mono, .kpi-value, .op-kpi-pill .num, .metric-cell .m-v, .savings-big,
    .data-table td, .matrix-table td, #lbl-qpd, #tco-asis, #tco-tobe {
      font-variant-numeric: tabular-nums;
    }

    /* 5. WCAG 2.2 AA Skip Link & Keyboard Focus Ring */
    .skip-link {
      position: absolute;
      left: -9999px;
      top: 6px;
      z-index: 999;
      background: var(--blue);
      color: #FFFFFF;
      font-weight: 700;
      font-size: 13px;
      padding: 8px 14px;
      border-radius: 6px;
      text-decoration: none;
    }
    .skip-link:focus {
      left: 12px;
    }
    button:focus-visible,
    a:focus-visible,
    summary:focus-visible,
    input:focus-visible,
    select:focus-visible,
    textarea:focus-visible {
      outline: 2px solid var(--blue);
      outline-offset: 2px;
    }

    /* 3. Material 3 Clean Secondary Tab Styling + Single Primary CTA Discipline */
    .slide-tab-btn {
      border: 1px solid transparent;
      background: transparent;
      color: var(--text-secondary);
      border-radius: 6px 6px 0 0;
      padding: 6px 10px 7px;
      position: relative;
    }
    .slide-tab-btn:hover {
      background: #EDF3FE;
      color: #174EA6;
      border-color: transparent;
    }
    .slide-tab-btn.active {
      background: #FFFFFF;
      color: #174EA6;
      border-color: #D2E1F9 #D2E1F9 transparent #D2E1F9;
      box-shadow: inset 0 -3px 0 var(--blue);
      font-weight: 700;
    }
    .slide-tab-btn.active .slide-tab-badge {
      background: var(--blue-soft);
      color: #174EA6;
    }
    /* Secondary Prev/Next arrows stay outline so they don't compete with primary page CTAs */
    .topbar-slide-arrows .top-arrow-btn.primary,
    .stage-wizard-bar .top-arrow-btn.primary {
      background: #FFFFFF;
      border-color: #90B8F8;
      color: #174EA6;
    }
    .topbar-slide-arrows .top-arrow-btn.primary:hover:not(:disabled),
    .stage-wizard-bar .top-arrow-btn.primary:hover:not(:disabled) {
      background: var(--blue-soft);
      border-color: var(--blue);
      color: #174EA6;
    }
    /* Stage tabs inside Slide 3: crisp segmented underline tabs */
    .stage-wizard-bar {
      background: #FFFFFF;
      border: 1px solid var(--border);
      padding: 8px 14px;
      box-shadow: var(--shadow-sm);
    }
    .stage-wiz-pill {
      border: 1px solid transparent;
      background: #F8F9FA;
      color: var(--text-secondary);
      border-radius: 6px;
    }
    .stage-wiz-pill:hover {
      background: #EDF3FE;
      color: #174EA6;
      border-color: transparent;
    }
    .stage-wiz-pill.active {
      background: var(--blue-soft);
      border-color: #90B8F8;
      color: #174EA6;
      box-shadow: inset 0 -2.5px 0 var(--blue);
    }
    .stage-wiz-pill.active .stage-done-dot {
      background: #CEEAD6;
      color: #0D652D;
    }

    /* 1. Anti-Card-Soup: Remove outer .scenario-shell wrapper border/padding on Slide 3 */
    #scenarios .scenario-shell {
      background: transparent;
      border: none;
      padding: 0;
      box-shadow: none;
    }
    .stage-compact-banner {
      background: #FFFFFF;
      border: 1px solid var(--border);
      border-left: 4px solid var(--blue);
      border-radius: 10px;
      padding: 12px 18px;
      margin-bottom: 14px;
      box-shadow: var(--shadow-sm);
    }

    /* High-Visibility Module 1: Prompt Evaluator Workbench */
    .workbench-box {
      background: #FFFFFF;
      border: 1px solid #90B8F8;
      border-radius: 12px;
      padding: 0;
      margin-bottom: 18px;
      overflow: hidden;
      box-shadow: 0 2px 10px rgba(26, 115, 232, 0.08);
    }
    .module-banner {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
      padding: 13px 20px;
    }
    .module-banner.wb-banner {
      background: linear-gradient(90deg, #174EA6 0%, #1A73E8 100%);
      color: #FFFFFF;
    }
    .module-banner-title {
      font-size: 18px;
      font-weight: 700;
      letter-spacing: -0.01em;
      line-height: 1.3;
      margin: 0;
      color: inherit;
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }
    .module-banner-badge {
      font-size: 11.5px;
      font-weight: 700;
      padding: 3px 9px;
      border-radius: 999px;
      letter-spacing: 0.03em;
      text-transform: uppercase;
      white-space: nowrap;
    }
    .wb-banner .module-banner-badge {
      background: rgba(255, 255, 255, 0.20);
      color: #FFFFFF;
      border: 1px solid rgba(255, 255, 255, 0.32);
    }
    .wb-body-inner {
      padding: 16px 20px 18px;
    }
    .wb-subbar {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 12px;
      padding-bottom: 10px;
      border-bottom: 1px solid #EEF0F4;
    }

    /* High-Visibility Sub-Module: Live Execution Flow */
    .flow-box {
      margin: 16px 0 0;
      background: #FAFBFE;
      border: 1px solid #D5E3F8;
      border-radius: 10px;
      padding: 0;
      overflow: hidden;
    }
    .flow-head {
      background: #EEF4FF;
      border-bottom: 1px solid #D5E3F8;
      border-left: 5px solid var(--blue);
      padding: 10px 16px;
      margin-bottom: 0;
      align-items: center;
    }
    .flow-title {
      font-size: 16px;
      font-weight: 700;
      color: #174EA6;
    }
    .flow-body-inner {
      padding: 12px 16px;
    }

    /* High-Visibility Module 2 (Live Result) vs Module 3 (Pre-Run Baseline) */
    .live-dual-card {
      margin-top: 0;
      margin-bottom: 20px;
      background: #FFFFFF;
      border-radius: 12px;
      padding: 0;
      overflow: hidden;
      width: 100%;
      min-width: 0;
    }
    .live-dual-card.is-live-result {
      border: 2px solid #137333;
      box-shadow: 0 6px 20px rgba(19, 115, 51, 0.13);
    }
    .live-dual-card.is-baseline-result {
      border: 1px solid #BDC1C6;
      box-shadow: var(--shadow-sm);
    }
    @keyframes liveResultPulse {
      0%   { box-shadow: 0 0 0 0 rgba(19, 115, 51, 0.42); }
      70%  { box-shadow: 0 0 0 10px rgba(19, 115, 51, 0); }
      100% { box-shadow: 0 6px 20px rgba(19, 115, 51, 0.13); }
    }
    .live-dual-card.live-result-flash {
      animation: liveResultPulse 0.85s ease-out;
    }
    .module-banner.live-banner {
      background: linear-gradient(90deg, #0D652D 0%, #137333 100%);
      color: #FFFFFF;
    }
    .module-banner.live-banner .module-banner-title {
      font-size: 19px;
    }
    .live-status-pill {
      font-size: 11.8px;
      font-weight: 700;
      padding: 3px 10px;
      border-radius: 999px;
      background: #FFFFFF;
      color: #0D652D;
      letter-spacing: 0.03em;
    }
    .live-status-pill.err {
      color: #B31412;
      background: #FCE8E6;
    }
    .module-banner.baseline-banner {
      background: #ECEFF4;
      border-bottom: 1px solid #DADCE0;
      border-left: 5px solid #5F6368;
      color: #202124;
    }
    .module-banner.baseline-banner .module-banner-title {
      font-size: 17.5px;
      color: #202124;
    }
    .baseline-status-pill {
      font-size: 11.5px;
      font-weight: 700;
      padding: 2px 9px;
      border-radius: 999px;
      background: #FFFFFF;
      border: 1px solid #BDC1C6;
      color: #3C4043;
    }
    .dual-card-prompt-strip {
      padding: 10px 20px;
      background: #F8FAFD;
      border-bottom: 1px solid #E8EAED;
      font-size: 13.5px;
      color: var(--text);
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
    }
    .dual-card-body {
      padding: 18px 20px 20px;
    }

    /* Unified Single-Surface Metric Ribbon with Hairline Dividers (No Card Soup) */
    .live-dual-card .metric-ribbon {
      gap: 0;
      border: 1px solid var(--border);
      border-radius: 9px;
      background: #FFFFFF;
      overflow: hidden;
      margin-bottom: 16px;
    }
    .live-dual-card .metric-cell {
      background: transparent;
      border-radius: 0;
      padding: 12px 15px;
      border-right: 1px solid #E8EAED;
    }
    .live-dual-card .metric-cell:last-child {
      border-right: none;
    }
    @media (max-width: 900px) {
      .live-dual-card .metric-cell { border-bottom: 1px solid #E8EAED; }
    }

    /* Clean Left-Accent Section Titles inside Comparison Card */
    .card-section-block {
      padding: 14px 0;
      border-top: 1px solid #ECEFF1;
    }
    .card-section-heading {
      font-size: 15px;
      font-weight: 700;
      color: #174EA6;
      padding-left: 10px;
      border-left: 4px solid var(--blue);
      margin-bottom: 8px;
      line-height: 1.35;
    }
    .card-section-heading.green {
      color: #0D652D;
      border-left-color: #137333;
    }

    /* 2. Desktop 50/50 Side-by-Side Comparison Grid for As-Is vs To-Be */
    .ab-split-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 16px;
      align-items: stretch;
      margin-top: 12px;
    }
    @media (max-width: 1024px) {
      .ab-split-grid { grid-template-columns: minmax(0, 1fr); }
    }
    .ab-col-card {
      border-radius: 10px;
      border: 1px solid var(--border);
      background: #FFFFFF;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      min-width: 0;
    }
    .ab-col-card.asis { border-color: #F1B6B3; }
    .ab-col-card.tobe { border-color: #A8DAB5; }
    .ab-col-head {
      padding: 11px 16px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    .ab-col-card.asis .ab-col-head {
      background: #FCE8E6;
      border-bottom: 1px solid #F1B6B3;
      color: #B31412;
    }
    .ab-col-card.tobe .ab-col-head {
      background: #E6F4EA;
      border-bottom: 1px solid #A8DAB5;
      color: #0D652D;
    }
    .ab-col-title {
      font-size: 15.5px;
      font-weight: 700;
      color: inherit;
    }
    .ab-col-body {
      padding: 14px 16px 16px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      flex: 1 1 auto;
      min-width: 0;
    }
    .ab-col-body .answer-box {
      border: none;
      border-left: 3px solid var(--green);
      background: #F8FAFC;
      padding: 12px 14px;
      border-radius: 6px;
    }
    .ab-col-card.asis .ab-col-body .answer-box {
      border-left-color: var(--red);
      background: #FFFDFD;
    }
    .ab-sql-details {
      margin-top: auto;
      border-top: 1px solid #ECEFF1;
      padding-top: 10px;
      font-size: 12.5px;
    }
    .ab-sql-details summary {
      cursor: pointer;
      font-weight: 700;
      color: #174EA6;
      user-select: none;
    }

    /* Prominent Baseline Section Divider */
    .ref-divider {
      background: #F1F3F4;
      border: 1px solid #DADCE0;
      border-left: 5px solid #5F6368;
      border-radius: 8px;
      padding: 10px 16px;
      margin: 24px 0 12px;
      font-size: 15.5px;
      font-weight: 700;
      text-transform: none;
      letter-spacing: -0.01em;
      color: #202124;
    }
    .ref-divider::after {
      display: none;
    }

    /* 4. Compact Collapsible Methodology Disclosure (65-82ch readable measure) */
    .methodology-disclosure {
      background: #F8FAFD;
      border: 1px solid #D5E3F8;
      border-radius: 8px;
      padding: 9px 14px;
      margin: 12px 0 16px;
      font-size: 13px;
    }
    .methodology-disclosure summary {
      cursor: pointer;
      font-weight: 600;
      color: var(--text);
      line-height: 1.45;
    }
    .methodology-disclosure .meth-body {
      margin-top: 8px;
      padding-top: 8px;
      border-top: 1px solid #E2ECFA;
      max-width: 84ch;
      line-height: 1.62;
      color: var(--text-secondary);
      font-size: 12.8px;
    }

    /* 5. Live Execution Pending Skeleton Card */
    @keyframes skelShimmer {
      0%   { background-position: 200% 0; }
      100% { background-position: -200% 0; }
    }
    .live-skeleton-card {
      border: 2px dashed #1A73E8;
      border-radius: 12px;
      background: #FFFFFF;
      overflow: hidden;
      margin-bottom: 20px;
      box-shadow: 0 4px 14px rgba(26, 115, 232, 0.10);
    }
    .skel-bar {
      height: 14px;
      border-radius: 6px;
      background: linear-gradient(90deg, #EEF2F7 25%, #DCE6F7 50%, #EEF2F7 75%);
      background-size: 200% 100%;
      animation: skelShimmer 1.4s infinite linear;
    }

    /* Unified 18px Accent Headings on Slide 4 & Slide 6 Major Cards */
    #progressive-tracker h3,
    #benchmarks .info-card h3 {
      font-size: 18px;
      font-weight: 700;
      color: #174EA6;
    }
"""


HTML_EN = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>PoC Architecture &amp; 2-Tier Token Optimization Blueprint — Google ADK + BigQuery CAA</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+KR:wght@400;500;700&family=Roboto+Mono:wght@400;500;600&display=swap" rel="stylesheet" />
  <style>__SHARED_CSS__</style>
</head>
<body class="deck-mode">
  <a href="#main-content" class="skip-link">Skip to main content</a>

  <header class="topbar">
    <div class="topbar-row-util">
      <a href="#one-pager" class="brand" data-goto-slide="0">
        <span class="brand-mark"></span>
        <span>Google ADK + BigQuery CAA · Enterprise BI Blueprint</span>
      </a>
      <div class="topbar-right">
        <button type="button" class="view-toggle-btn" id="view-mode-toggle" title="Switch between slide deck mode and full single-page scroll">Full Page View</button>
        <a href="https://github.com/rhkim77/agentic_bi_showcase" target="_blank" rel="noopener" class="gh-link">GitHub Repo</a>
        <div class="lang-switch" aria-label="Language Switcher">
          <a href="./index.html" class="active">EN</a>
          <a href="./index_ko.html">한국어</a>
        </div>
        <span class="env-pill" id="live-status-pill">
          <span class="status-dot"></span>
          <span class="mono" id="live-status-text">Empirical GCP Telemetry Loaded</span>
        </span>
      </div>
    </div>
    <div class="topbar-row-slides">
      <div class="topbar-row-slides-inner">
        <nav class="slide-tab-strip" id="deck-stepper" role="tablist" aria-label="Slide navigation">
          <button type="button" class="slide-tab-btn active" data-goto-slide="0"><span class="slide-tab-badge">Slide 1</span><span>Overview &amp; Agenda</span></button>
          <button type="button" class="slide-tab-btn" data-goto-slide="1"><span class="slide-tab-badge">Slide 2</span><span>Demo Guide</span></button>
          <button type="button" class="slide-tab-btn" data-goto-slide="2"><span class="slide-tab-badge">Slide 3</span><span>Live Demo</span></button>
          <button type="button" class="slide-tab-btn" data-goto-slide="3"><span class="slide-tab-badge">Slide 4</span><span>Step Tokens &amp; Scorecard</span></button>
          <button type="button" class="slide-tab-btn" data-goto-slide="4"><span class="slide-tab-badge">Slide 5</span><span>Architecture</span></button>
          <button type="button" class="slide-tab-btn" data-goto-slide="5"><span class="slide-tab-badge">Slide 6</span><span>8-Turn &amp; Cost</span></button>
          <button type="button" class="slide-tab-btn" data-goto-slide="6"><span class="slide-tab-badge">Slide 7</span><span>Code &amp; Setup</span></button>
        </nav>
        <div class="topbar-slide-arrows">
          <button type="button" class="top-arrow-btn" id="deck-prev-btn">← Prev</button>
          <button type="button" class="top-arrow-btn primary" id="deck-next-btn">Next →</button>
        </div>
      </div>
    </div>
  </header>

  <main class="container" id="main-content">

    <section id="one-pager" class="portal-slide active-slide" data-slide-index="0">
      __ONEPAGER_HTML__
    </section>

    <section id="demo-guide" class="portal-slide" data-slide-index="1">
      __DEMO_GUIDE_HTML__
    </section>

    <section id="scenarios" class="portal-slide" data-slide-index="2">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:8px;">
        <h2 style="margin-bottom:0;">3. Interactive Dual A/B Live Demo — Stage-by-Stage Evaluator (S1 – S5)</h2>
        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
          <button type="button" class="btn-outline" data-goto-slide="1" style="font-size:12px;padding:5px 10px;">How to Use Guide (Slide 2)</button>
          <button type="button" class="btn-outline" data-goto-slide="3" style="font-size:12px;padding:5px 10px;">View Step Token Bars (Slide 4) →</button>
        </div>
      </div>
      <div id="stage-wizard-bar" class="stage-wizard-bar"></div>
      <div class="tab-bar" id="scenario-tabs" style="display:none;"></div>
      <div class="scenario-shell" id="scenario-detail"></div>
    </section>

    <section id="overview" class="portal-slide" data-slide-index="3">
      <h2>4. Step-by-Step Input Token Comparison &amp; Full Measured Scorecard</h2>
      <p class="section-desc">Cumulative input token comparison across all five stages (live runs automatically update the bars below), followed by full measured Cloud Trace and Vertex AI scorecard metrics.</p>
      <div class="prog-tracker-card" id="progressive-tracker"></div>
      <div class="hero-card">
        <span class="eyebrow">Enterprise NL2SQL Reference Blueprint · Google ADK + BigQuery CAA</span>
        <h3 style="font-size:21px;margin-bottom:10px;">Detailed Problem Context, Architecture Mechanism &amp; Measured KPIs</h3>
        <p class="lead">
          Teams adopt single-table Text-to-SQL PoCs quickly, then stall when they connect a production warehouse with dozens of documented tables and department glossaries. One monolithic BigQuery Conversational Analytics (BQCA) data agent re-reads the entire warehouse schema on every internal LLM call. At the same time, default Google ADK tools send only one stateless message per turn and lose context across sessions. This portal reproduces that enterprise bottleneck on a 32-table documented BigQuery warehouse and compares the default single-agent setup (<strong>As-Is</strong>) against a domain-scoped ADK + BQCA multi-agent architecture (<strong>To-Be</strong>) on live Google Cloud runs, measuring ADK tokens from <span class="mono">Vertex AI usage_metadata</span> and BQCA tokens from Cloud Trace.
        </p>

        <div class="meta-strip" style="align-items:center;">
          <span class="meta-chip"><strong>Warehouse:</strong> 32 tables (<span class="mono">cymbal_enterprise_dw</span>)</span>
          <span class="meta-chip"><strong>Setup:</strong> 1 data agent vs. Root + 6 domain Sub-Agents + fallback</span>
          <span class="meta-chip"><strong>Measured (UTC):</strong> <span class="mono" id="bench-ts"></span></span>
          <button type="button" class="btn-jump-wb" data-goto-slide="2" style="cursor:pointer;font-family:inherit;">Open Live Demo (Slide 3)</button>
        </div>

        <div class="kpi-grid" id="hero-kpi-grid"></div>
      </div>

      __OVERVIEW_CARDS__
    </section>

    <section id="architecture" class="portal-slide" data-slide-index="4">
      <h2>5. Multi-Agent System Architecture &amp; Trade-Off Matrix</h2>
      <p class="section-desc">
        Four architecture diagrams drawn for this repository, and a trade-off comparison of one-shot stateless calls, the server-managed stateful conversation and the ADK-managed design measured here.
      </p>

      <div class="tab-bar" id="diagram-tabs" role="tablist">
        <button class="tab-btn active" data-fig="fig1">Fig 1. 3-Tier System Architecture</button>
        <button class="tab-btn" data-fig="fig2">Fig 2. Stateless vs Stateful vs Hybrid State</button>
        <button class="tab-btn" data-fig="fig3">Fig 3. Hybrid Routing (Paths A / B / C)</button>
        <button class="tab-btn" data-fig="fig4">Fig 4. 4-Scope State &amp; 2-Tier Token Diet</button>
      </div>

      <div class="diagram-frame" style="margin-bottom: 24px;">
        <div class="diagram-header">
          <div>
            <h3 id="fig-title" style="margin-bottom:4px;">Fig 1. End-to-End 3-Tier Enterprise System Architecture</h3>
            <p id="fig-caption" style="font-size:13.5px;color:var(--text-secondary);">
              Tier 1 (ADK Root Orchestrator &amp; 4-Scope State/Memory) → Tier 2 (6 Domain-Scoped Data Agents + Warehouse-wide Fallback) → Tier 3 (32-Table BigQuery Warehouse &amp; Scoped Glossary).
            </p>
          </div>
          <button class="btn-outline" id="zoom-fig-btn">Expand Full Resolution</button>
        </div>
        <div class="diagram-canvas">
          <img id="fig-img" src="./diagrams/fig1_3tier_system_architecture.svg" alt="System Architecture Diagram" />
        </div>
      </div>

      <div class="table-wrap">
        <table class="matrix-table">
          <thead>
            <tr><th>Dimension</th><th>As-Is: built-in ADK data agent tools</th><th>BQCA managed conversation (stateful)</th><th>To-Be: this repository</th></tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>Routing</strong></td>
              <td>One data agent answers every question</td>
              <td>One data agent per conversation, fixed at creation</td>
              <td><strong>Root Router hands over to one of six domain Sub-Agents; Sub-Agents hand over to each other; separate questions on several domains fan out in parallel; one result that needs several domains goes to the warehouse-wide fallback</strong></td>
            </tr>
            <tr class="highlight-row">
              <td><strong>Multi-turn context</strong></td>
              <td><span class="mono">ask_data_agent</span> sends only the current question; the root LLM has to restate earlier context</td>
              <td>History is kept on the server for that conversation</td>
              <td><strong>The last 3 turns of the domain are sent with each stateless call</strong></td>
            </tr>
            <tr>
              <td><strong>ADK prompt</strong></td>
              <td>The full session is replayed on every LLM call, including raw tool responses</td>
              <td>Depends on the agent that wraps it</td>
              <td><strong>Last 3 user turns; tool results reduced to the answer and a capped table</strong></td>
            </tr>
            <tr class="highlight-row">
              <td><strong>BQCA context per call</strong></td>
              <td>The whole warehouse schema and every glossary</td>
              <td>Same as the bound data agent</td>
              <td><strong>3 to 13 tables and one domain glossary per data agent; the fallback reads the whole warehouse (measured in Slides 3, 4 and 6)</strong></td>
            </tr>
            <tr>
              <td><strong>Cross-session memory</strong></td>
              <td>None</td>
              <td>Within one conversation only</td>
              <td><strong>User-scoped state and a memory service; recall without a BQCA call</strong></td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section id="benchmarks" class="portal-slide" data-slide-index="5">
      <h2>6. Token Development over an 8-Turn Session &amp; Annualized Cost</h2>
      <p class="section-desc">Measured in the S4 baseline run. Left: total input tokens per turn, that is ADK prompt tokens from <span class="mono">Vertex AI usage_metadata</span> plus BQCA input tokens from Cloud Trace. Right: ADK prompt tokens per turn. Below: yearly cost at list prices, scaled from the measured average cost per turn.</p>

      <div class="two-col" style="margin-bottom: 24px;">
        <div class="info-card">
          <h3>Total Input Tokens per Turn (ADK + BQCA)</h3>
          <div id="svg-turn-chart"></div>
        </div>
        <div class="info-card">
          <h3>ADK Prompt Tokens per Turn</h3>
          <div id="svg-adk-measured-chart"></div>
        </div>
      </div>

      <div class="info-card">
        <div style="margin-bottom:16px;">
          <span class="tag tag-green">Cost at published rates</span>
          <h3>Yearly Cost Scaled from the Measured Average Turn</h3>
        </div>
        <div class="calc-grid">
          <div>
            <div class="slider-group">
              <div class="slider-head">
                <span>Questions per day</span>
                <span class="mono" id="lbl-qpd"></span>
              </div>
              <input type="range" id="rng-qpd" min="1000" max="50000" step="1000" value="10000" />
            </div>
            <p style="font-size:12px;color:var(--text-secondary);margin-top:6px;">Cost per turn = measured ADK tokens and measured BQCA tokens of the S4 session: BQCA published rates (<span class="mono">$3.00/1M</span> input, <span class="mono">$20.00/1M</span> output) with the standard 90% context-cache discount (<span class="mono">$0.30/1M</span>) applied to <span class="mono">cache_read</span> spans; <span class="mono">gemini-3.8-flash</span> introductory rates (<span class="mono">$0.75/1M</span> input, <span class="mono">$0.075/1M</span> cached input, <span class="mono">$3.75/1M</span> output through 2026-12-31). BigQuery query cost is not included. The yearly figure is a linear scaling of that average, not a forecast.</p>
          </div>

          <div class="tco-result-box">
            <div>
              <div style="font-size:12px;font-weight:700;text-transform:uppercase;color:var(--text-secondary);margin-bottom:4px;">Yearly difference (As-Is minus To-Be)</div>
              <div class="savings-big" id="tco-annual-savings">n/a</div>
              <div style="font-size:13px;color:var(--text-secondary);margin-bottom:14px;" id="tco-pct-note"></div>
            </div>
            <div class="tco-tier-strip">
              <div>
                <div style="color:var(--text-secondary);">As-Is per year</div>
                <div class="mono" style="font-weight:700;font-size:15px;color:var(--red);" id="tco-asis"></div>
                <div class="mono" style="font-size:11px;color:var(--text-secondary);" id="tco-asis-turn"></div>
              </div>
              <div>
                <div style="color:var(--text-secondary);">To-Be per year</div>
                <div class="mono" style="font-weight:700;font-size:15px;color:var(--green);" id="tco-tobe"></div>
                <div class="mono" style="font-size:11px;color:var(--text-secondary);" id="tco-tobe-turn"></div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section id="repository" class="portal-slide" data-slide-index="6">
      <h2>7. Git Repository Implementation Map &amp; PoC Reproduction</h2>
      <div class="stack-list">
        <div class="info-card">
          <h3>Key Implementation Files</h3>
          <pre class="sql-block" style="max-height:none;font-size:12px;">agentic_bi_showcase/  (https://github.com/rhkim77/agentic_bi_showcase)
├── agents/
│   ├── bq_caa_3domain_multi_agent/agent.py      # Root + 6 domain Sub-Agents + fallback + 4-Scope State + MemoryService
│   │                                            # + before_model_callback (3-turn cap) + after_model_callback
│   ├── bq_caa_streaming_agent/agent.py          # SequentialAgent + BaseAgent :chat SSE Streamer
│   └── bq_caa_toolset_agent/agent.py            # Built-in DataAgentToolset baseline comparison
├── backend/
│   ├── main.py                                  # FastAPI portal + SSE Workbench endpoints
│   ├── workbench_engine.py                      # Dual A/B live runner + ADK step stream
│   └── reference_answers.py                     # Hand-written reference SQL for preset questions
├── scripts/
│   ├── provision_enterprise_warehouse.py        # 32-table documented warehouse + monolithic As-Is agent
│   ├── provision_cymbal_caa_agents.py           # 6 domain-scoped BigQuery CAA data agents
│   ├── 04_run_scenario_benchmarks.py            # Live S1-S5 Dual A/B + Cloud Trace span matching
│   ├── 05_measure_bqca_tokens_from_trace.py     # Cloud Trace medians per Data Agent
│   ├── 06_build_reference_answers.py            # Reference SQL snapshot for baseline cards
│   ├── 07_answer_check.py                       # N runs per preset question vs the reference rows
│   ├── grant_runtime_access.py                  # Per data agent and per dataset access for the service account
│   └── build_outcome_portal.py                  # Compiles EN (index.html) &amp; KO (index_ko.html) portals
├── click-to-deploy/                             # Terraform IaC for Cloud Run, dataset &amp; least-privilege IAM
├── benchmarks/scenario_benchmark_results.json   # Measured S1-S5 SQL, answers &amp; 2-tier token telemetry
└── docs/
    ├── ARCHITECTURE_AND_CONFIGURATION_GUIDE.md
    └── SCENARIO_WALKTHROUGH_AND_BENCHMARKS.md</pre>
        </div>

        <div class="info-card">
          <h3>Reproduce All 5 A/B Scenarios on GCP</h3>
          <pre class="sql-block" style="max-height:none;font-size:12px;margin-bottom:12px;">gcloud auth application-default login \
  --scopes="https://www.googleapis.com/auth/cloud-platform"
export GOOGLE_GENAI_USE_VERTEXAI=TRUE
export GOOGLE_CLOUD_PROJECT="your-gcp-project-id"

git clone https://github.com/rhkim77/agentic_bi_showcase.git
cd agentic_bi_showcase
uv sync
uv run python scripts/provision_enterprise_warehouse.py
uv run python scripts/refresh_demo_seed.py
uv run python scripts/provision_cymbal_caa_agents.py
uv run python scripts/04_run_scenario_benchmarks.py
uv run python scripts/05_measure_bqca_tokens_from_trace.py
uv run python scripts/06_build_reference_answers.py
uv run python scripts/build_outcome_portal.py
uv run adk web agents --port 8000</pre>
          <p style="font-size:12.8px;color:var(--text-secondary);">
            References: <a href="https://cloud.google.com/gemini/docs/conversational-analytics-api/integration-patterns" target="_blank" style="color:var(--blue);">CAA Integration Patterns</a> ·
            <a href="https://cloud.google.com/gemini/docs/conversational-analytics-api/state-management" target="_blank" style="color:var(--blue);">CAA State Management</a> ·
            <a href="https://cloud.google.com/products/data-agents/pricing" target="_blank" style="color:var(--blue);">Data Cloud Agents Pricing</a> ·
            <a href="https://google.github.io/adk-docs/sessions/" target="_blank" style="color:var(--blue);">ADK Sessions &amp; Memory</a>
          </p>
        </div>
      </div>
    </section>

    <footer class="footer">
      <div>Google Cloud Customer Engineering · ADK + BigQuery CAA State, Routing &amp; 2-Tier Token Optimization Blueprint</div>
      <div>Empirical Telemetry: <span class="mono">Vertex AI usage_metadata</span> + <span class="mono">geminidataanalytics.googleapis.com/v1</span></div>
    </footer>
  </main>

  <div class="modal-backdrop" id="fig-modal">
    <div class="modal-box">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
        <strong id="modal-title">Architecture Diagram</strong>
        <button class="btn-outline" id="close-modal-btn">Close (Esc)</button>
      </div>
      <img id="modal-img" src="" alt="Full Resolution Diagram" />
    </div>
  </div>

  <script>
    const BENCHMARK_DATA = __BENCHMARK_JSON_PAYLOAD__;
    const UI_STRINGS = __UI_STRINGS_PAYLOAD__;
    const FLOW_MAP = __FLOW_MAP_PAYLOAD__;
    const REFERENCE_SNAPSHOT = __REFERENCE_PAYLOAD__;
    const FLOW_SVG = __FLOW_SVG_PAYLOAD__;
    __PORTAL_JS__
  </script>
</body>
</html>
"""


HTML_KO = r"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>PoC 기술 검증 Portal — ADK + BigQuery CAA State·Routing 및 2-Tier Token 최적화 (한국어)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+KR:wght@400;500;700&family=Roboto+Mono:wght@400;500;600&display=swap" rel="stylesheet" />
  <style>__SHARED_CSS__</style>
</head>
<body class="deck-mode">
  <a href="#main-content" class="skip-link">Skip to main content</a>

  <header class="topbar">
    <div class="topbar-row-util">
      <a href="#one-pager" class="brand" data-goto-slide="0">
        <span class="brand-mark"></span>
        <span>Google ADK + BigQuery CAA · Enterprise BI Blueprint</span>
      </a>
      <div class="topbar-right">
        <button type="button" class="view-toggle-btn" id="view-mode-toggle" title="Slide 보기와 한 화면 전체 펼쳐보기를 전환합니다">전체 펼쳐보기</button>
        <a href="https://github.com/rhkim77/agentic_bi_showcase" target="_blank" rel="noopener" class="gh-link">GitHub Repo</a>
        <div class="lang-switch" aria-label="Language Switcher">
          <a href="./index.html">EN</a>
          <a href="./index_ko.html" class="active">한국어</a>
        </div>
        <span class="env-pill" id="live-status-pill">
          <span class="status-dot"></span>
          <span class="mono" id="live-status-text">실측 GCP Telemetry 로드됨</span>
        </span>
      </div>
    </div>
    <div class="topbar-row-slides">
      <div class="topbar-row-slides-inner">
        <nav class="slide-tab-strip" id="deck-stepper" role="tablist" aria-label="Slide 선택">
          <button type="button" class="slide-tab-btn active" data-goto-slide="0"><span class="slide-tab-badge">Slide 1</span><span>시작·목차</span></button>
          <button type="button" class="slide-tab-btn" data-goto-slide="1"><span class="slide-tab-badge">Slide 2</span><span>Demo Guide</span></button>
          <button type="button" class="slide-tab-btn" data-goto-slide="2"><span class="slide-tab-badge">Slide 3</span><span>실시간 Demo</span></button>
          <button type="button" class="slide-tab-btn" data-goto-slide="3"><span class="slide-tab-badge">Slide 4</span><span>단계별 Token·실측</span></button>
          <button type="button" class="slide-tab-btn" data-goto-slide="4"><span class="slide-tab-badge">Slide 5</span><span>Architecture</span></button>
          <button type="button" class="slide-tab-btn" data-goto-slide="5"><span class="slide-tab-badge">Slide 6</span><span>8-Turn·비용</span></button>
          <button type="button" class="slide-tab-btn" data-goto-slide="6"><span class="slide-tab-badge">Slide 7</span><span>Git·재현</span></button>
        </nav>
        <div class="topbar-slide-arrows">
          <button type="button" class="top-arrow-btn" id="deck-prev-btn">← 이전</button>
          <button type="button" class="top-arrow-btn primary" id="deck-next-btn">다음 →</button>
        </div>
      </div>
    </div>
  </header>

  <main class="container" id="main-content">

    <section id="one-pager" class="portal-slide active-slide" data-slide-index="0">
      __ONEPAGER_HTML__
    </section>

    <section id="demo-guide" class="portal-slide" data-slide-index="1">
      __DEMO_GUIDE_HTML__
    </section>

    <section id="scenarios" class="portal-slide" data-slide-index="2">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:8px;">
        <h2 style="margin-bottom:0;">3. 실시간 Dual A/B 비교 Demo — Stage별 실행 검증 (S1 – S5)</h2>
        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
          <button type="button" class="btn-outline" data-goto-slide="1" style="font-size:12px;padding:5px 10px;">Demo 이용 방법 (Slide 2)</button>
          <button type="button" class="btn-outline" data-goto-slide="3" style="font-size:12px;padding:5px 10px;">단계별 누적 Token 비교 (Slide 4) →</button>
        </div>
      </div>
      <div id="stage-wizard-bar" class="stage-wizard-bar"></div>
      <div class="tab-bar" id="scenario-tabs" style="display:none;"></div>
      <div class="scenario-shell" id="scenario-detail"></div>
    </section>

    <section id="overview" class="portal-slide" data-slide-index="3">
      <h2>4. 단계별 누적 Input Token 비교 및 상세 실측 Scorecard</h2>
      <p class="section-desc">Slide 3에서 실시간으로 실행한 결과는 아래 단계별 비교 막대에 즉시 반영되며, 하단에서 전 구간(S1–S5) Cloud Trace·Vertex AI 실측 상세 지표와 한계 조건을 함께 확인하실 수 있습니다.</p>
      <div class="prog-tracker-card" id="progressive-tracker"></div>
      <div class="hero-card">
        <span class="eyebrow">엔터프라이즈 NL2SQL 검증 Blueprint · Google ADK + BigQuery CAA</span>
        <h3 style="font-size:21px;margin-bottom:10px;">상세 배경 맥락, 기술적 해결 구조 및 핵심 KPI 요약</h3>
        <p class="lead">
          소규모 Table 몇 개로 시작하는 Text-to-SQL PoC는 빠르게 동작하지만 설명이 붙은 수십 개 Table과 부서별 Glossary가 모인 운영 Data Warehouse로 넓히는 단계에서 자주 막힙니다. 통합 BigQuery Conversational Analytics(BQCA) Data Agent 하나에 전체 Schema를 연결하면 내부 LLM 호출마다 모든 Table 정의를 다시 읽습니다. 상위 Google ADK 기본 Tool 역시 Stateless Chat API에 현재 질문 하나만 보내 후속 문맥을 놓치고 새 Session을 열면 앞선 분석 결과도 남지 않습니다. 이 Portal은 32개 Table 규모의 BigQuery 환경에서 기본 단일 Data Agent 구성(<strong>As-Is</strong>)과 Domain 분리형 ADK + BQCA Multi-Agent 구조(<strong>To-Be</strong>)를 같은 질문으로 실행해 <span class="mono">Vertex AI usage_metadata</span>와 Cloud Trace 실측치를 비교합니다.
        </p>

        <div class="meta-strip" style="align-items:center;">
          <span class="meta-chip"><strong>Warehouse:</strong> 설명 포함 32개 Table (<span class="mono">cymbal_enterprise_dw</span>)</span>
          <span class="meta-chip"><strong>비교:</strong> Data Agent 1개 vs. Root + Domain Sub-Agent 6개 + Fallback</span>
          <span class="meta-chip"><strong>측정 (UTC):</strong> <span class="mono" id="bench-ts"></span></span>
          <button type="button" class="btn-jump-wb" data-goto-slide="2" style="cursor:pointer;font-family:inherit;">실시간 Demo 열기 (Slide 3)</button>
        </div>

        <div class="kpi-grid" id="hero-kpi-grid"></div>
      </div>

      __OVERVIEW_CARDS__
    </section>

    <section id="architecture" class="portal-slide" data-slide-index="4">
      <h2>5. Best Practice Architecture 및 다각도 Trade-off 비교</h2>
      <p class="section-desc">
        이 Repository용으로 그린 Architecture Diagram 4종과, One-Shot Stateless 호출·Server 관리형 Stateful 대화·여기서 측정한 ADK 관리형 구성의 Trade-off 비교입니다.
      </p>

      <div class="tab-bar" id="diagram-tabs" role="tablist">
        <button class="tab-btn active" data-fig="fig1">Fig 1. 3-Tier 전체 System Architecture</button>
        <button class="tab-btn" data-fig="fig2">Fig 2. Stateless vs Stateful vs 제안 Hybrid</button>
        <button class="tab-btn" data-fig="fig3">Fig 3. 3-Way Hybrid Routing (Path A / B / C)</button>
        <button class="tab-btn" data-fig="fig4">Fig 4. 4-Scope State 및 2-Tier Token Diet</button>
      </div>

      <div class="diagram-frame" style="margin-bottom: 24px;">
        <div class="diagram-header">
          <div>
            <h3 id="fig-title" style="margin-bottom:4px;">Fig 1. End-to-End 3-Tier Enterprise System Architecture</h3>
            <p id="fig-caption" style="font-size:13.5px;color:var(--text-secondary);">
              Tier 1 (ADK Root Orchestrator 및 4-Scope State/Memory) → Tier 2 (Domain별 Data Agent 6개 + Warehouse 전체 Fallback) → Tier 3 (32-Table BigQuery Warehouse 및 Domain 용어집).
            </p>
          </div>
          <button class="btn-outline" id="zoom-fig-btn">원본 해상도로 확대 보기</button>
        </div>
        <div class="diagram-canvas">
          <img id="fig-img" src="./diagrams/fig1_3tier_system_architecture.svg" alt="System Architecture Diagram" />
        </div>
      </div>

      <div class="table-wrap">
        <table class="matrix-table">
          <thead>
            <tr><th>비교 항목</th><th>As-Is: ADK 내장 data agent Tool</th><th>BQCA 관리형 대화 (Stateful)</th><th>To-Be: 이 Repository</th></tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>Routing</strong></td>
              <td>Data Agent 하나가 모든 질문에 답함</td>
              <td>대화 생성 시 정한 Data Agent 하나에 고정</td>
              <td><strong>Root Router가 Domain Sub-Agent 6개 중 하나로 넘기고 Sub-Agent끼리 직접 전환. 여러 Domain의 별개 질문은 병렬 호출, 한 결과에 여러 Domain이 필요하면 Warehouse 전체 Fallback으로 전달</strong></td>
            </tr>
            <tr class="highlight-row">
              <td><strong>Multi-Turn 문맥</strong></td>
              <td><span class="mono">ask_data_agent</span>는 현재 질문만 전송하므로 Root LLM이 이전 문맥을 다시 써 줘야 함</td>
              <td>해당 대화의 이력을 Server가 보관</td>
              <td><strong>Stateless 호출마다 해당 Domain의 최근 3 Turn을 함께 전송</strong></td>
            </tr>
            <tr>
              <td><strong>ADK Prompt</strong></td>
              <td>LLM 호출마다 Tool 원본 응답을 포함한 Session 전체를 재전송</td>
              <td>감싸는 Agent 구성에 따름</td>
              <td><strong>최근 3개 User Turn만 유지하고 Tool 결과는 답변과 행 수를 제한한 Table로 축약</strong></td>
            </tr>
            <tr class="highlight-row">
              <td><strong>호출당 BQCA Context</strong></td>
              <td>Warehouse 전체 Schema와 모든 용어집</td>
              <td>연결된 Data Agent와 동일</td>
              <td><strong>Data Agent당 Table 3~13개와 Domain 용어집 하나. Fallback은 Warehouse 전체를 읽음 (Slide 3, 4, 6에서 측정)</strong></td>
            </tr>
            <tr>
              <td><strong>Session 간 Memory</strong></td>
              <td>없음</td>
              <td>한 대화 안에서만 유지</td>
              <td><strong>User Scope State와 Memory Service로 BQCA 호출 없이 복원</strong></td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section id="benchmarks" class="portal-slide" data-slide-index="5">
      <h2>6. 8-Turn Session의 Token 추이와 연간 환산 비용</h2>
      <p class="section-desc">S4 기준 실행에서 측정한 값입니다. 왼쪽은 Turn별 Input Token 합계로, <span class="mono">Vertex AI usage_metadata</span>의 ADK Prompt Token과 Cloud Trace의 BQCA Input Token을 더한 것입니다. 오른쪽은 Turn별 ADK Prompt Token입니다. 아래는 측정한 Turn당 평균 비용을 연 단위로 단순 환산한 값입니다.</p>

      <div class="two-col" style="margin-bottom: 24px;">
        <div class="info-card">
          <h3>Turn별 Input Token 합계 (ADK + BQCA)</h3>
          <div id="svg-turn-chart"></div>
        </div>
        <div class="info-card">
          <h3>Turn별 ADK Prompt Token</h3>
          <div id="svg-adk-measured-chart"></div>
        </div>
      </div>

      <div class="info-card">
        <div style="margin-bottom:16px;">
          <span class="tag tag-green">공시 단가·Cache 할인 적용 비용</span>
          <h3>측정한 평균 Turn 비용의 연간 환산</h3>
        </div>
        <div class="calc-grid">
          <div>
            <div class="slider-group">
              <div class="slider-head">
                <span>하루 질문 수</span>
                <span class="mono" id="lbl-qpd"></span>
              </div>
              <input type="range" id="rng-qpd" min="1000" max="50000" step="1000" value="10000" />
            </div>
            <p style="font-size:12px;color:var(--text-secondary);margin-top:6px;">Turn당 비용은 S4 Session에서 측정한 ADK Token과 BQCA Token으로 산출했습니다. BQCA 공시 단가(Input <span class="mono">$3.00/1M</span>, Output <span class="mono">$20.00/1M</span>)를 기준으로 Cloud Trace의 <span class="mono">cache_read</span> 구간에는 표준 90% Context Cache 할인율(<span class="mono">$0.30/1M</span>)을 적용했고, <span class="mono">gemini-3.8-flash</span> 단가(Input <span class="mono">$0.75/1M</span>, Cached Input <span class="mono">$0.075/1M</span>, Output <span class="mono">$3.75/1M</span>, 2026-12-31까지 프로모션 기준)를 더했습니다. BigQuery Query 비용은 포함하지 않았습니다. 연간 값은 평균의 단순 환산이며 예측이 아닙니다.</p>
          </div>

          <div class="tco-result-box">
            <div>
              <div style="font-size:12px;font-weight:700;text-transform:uppercase;color:var(--text-secondary);margin-bottom:4px;">연간 차이 (As-Is - To-Be)</div>
              <div class="savings-big" id="tco-annual-savings">n/a</div>
              <div style="font-size:13px;color:var(--text-secondary);margin-bottom:14px;" id="tco-pct-note"></div>
            </div>
            <div class="tco-tier-strip">
              <div>
                <div style="color:var(--text-secondary);">As-Is 연간</div>
                <div class="mono" style="font-weight:700;font-size:15px;color:var(--red);" id="tco-asis"></div>
                <div class="mono" style="font-size:11px;color:var(--text-secondary);" id="tco-asis-turn"></div>
              </div>
              <div>
                <div style="color:var(--text-secondary);">To-Be 연간</div>
                <div class="mono" style="font-weight:700;font-size:15px;color:var(--green);" id="tco-tobe"></div>
                <div class="mono" style="font-size:11px;color:var(--text-secondary);" id="tco-tobe-turn"></div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section id="repository" class="portal-slide" data-slide-index="6">
      <h2>7. Git Repository 핵심 구현 위치 및 PoC 재현 절차</h2>
      <div class="stack-list">
        <div class="info-card">
          <h3>핵심 구현 File 매핑</h3>
          <pre class="sql-block" style="max-height:none;font-size:12px;">agentic_bi_showcase/  (https://github.com/rhkim77/agentic_bi_showcase)
├── agents/
│   ├── bq_caa_3domain_multi_agent/agent.py      # Root + 6 Domain Sub-Agent + Fallback + 4-Scope State + MemoryService
│   │                                            # + before_model_callback(3-Turn 압축) + after_model_callback(실측)
│   ├── bq_caa_streaming_agent/agent.py          # SequentialAgent + BaseAgent :chat SSE Streamer
│   └── bq_caa_toolset_agent/agent.py            # 내장 DataAgentToolset 대조군
├── backend/
│   ├── main.py                                  # FastAPI Portal + SSE Workbench Endpoint
│   ├── workbench_engine.py                      # Dual A/B 실시간 실행기 + ADK Step Stream
│   └── reference_answers.py                     # Preset 질문용 기준 SQL 정의
├── scripts/
│   ├── provision_enterprise_warehouse.py        # 32-Table Warehouse + 통합 As-Is Data Agent 생성
│   ├── provision_cymbal_caa_agents.py           # Domain별 BigQuery CAA Data Agent 6개 생성
│   ├── 04_run_scenario_benchmarks.py            # S1-S5 Dual A/B 실행 + Cloud Trace Span 매칭
│   ├── 05_measure_bqca_tokens_from_trace.py     # Data Agent별 Cloud Trace 중앙값 집계
│   ├── 06_build_reference_answers.py            # 기준치 카드용 기준 SQL Snapshot 생성
│   ├── 07_answer_check.py                       # Preset 질문을 N회 실행해 기준 행과 대조
│   ├── grant_runtime_access.py                  # Service Account에 Data Agent·Dataset 단위 권한 부여
│   └── build_outcome_portal.py                  # 영문(index.html) 및 한국어(index_ko.html) Portal 생성
├── click-to-deploy/                             # Cloud Run·Dataset·최소 권한 IAM용 Terraform IaC
├── benchmarks/scenario_benchmark_results.json   # S1-S5 실측 SQL, 답변 및 2-Tier Token Telemetry 원본
└── docs/
    ├── ARCHITECTURE_AND_CONFIGURATION_GUIDE.md
    └── SCENARIO_WALKTHROUGH_AND_BENCHMARKS.md</pre>
        </div>

        <div class="info-card">
          <h3>동일 A/B Benchmark 재현 절차</h3>
          <pre class="sql-block" style="max-height:none;font-size:12px;margin-bottom:12px;">gcloud auth application-default login \
  --scopes="https://www.googleapis.com/auth/cloud-platform"
export GOOGLE_GENAI_USE_VERTEXAI=TRUE
export GOOGLE_CLOUD_PROJECT="your-gcp-project-id"

git clone https://github.com/rhkim77/agentic_bi_showcase.git
cd agentic_bi_showcase
uv sync
uv run python scripts/provision_enterprise_warehouse.py
uv run python scripts/refresh_demo_seed.py
uv run python scripts/provision_cymbal_caa_agents.py
uv run python scripts/04_run_scenario_benchmarks.py
uv run python scripts/05_measure_bqca_tokens_from_trace.py
uv run python scripts/06_build_reference_answers.py
uv run python scripts/build_outcome_portal.py
uv run adk web agents --port 8000</pre>
          <p style="font-size:12.8px;color:var(--text-secondary);">
            공식 참조 문서: <a href="https://cloud.google.com/gemini/docs/conversational-analytics-api/integration-patterns" target="_blank" style="color:var(--blue);">CAA Integration Patterns</a> ·
            <a href="https://cloud.google.com/gemini/docs/conversational-analytics-api/state-management" target="_blank" style="color:var(--blue);">CAA State Management</a> ·
            <a href="https://cloud.google.com/products/data-agents/pricing" target="_blank" style="color:var(--blue);">Data Cloud Agents Pricing</a> ·
            <a href="https://google.github.io/adk-docs/sessions/" target="_blank" style="color:var(--blue);">ADK Session &amp; Memory</a>
          </p>
        </div>
      </div>
    </section>

    <footer class="footer">
      <div>Google Cloud Customer Engineering · ADK + BigQuery CAA State·Routing 및 2-Tier Token 최적화 검증 Blueprint</div>
      <div>실측 Telemetry: <span class="mono">Vertex AI usage_metadata</span> + <span class="mono">geminidataanalytics.googleapis.com/v1</span></div>
    </footer>
  </main>

  <div class="modal-backdrop" id="fig-modal">
    <div class="modal-box">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
        <strong id="modal-title">Architecture Diagram</strong>
        <button class="btn-outline" id="close-modal-btn">닫기 (Esc)</button>
      </div>
      <img id="modal-img" src="" alt="Full Resolution Diagram" />
    </div>
  </div>

  <script>
    const BENCHMARK_DATA = __BENCHMARK_JSON_PAYLOAD__;
    const UI_STRINGS = __UI_STRINGS_PAYLOAD__;
    const FLOW_MAP = __FLOW_MAP_PAYLOAD__;
    const REFERENCE_SNAPSHOT = __REFERENCE_PAYLOAD__;
    const FLOW_SVG = __FLOW_SVG_PAYLOAD__;
    __PORTAL_JS__
  </script>
</body>
</html>
"""



# Ties ADK agent and tool names (as they appear in run events) to element ids of
# docs/diagrams/fig5_live_execution_flow.svg. build_page() checks every id against the SVG.
FLOW_SVG_PATH = REPO_ROOT / "docs" / "diagrams" / "fig5_live_execution_flow.svg"
# (diagram node, ADK agent name, data tool, data agent node) for every To-Be sub-agent, in diagram order.
_TOBE_SUBS = [
    ("sub-customer", "customer_marketing_subagent", "ask_customer_marketing_caa", "ca-customer"),
    ("sub-product", "product_profitability_subagent", "ask_product_profitability_caa", "ca-product"),
    ("sub-supply", "supply_chain_logistics_subagent", "ask_supply_chain_logistics_caa", "ca-supply"),
    ("sub-store", "store_channel_subagent", "ask_store_channel_caa", "ca-store"),
    ("sub-catalog", "catalog_channel_subagent", "ask_catalog_channel_caa", "ca-catalog"),
    ("sub-web", "web_channel_subagent", "ask_web_channel_caa", "ca-web"),
    ("sub-fallback", "enterprise_warehouse_subagent", "ask_enterprise_warehouse_caa", "ca-mono"),
]

FLOW_MAP = {
    "tobe": {
        "user": "user",
        "entry": "root",
        "entryEdge": "user--root",
        "agents": {"cymbal_enterprise_root_router": "root", **{agent: node for node, agent, _, _ in _TOBE_SUBS}},
        "transfers": {
            **{f"root|{node}": [f"root--{node}"] for node, _, _, _ in _TOBE_SUBS},
            # A hand-over between two sub-agents lights the peer bus segments between their rows.
            **{
                f"{_TOBE_SUBS[i][0]}|{_TOBE_SUBS[j][0]}": [f"peer-{k}" for k in range(i, j)]
                for i in range(len(_TOBE_SUBS)) for j in range(i + 1, len(_TOBE_SUBS))
            },
        },
        "tools": {
            **{tool: {"nodes": [ca, "bq"], "edges": [f"{node}--{ca}", f"{ca}--bq"]} for node, _, tool, ca in _TOBE_SUBS},
            "load_memory": {"nodes": ["mem"], "edges": ["root--mem"]},
            "save_user_preference_and_memory": {"nodes": ["mem"], "edges": ["root--mem"]},
            "inspect_session_and_memory_status": {"nodes": ["mem"], "edges": ["root--mem"]},
        },
        "fanout": {
            "tool": "run_cross_domain_caa_analysis",
            "node": "fan",
            "edge": "root--fan",
            "domains": {
                "customer_marketing": {"nodes": ["ca-customer", "bq"], "edges": ["fan--ca-customer", "ca-customer--bq"]},
                "product_profitability": {"nodes": ["ca-product", "bq"], "edges": ["fan--ca-product", "ca-product--bq"]},
                "supply_chain": {"nodes": ["ca-supply", "bq"], "edges": ["fan--ca-supply", "ca-supply--bq"]},
            },
        },
    },
    "asis": {
        "user": "user",
        "entry": "agent",
        "entryEdge": "user--agent",
        "agents": {"asis_default_data_agent_tools": "agent"},
        "transfers": {},
        "tools": {
            "list_accessible_data_agents": {"nodes": ["tool-list"], "edges": ["agent--tool-list"]},
            "get_data_agent_info": {"nodes": ["tool-info", "ca"], "edges": ["agent--tool-info", "tool-info--ca"]},
            "ask_data_agent": {"nodes": ["tool-ask", "ca", "bq"], "edges": ["agent--tool-ask", "tool-ask--ca", "ca--bq"]},
        },
    },
}


REFERENCE_JSON = REPO_ROOT / "benchmarks" / "reference_answers.json"


def load_reference_snapshot() -> dict:
    """Snapshot written by scripts/06_build_reference_answers.py; empty if it has not been run."""
    if REFERENCE_JSON.is_file():
        return json.loads(REFERENCE_JSON.read_text(encoding="utf-8"))
    return {"references": []}


def load_flow_svg() -> str:
    """Returns fig5 as inline SVG markup and checks that every id in FLOW_MAP exists in it."""
    svg = FLOW_SVG_PATH.read_text(encoding="utf-8")
    svg = svg[svg.index("<svg"):]
    head_end = svg.index(">")
    head = re.sub(r'\s(width|height)="[^"]*"', "", svg[:head_end])
    svg = head + ' role="img" aria-label="Live execution flow"' + svg[head_end:]

    def check(side: str, kind: str, ident: str) -> None:
        if f'id="lf-{side}-{kind}-{ident}"' not in svg:
            raise RuntimeError(f"FLOW_MAP refers to missing diagram element lf-{side}-{kind}-{ident}")

    for side, m in FLOW_MAP.items():
        check(side, "n", m["user"])
        check(side, "n", m["entry"])
        check(side, "e", m["entryEdge"])
        for n in m["agents"].values():
            check(side, "n", n)
        groups = list(m["tools"].values()) + list(m.get("fanout", {}).get("domains", {}).values())
        for g in groups:
            for n in g["nodes"]:
                check(side, "n", n)
            for e in g["edges"]:
                check(side, "e", e)
        for es in m["transfers"].values():
            for e in es:
                check(side, "e", e)
        if "fanout" in m:
            check(side, "n", m["fanout"]["node"])
            check(side, "e", m["fanout"]["edge"])
    return svg


PORTAL_JS = r"""
    let liveApiAvailable = false;
    let activeScenarioIdx = 0;
    let workbenchRunning = false;
    const customPromptDrafts = {};
    const liveRunResults = {};

    function getVisitorId() {
      try {
        let vid = sessionStorage.getItem("cymbal_eval_visitor_id");
        if (!vid) {
          vid = "v_" + Math.random().toString(36).slice(2, 10) + "_" + Date.now().toString(36);
          sessionStorage.setItem("cymbal_eval_visitor_id", vid);
        }
        return vid;
      } catch (_) {
        return "v_session_default";
      }
    }

    function escapeHtml(str) {
      return String(str || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");
    }

    function formatInlineText(str) {
      return escapeHtml(str)
        .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
        .replace(/`([^`]+)`/g, "<strong>$1</strong>")
        .replace(/&lt;-&gt;/g, "↔")
        .replace(/-&gt;/g, "→");
    }

    function parseMarkdownTableToHtml(md) {
      if (!md || !md.trim()) return "";
      const lines = md.trim().split("\n").filter(l => l.trim().startsWith("|"));
      if (lines.length < 2) return `<pre class="sql-block">${escapeHtml(md)}</pre>`;
      const headers = lines[0].split("|").slice(1, -1).map(c => c.trim());
      const rows = lines.slice(2).map(line => line.split("|").slice(1, -1).map(c => c.trim()));
      let html = `<div class="table-wrap"><table class="data-table"><thead><tr>`;
      headers.forEach(h => { html += `<th class="mono">${escapeHtml(h)}</th>`; });
      html += `</tr></thead><tbody>`;
      rows.forEach(r => {
        html += `<tr>`;
        r.forEach(c => { html += `<td class="mono">${escapeHtml(c)}</td>`; });
        html += `</tr>`;
      });
      html += `</tbody></table></div>`;
      return html;
    }

    function formatAgentAnswer(raw) {
      if (!raw) return "";
      const cleaned = raw.split(/\nAnalyze |\nForecast |\nShow |\nIdentify |\nCompare |\nDetect |\nBreak down /)[0].trim();
      const lines = cleaned.split("\n");
      let out = "";
      let inList = false;
      for (const line of lines) {
        const t = line.trim();
        if (!t) {
          if (inList) { out += "</ul>"; inList = false; }
          continue;
        }
        const bolded = escapeHtml(t).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>").replace(/`([^`]+)`/g, "<strong>$1</strong>").replace(/&lt;-&gt;/g, "↔").replace(/-&gt;/g, "→");
        if (t.startsWith("### ")) {
          if (inList) { out += "</ul>"; inList = false; }
          out += `<div style="font-weight:700;margin:8px 0 4px;color:var(--text);">${bolded.replace(/^###\s+/, "")}</div>`;
        } else if (t.startsWith("- ") || t.startsWith("* ") || /^\d+\.\s/.test(t)) {
          if (!inList) { out += "<ul>"; inList = true; }
          out += `<li style="margin-bottom:4px;">${bolded.replace(/^([-*]|\d+\.)\s+/, "")}</li>`;
        } else {
          if (inList) { out += "</ul>"; inList = false; }
          out += `<p>${bolded}</p>`;
        }
      }
      if (inList) out += "</ul>";
      return out;
    }

    function baselineOf(code) {
      const sc = (BENCHMARK_DATA.scenarios || []).find(x => x.code === code);
      return sc ? sc.result : null;
    }

    function pctDelta(asis, tobe) {
      return (asis && tobe !== null && tobe !== undefined) ? ((tobe - asis) / asis) * 100 : null;
    }

    function renderHeroKpis() {
      const S = UI_STRINGS.heroKpis;
      const s1 = baselineOf("S1") || {};
      const s5 = baselineOf("S5") || {};
      const t1 = (s1.comparison_summary || {}).trace_estimate || {};
      const m5 = (s5.comparison_summary || {}).measured || {};
      const avg = BENCHMARK_DATA.s4_average_per_turn || {};
      const bqDelta = pctDelta(t1.asis_bqca_input_tokens, t1.tobe_bqca_input_tokens);
      const avgDelta = pctDelta(avg.asis_total_input_tokens, avg.tobe_total_input_tokens);
      const card = (label, value, color, sub) => `
        <div class="kpi-card">
          <div class="kpi-label">${label}</div>
          <div class="kpi-value" style="color:${color};">${value}</div>
          <div class="kpi-sub">${sub}</div>
        </div>`;
      document.getElementById("hero-kpi-grid").innerHTML =
        card(S.k1Label, fmtDelta(bqDelta), deltaColor(bqDelta),
          `<strong>${fmtTok(t1.tobe_bqca_input_tokens)}</strong> vs ${fmtTok(t1.asis_bqca_input_tokens)} tok. ${S.k1Sub}`) +
        card(S.k2Label, fmtDelta(t1.total_input_delta_pct), deltaColor(t1.total_input_delta_pct),
          `<strong>${fmtTok(t1.tobe_total_input_tokens)}</strong> vs ${fmtTok(t1.asis_total_input_tokens)} tok. ${S.k2Sub}`) +
        card(S.k3Label, fmtDelta(avgDelta), deltaColor(avgDelta),
          `<strong>${fmtTok(avg.tobe_total_input_tokens)}</strong> vs ${fmtTok(avg.asis_total_input_tokens)} tok, ${fmtTok(avg.turns_measured)} turns. ${S.k3Sub} $${Number(avg.tobe_cost_usd || 0).toFixed(4)} vs $${Number(avg.asis_cost_usd || 0).toFixed(4)}`) +
        card(S.k4Label, `${fmtTok(m5.tobe_bqca_calls)} ${S.k4Unit}`, "var(--blue)",
          `${S.k4Sub} <strong>${(Number(m5.tobe_latency_ms || 0) / 1000).toFixed(1)} s</strong>.`);
    }

    function renderStageWizardBar() {
      const bar = document.getElementById("stage-wizard-bar");
      if (!bar) return;
      const S = UI_STRINGS;
      const D = S.deck || {};
      const scenarios = BENCHMARK_DATA.scenarios || [];
      const tot = scenarios.length;
      const pills = scenarios.map((sc, i) => {
        const isAct = i === activeScenarioIdx;
        const isDone = !!liveRunResults[sc.code];
        const shortLbl = (S.layerShort && S.layerShort[sc.code]) ? S.layerShort[sc.code] : sc.code;
        return `<button type="button" role="tab" aria-selected="${isAct ? "true" : "false"}" class="stage-wiz-pill${isAct ? " active" : ""}" data-stage-idx="${i}">
          <span><strong>${escapeHtml(sc.code)}</strong> · ${escapeHtml(shortLbl)}</span>
          ${isDone ? `<span class="stage-done-dot">✓ Live</span>` : ""}
        </button>`;
      }).join("");

      bar.innerHTML = `
        <button type="button" class="top-arrow-btn" id="stage-prev-btn" ${activeScenarioIdx <= 0 ? "disabled" : ""}>${D.prevStageBtn || "← Prev Stage"}</button>
        <div class="stage-pill-row" role="tablist">${pills}</div>
        <div style="display:inline-flex;align-items:center;gap:6px;">
          <button type="button" class="top-arrow-btn primary" id="stage-next-btn" ${activeScenarioIdx >= tot - 1 ? "disabled" : ""}>${D.nextStageBtn || "Next Stage →"}</button>
          <button type="button" class="btn-outline" id="stage-reset-btn" style="font-size:11.8px;padding:5px 10px;" ${(!liveApiAvailable || workbenchRunning) ? "disabled" : ""}>${D.resetStageBtn || "Reset Session"}</button>
        </div>
      `;

      bar.querySelectorAll("[data-stage-idx]").forEach(btn => {
        btn.addEventListener("click", () => renderScenario(Number(btn.dataset.stageIdx), { animateStage: true }));
      });
      const pBtn = document.getElementById("stage-prev-btn");
      const nBtn = document.getElementById("stage-next-btn");
      const rBtn = document.getElementById("stage-reset-btn");
      if (pBtn) pBtn.addEventListener("click", () => { if (activeScenarioIdx > 0) renderScenario(activeScenarioIdx - 1, { animateStage: true }); });
      if (nBtn) nBtn.addEventListener("click", () => { if (activeScenarioIdx < tot - 1) renderScenario(activeScenarioIdx + 1, { animateStage: true }); });
      if (rBtn && liveApiAvailable) rBtn.addEventListener("click", resetWorkbenchSession);
    }

    function renderScenario(idx, opts) {
      const options = opts || {};
      const prevIdx = activeScenarioIdx;
      activeScenarioIdx = idx;
      const sc = BENCHMARK_DATA.scenarios[idx];
      const S = UI_STRINGS;
      const D = S.deck || {};

      document.querySelectorAll("#scenario-tabs .tab-btn").forEach((b, i) => {
        b.classList.toggle("active", i === idx);
      });

      const presets = (S.wbPresets && S.wbPresets[sc.code]) ? S.wbPresets[sc.code] : [];
      const currentDraft = customPromptDrafts[sc.code] !== undefined ? customPromptDrafts[sc.code] : sc.prompt;
      const nextSc = BENCHMARK_DATA.scenarios[idx + 1];
      const savedLive = liveRunResults[sc.code];
      const presetButtonsHtml = presets.map((p, pIdx) => `
        <button type="button" class="preset-chip" data-preset-idx="${pIdx}">${escapeHtml(p.label)}</button>
      `).join("");

      const detailEl = document.getElementById("scenario-detail");
      detailEl.classList.remove("stage-anim-next", "stage-anim-prev");
      if (options.animateStage && idx !== prevIdx) {
        void detailEl.offsetWidth;
        detailEl.classList.add(idx > prevIdx ? "stage-anim-next" : "stage-anim-prev");
      }

      detailEl.innerHTML = `
        <div class="stage-compact-banner">
          <div>
            <span class="tag tag-blue" style="margin-right:6px;margin-bottom:0;">Stage ${idx + 1} of ${BENCHMARK_DATA.scenarios.length} · ${escapeHtml(sc.code)}</span>
            <strong style="font-size:15.5px;color:var(--text);">${formatInlineText(sc.title)}</strong>
          </div>
          <div class="route-trace mono" style="margin:0;font-size:12px;">Route: ${formatInlineText(sc.routing_path)}</div>
        </div>

        <div class="workbench-box" id="wb-console-anchor" style="margin-top:0;">
          <div class="module-banner wb-banner">
            <h3 class="module-banner-title">${S.wbTitle} (${escapeHtml(S.layerLabels[sc.code] || sc.code)})</h3>
            <span class="module-banner-badge">${S.wbBadge} · ${escapeHtml(sc.code)}</span>
          </div>
          <div class="wb-body-inner">
            <div class="wb-subbar">
              <div style="font-size:13px;color:var(--text-secondary);max-width:78ch;">${S.wbSubtitle}</div>
              <details style="font-size:12.3px;color:var(--text-secondary);flex-shrink:0;">
                <summary style="cursor:pointer;font-weight:700;color:var(--blue);">${S.wbSchemaSummary}</summary>
                <div style="margin-top:6px;background:#F8FAFD;border:1px solid var(--border);border-radius:6px;padding:9px 12px;max-width:540px;line-height:1.5;">
                  ${S.wbSchemaBodyHtml}
                </div>
              </details>
            </div>

            <div style="font-size:12px;font-weight:700;color:var(--text);margin-bottom:6px;">${S.wbPresetLabel}</div>
            <div class="preset-row" id="wb-preset-row">${presetButtonsHtml}</div>

            <textarea class="wb-textarea" id="wb-prompt-input" aria-label="${escapeHtml(S.wbTitle)}" maxlength="600" placeholder="${escapeHtml(S.wbPlaceholder)}">${escapeHtml(currentDraft)}</textarea>
            ${sc.code === "S4" ? `<div style="font-size:12.3px;color:var(--text-secondary);margin-bottom:10px;">${S.wbS4Hint}</div>` : ""}

            <div class="wb-actions">
              <div class="wb-btn-group">
                <button type="button" class="btn-live" id="wb-run-dual-btn" ${(liveApiAvailable && !workbenchRunning) ? "" : "disabled"}>
                  ${liveApiAvailable ? S.wbBtnRunDual.replace("{CODE}", sc.code) : S.btnRunDisabled}
                </button>
                ${(sc.code === "S4" && savedLive) ? `<button type="button" class="btn-outline" id="wb-append-turn-btn" ${workbenchRunning ? "disabled" : ""}>${S.wbBtnAppendTurn}</button>` : ""}
              </div>
              <div class="wb-btn-group">
                ${nextSc ? `<button type="button" class="btn-next-step" id="wb-next-step-btn">${S.wbBtnNextStep.replace("{NEXT}", nextSc.code)}</button>` : ""}
              </div>
            </div>

            ${flowBoxHtml(sc.code)}
            <div id="wb-sse-stream-container"></div>
          </div>
        </div>

        <div id="wb-live-dual-card-container">${savedLive ? buildDualComparisonCardHtml(savedLive) : ""}</div>

        <details class="stage-why-details">
          <summary>${(UI_STRINGS.deck && UI_STRINGS.deck.whyStageSummary) || "View Stage Context: As-Is Problem vs. To-Be Architectural Mechanism"} (${escapeHtml(sc.code)})</summary>
          <div class="ab-split-grid" style="margin-top:10px;">
            <div class="sub-box asis-border">
              <div class="sub-box-title" style="color:#B31412;">${S.challengeLabel}</div>
              <div style="font-size:13.5px;">${formatInlineText(sc.challenge)}</div>
            </div>
            <div class="sub-box tobe-border">
              <div class="sub-box-title" style="color:#0D652D;">${S.mechanismLabel}</div>
              <div style="font-size:13.5px;">${formatInlineText(sc.architecture_mechanism)}</div>
            </div>
          </div>
        </details>

        <div class="ref-divider">${S.refBaselineHeading} (${escapeHtml(sc.code)})</div>
        ${S.baselineDisclosureHtml}
        ${sc.result ? buildDualComparisonCardHtml(sc.result, true) : ""}
        ${sc.store_channel ? `<div class="ref-divider">${S.storeHeading}</div>${buildDualComparisonCardHtml(sc.store_channel, true)}` : ""}
        ${sc.fanout ? `<div class="ref-divider">${S.fanoutHeading}</div>${buildDualComparisonCardHtml(sc.fanout, true)}` : ""}
        ${sc.cross_channel ? `<div class="ref-divider">${S.crossHeading}</div>${buildDualComparisonCardHtml(sc.cross_channel, true)}` : ""}
      `;

      renderProgressiveTracker();
      flowBind(sc.code);

      const ta = document.getElementById("wb-prompt-input");
      if (ta) {
        ta.addEventListener("input", () => {
          customPromptDrafts[sc.code] = ta.value;
        });
      }

      document.querySelectorAll("#wb-preset-row .preset-chip").forEach(chip => {
        chip.addEventListener("click", () => {
          const pIdx = Number(chip.dataset.presetIdx);
          if (presets[pIdx] && ta) {
            ta.value = presets[pIdx].prompt;
            customPromptDrafts[sc.code] = presets[pIdx].prompt;
          }
        });
      });

      const dualBtn = document.getElementById("wb-run-dual-btn");
      if (dualBtn && liveApiAvailable) {
        dualBtn.addEventListener("click", () => triggerWorkbenchDualStream(sc.code, "burst"));
      }

      const appendBtn = document.getElementById("wb-append-turn-btn");
      if (appendBtn && liveApiAvailable) {
        appendBtn.addEventListener("click", () => triggerWorkbenchDualStream("S4", "append"));
      }

      const nextBtn = document.getElementById("wb-next-step-btn");
      if (nextBtn && nextSc) {
        nextBtn.addEventListener("click", () => {
          renderScenario(idx + 1, { animateStage: true });
          window.scrollTo({ top: 0, behavior: "smooth" });
        });
      }
    }

    function fmtTok(v) {
      return (v === null || v === undefined) ? "n/a" : Number(v).toLocaleString();
    }

    function fmtDelta(pct) {
      if (pct === null || pct === undefined || isNaN(Number(pct))) return "n/a";
      const v = Number(pct);
      return (v > 0 ? "+" : "") + v.toFixed(1) + "%";
    }

    function deltaColor(pct) {
      if (pct === null || pct === undefined || isNaN(Number(pct))) return "var(--text-secondary)";
      return Number(pct) <= 0 ? "var(--green)" : "var(--red)";
    }

    // Input tokens for one step: the evaluator's live run if present, else the measured pre-run baseline.
    function getStepBaselineOrLiveSummary(sc) {
      const live = liveRunResults[sc.code];
      const res = live || sc.result || {};
      const cs = res.comparison_summary || {};
      const m = cs.measured || {};
      const tr = cs.trace_estimate;
      let asis = tr ? tr.asis_total_input_tokens : m.asis_adk_prompt_tokens;
      let tobe = tr ? tr.tobe_total_input_tokens : m.tobe_adk_prompt_tokens;
      // S4 is about the whole session, so its baseline row shows the average over all measured turns.
      const avg = BENCHMARK_DATA.s4_average_per_turn;
      const isAverage = !live && sc.code === "S4" && !!(avg && avg.asis_total_input_tokens);
      if (isAverage) {
        asis = avg.asis_total_input_tokens;
        tobe = avg.tobe_total_input_tokens;
      }
      return {
        isLive: !!live,
        isAverage: isAverage,
        hasTotal: !!tr,
        asis: asis,
        tobe: tobe,
        deltaPct: pctDelta(asis, tobe),
        adkAsis: m.asis_adk_prompt_tokens,
        adkTobe: m.tobe_adk_prompt_tokens,
        callsAsis: m.asis_bqca_calls,
        callsTobe: m.tobe_bqca_calls,
      };
    }

    function renderProgressiveTracker() {
      const el = document.getElementById("progressive-tracker");
      if (!el) return;
      const S = UI_STRINGS;
      const scenarios = BENCHMARK_DATA.scenarios || [];
      const summaries = scenarios.map(sc => ({ sc, sum: getStepBaselineOrLiveSummary(sc) }));
      const maxTok = Math.max(1, ...summaries.map(x => Math.max(x.sum.asis || 0, x.sum.tobe || 0)));
      const liveCount = summaries.filter(x => x.sum.isLive).length;
      const barWidth = v => (v === null || v === undefined) ? "0" : Math.max(2, Math.min(100, (v / maxTok) * 100)).toFixed(1);

      const pillsHtml = summaries.map(({ sc, sum }, idx) => {
        const cls = [
          "prog-step-pill",
          idx === activeScenarioIdx ? "active-step" : "",
          sum.isLive ? "live-done" : "",
        ].filter(Boolean).join(" ");
        const statusBadge = sum.isLive
          ? `<span class="mono" style="font-size:10.5px;font-weight:700;color:var(--green);background:var(--green-soft);padding:1px 6px;border-radius:4px;">${S.trackerLiveTag}</span>`
          : `<span class="mono" style="font-size:10.5px;color:var(--text-secondary);">${S.trackerBaseTag}</span>`;
        return `
          <div class="${cls}" data-step-idx="${idx}">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:4px;margin-bottom:4px;">
              <strong class="mono" style="font-size:12.5px;color:var(--blue);">${escapeHtml(sc.code)}</strong>
              ${statusBadge}
            </div>
            <div style="font-size:12px;font-weight:600;line-height:1.35;color:var(--text);margin-bottom:4px;">${escapeHtml(S.layerLabels[sc.code] || sc.code)}</div>
            <div class="mono" style="font-size:11.5px;font-weight:700;color:${deltaColor(sum.deltaPct)};">${fmtDelta(sum.deltaPct)}</div>
          </div>
        `;
      }).join("");

      const barsHtml = summaries.map(({ sc, sum }) => `
          <div class="prog-bar-row">
            <div>
              <strong class="mono" style="color:var(--text);">${escapeHtml(sc.code)}</strong>
              <span style="color:var(--text-secondary);font-size:11.8px;"> · ${escapeHtml(S.layerShort[sc.code] || "")}</span>
              <span class="mono" style="display:inline-block;margin-left:4px;font-size:10px;font-weight:700;color:${sum.isLive ? "var(--green)" : "var(--text-secondary)"};">[${sum.isLive ? S.trackerLiveTag : S.trackerBaseTag}${sum.hasTotal ? "" : " · " + S.trackerAdkOnly}${sum.isAverage ? " · " + S.trackerAvgTag : ""}]</span>
            </div>
            <div class="dual-bar-track">
              <div class="bar-line">
                <span class="mono" style="font-size:10.5px;width:42px;color:var(--red);flex-shrink:0;">As-Is</span>
                <div style="flex:1;background:#F1F3F4;border-radius:4px;overflow:hidden;">
                  <div class="bar-fill-asis" style="width:${barWidth(sum.asis)}%;${sum.asis ? "" : "min-width:0;"}"></div>
                </div>
                <span class="mono" style="font-size:11px;width:82px;text-align:right;color:var(--text-secondary);flex-shrink:0;">${fmtTok(sum.asis)}</span>
              </div>
              <div class="bar-line">
                <span class="mono" style="font-size:10.5px;width:42px;color:var(--green);font-weight:700;flex-shrink:0;">To-Be</span>
                <div style="flex:1;background:#F1F3F4;border-radius:4px;overflow:hidden;">
                  <div class="bar-fill-tobe" style="width:${barWidth(sum.tobe)}%;${sum.tobe ? "" : "min-width:0;"}"></div>
                </div>
                <span class="mono" style="font-size:11px;width:82px;text-align:right;color:var(--green);font-weight:700;flex-shrink:0;">${fmtTok(sum.tobe)}</span>
              </div>
            </div>
            <div class="mono" style="text-align:right;font-size:11.8px;">
              <strong style="color:${deltaColor(sum.deltaPct)};">${fmtDelta(sum.deltaPct)}</strong>
              ${sum.isAverage ? "" : `<span style="color:var(--text-secondary);"> · ADK ${fmtTok(sum.adkTobe)} vs ${fmtTok(sum.adkAsis)} · BQCA calls ${fmtTok(sum.callsTobe)} vs ${fmtTok(sum.callsAsis)}</span>`}
            </div>
          </div>
        `).join("");

      el.innerHTML = `
        <div class="prog-tracker-head">
          <div style="flex:1 1 520px;min-width:0;">
            <span class="tag tag-green" style="margin-bottom:4px;">${S.trackerEyebrow} (${liveCount}/5 ${S.trackerLiveCountLabel})</span>
            <h3 style="font-size:16.5px;margin-bottom:2px;">${S.trackerTitle}</h3>
            <p style="font-size:13px;color:var(--text-secondary);">${S.trackerDesc}</p>
          </div>
          <button type="button" class="btn-outline" id="wb-reset-session-btn" ${(!liveApiAvailable || workbenchRunning) ? "disabled" : ""}>${S.wbBtnReset}</button>
        </div>
        <div class="prog-step-strip">${pillsHtml}</div>
        <div class="prog-bar-rows">${barsHtml}</div>
      `;

      renderStageWizardBar();
      el.querySelectorAll(".prog-step-pill").forEach(pill => {
        pill.addEventListener("click", () => {
          renderScenario(Number(pill.dataset.stepIdx), { animateStage: true });
          if (typeof goToSlide === "function") goToSlide(2);
        });
      });

      const resetBtn = document.getElementById("wb-reset-session-btn");
      if (resetBtn && liveApiAvailable) {
        resetBtn.addEventListener("click", resetWorkbenchSession);
      }
    }


    // Reference values: rows of a hand-written query for a preset question. Shown for comparison; nothing is graded.
    function findReferenceSnapshot(prompt) {
      const key = String(prompt || "").replace(/\s+/g, " ").trim().toLowerCase();
      return (REFERENCE_SNAPSHOT.references || []).find(r => (r.questions || []).includes(key)) || null;
    }

    function referenceBoxHtml(ref, isSnapshot) {
      if (!ref) return "";
      const S = UI_STRINGS;
      const L = S.lang === "ko" ? "ko" : "en";
      const fmtCell = v => {
        if (v === null || v === undefined) return "–";
        const s = String(v);
        return /^-?\d+(\.\d+)?$/.test(s) ? Number(s).toLocaleString("en-US", { maximumFractionDigits: 2 }) : s;
      };
      const blocks = (ref.queries || []).map(q => {
        const label = (q.label && (q.label[L] || q.label.en)) || "";
        let body;
        if (q.error) {
          body = `<div style="color:var(--red);font-size:12.5px;">${S.refError}: ${escapeHtml(q.error)}</div>`;
        } else {
          const head = (q.columns || []).map(c => `<th class="mono">${escapeHtml(c)}</th>`).join("");
          const rows = (q.rows || []).map(r => `<tr>${r.map(c => `<td class="mono">${escapeHtml(fmtCell(c))}</td>`).join("")}</tr>`).join("");
          const capped = (q.total_rows || 0) > (q.rows || []).length ? `<div style="font-size:11.8px;color:var(--text-secondary);margin-top:3px;">${S.refRowsCapped.replace("{N}", (q.rows || []).length).replace("{T}", q.total_rows)}</div>` : "";
          body = `<div class="table-wrap"><table class="data-table"><thead><tr>${head}</tr></thead><tbody>${rows}</tbody></table></div>${capped}`;
        }
        return `
          <div style="margin-top:10px;">
            <div style="font-size:12.5px;font-weight:700;margin-bottom:4px;">${escapeHtml(label)}</div>
            ${body}
            <details style="margin-top:5px;font-size:12px;">
              <summary style="cursor:pointer;color:var(--blue);font-weight:600;">${S.refSqlSummary}</summary>
              <pre class="sql-block" style="margin-top:5px;">${escapeHtml(q.sql || "")}</pre>
            </details>
          </div>`;
      }).join("");
      const note = (ref.note && (ref.note[L] || ref.note.en)) || "";
      return `
        <div class="card-section-block">
          <div class="card-section-heading">${S.refTitle}</div>
          <div style="font-size:12.8px;color:var(--text-secondary);max-width:84ch;">${escapeHtml(note)}</div>
          ${ref.error ? `<div style="color:var(--red);font-size:12.5px;margin-top:6px;">${S.refError}: ${escapeHtml(ref.error)}</div>` : ""}
          ${blocks}
          <div style="font-size:12px;color:var(--text-secondary);margin-top:8px;max-width:86ch;">
            ${isSnapshot ? S.refSnapshotNote : S.refLiveNote} <span class="mono">${escapeHtml(ref.executed_at_utc || "")}</span>. ${S.refDisclaimer}
          </div>
        </div>`;
    }

    function buildDualComparisonCardHtml(res, isBaseline) {
      const S = UI_STRINGS;
      const cs = res.comparison_summary || {};
      const m = cs.measured || {};
      const tr = cs.trace_estimate;
      const asis = res.asis || {};
      const tobe = res.tobe || {};
      const asisAdk = asis.adk_usage || {};
      const tobeAdk = tobe.adk_usage || {};
      const cal = res.calibration || {};
      const measuredBqca = res.bqca_basis === "measured";
      const secs = ms => (Number(ms || 0) / 1000).toFixed(1) + "s";

      const sideErrors = side => (side.errors && side.errors.length)
        ? `<div style="font-size:12.8px;color:var(--red);font-weight:600;margin-bottom:8px;">${S.wbErrorLabel}: ${escapeHtml(side.errors.join(" | "))}</div>`
        : "";

      let prereqHtml = "";
      if (res.prerequisite) {
        const p = res.prerequisite;
        prereqHtml = `
          <div class="sub-box" style="margin-bottom:14px;font-size:12.8px;">
            ${S.wbPrereqNote} <span class="mono">"${escapeHtml(p.prompt)}"</span>
            <span class="mono">(ADK prompt tokens: To-Be ${fmtTok(p.tobe_adk_prompt_tokens)} / As-Is ${fmtTok(p.asis_adk_prompt_tokens)})</span>
          </div>
        `;
      }

      let turnCurveHtml = "";
      if (Array.isArray(res.turn_curve) && res.turn_curve.length > 0) {
        const rows = res.turn_curve.map(r => {
          const pct = r.asis_adk_prompt_tokens ? ((r.tobe_adk_prompt_tokens - r.asis_adk_prompt_tokens) / r.asis_adk_prompt_tokens) * 100 : null;
          return `
            <tr>
              <td class="mono"><strong>Turn ${r.turn}</strong></td>
              <td>${escapeHtml(r.prompt || "")}</td>
              <td class="mono" style="color:var(--red);">${fmtTok(r.asis_adk_prompt_tokens)} tok</td>
              <td class="mono" style="color:var(--green);font-weight:700;">${fmtTok(r.tobe_adk_prompt_tokens)} tok (${fmtDelta(pct)})</td>
              <td class="mono">${Number(r.tobe_compacted_dropped || 0)}</td>
            </tr>
          `;
        }).join("");
        turnCurveHtml = `
          <div style="margin-bottom:16px;">
            <div style="font-size:13px;font-weight:700;margin-bottom:6px;">${S.wbLiveS4TableTitle}</div>
            <div class="table-wrap">
              <table class="data-table">
                <thead>
                  <tr>
                    <th>Turn</th>
                    <th>Prompt</th>
                    <th>As-Is ADK prompt</th>
                    <th>To-Be ADK prompt</th>
                    <th>To-Be items evicted</th>
                  </tr>
                </thead>
                <tbody>${rows}</tbody>
              </table>
            </div>
          </div>
        `;
      }

      let stateHtml = "";
      if (res.state_summary) {
        const st = res.state_summary;
        stateHtml = `
          <div class="sub-box" style="margin-bottom:14px;font-size:12.8px;">
            <strong>${S.wbStateTitle}</strong>
            <span class="mono"> ${escapeHtml(st.new_session_id || "")} · user profile: ${escapeHtml(JSON.stringify(st.rehydrated_user_profile || null))} · pinned insights: ${Number(st.rehydrated_pinned_insights || 0)}</span>
          </div>
        `;
      }

      const maxBar = Math.max(1, m.asis_adk_prompt_tokens || 0, m.tobe_adk_prompt_tokens || 0);
      const w = v => Math.max(2, Math.min(100, ((v || 0) / maxBar) * 100)).toFixed(1);

      const traceHtml = tr ? `
          <div class="card-section-block">
            <div class="card-section-heading ${measuredBqca ? "green" : ""}">${measuredBqca ? S.wbTraceTitleMeasured : S.wbTraceTitle}</div>
            <div class="mono" style="font-size:12.6px;line-height:1.7;">
              BQCA input tokens: <strong>To-Be ${fmtTok(tr.tobe_bqca_input_tokens)}</strong> vs As-Is ${fmtTok(tr.asis_bqca_input_tokens)}<br/>
              Total input (ADK + BQCA): <strong>To-Be ${fmtTok(tr.tobe_total_input_tokens)}</strong> vs As-Is ${fmtTok(tr.asis_total_input_tokens)} (<strong style="color:${deltaColor(tr.total_input_delta_pct)};">${fmtDelta(tr.total_input_delta_pct)}</strong>)<br/>
              Cost estimate per turn: <strong>To-Be $${Number(tr.tobe_cost_usd || 0).toFixed(4)}</strong> vs As-Is $${Number(tr.asis_cost_usd || 0).toFixed(4)} (<strong style="color:${deltaColor(tr.cost_delta_pct)};">${fmtDelta(tr.cost_delta_pct)}</strong>)
            </div>
            <div style="font-size:12px;color:var(--text-secondary);margin-top:4px;max-width:86ch;">${measuredBqca ? S.wbTraceNoteMeasured : S.wbTraceNote + " <span class=\"mono\">" + escapeHtml(cal.measured_at_utc || "") + "</span>"}</div>
          </div>
        ` : `<div class="card-section-block" style="font-size:12.8px;color:var(--text-secondary);">${S.wbTraceUnavailable}</div>`;

      const sqlToggleLabel = (S.deck && S.deck.sqlDetailsSummary) || "Generated SQL & Call Telemetry";
      const bannerCls = isBaseline ? "baseline-banner" : "live-banner";
      const cardCls = isBaseline ? "is-baseline-result" : "is-live-result";
      const statusCls = isBaseline
        ? "baseline-status-pill"
        : ("live-status-pill" + (res.status === "SUCCESS" ? "" : " err"));

      return `
        <div class="live-dual-card ${cardCls}">
          <div class="module-banner ${bannerCls}">
            <h3 class="module-banner-title">
              <span>${isBaseline ? S.baselineCardBadge : S.wbLiveCardBadge} · ${escapeHtml(res.scenario_code)}</span>
              <span class="${statusCls}">${escapeHtml(res.status || "SUCCESS")}</span>
            </h3>
            <div class="mono" style="font-size:12.3px;opacity:0.94;">
              Wall-Clock: <strong>${secs(res.wall_clock_ms)}</strong> · google-adk ${escapeHtml(res.adk_version || "")}
            </div>
          </div>

          <div class="dual-card-prompt-strip">
            <div><strong>${S.wbExecutedPromptLabel}:</strong> "${escapeHtml(res.prompt_executed)}"</div>
          </div>

          <div class="dual-card-body">
            ${prereqHtml}

            <div class="metric-ribbon">
              <div class="metric-cell">
                <div class="m-k">${S.wbMetricAdk}</div>
                <div class="m-v mono" style="color:${deltaColor(m.adk_prompt_delta_pct)};">${fmtTok(m.tobe_adk_prompt_tokens)} vs ${fmtTok(m.asis_adk_prompt_tokens)} (${fmtDelta(m.adk_prompt_delta_pct)})</div>
              </div>
              <div class="metric-cell">
                <div class="m-k">${S.wbMetricCalls}</div>
                <div class="m-v mono">${fmtTok(m.tobe_bqca_calls)} vs ${fmtTok(m.asis_bqca_calls)}</div>
              </div>
              <div class="metric-cell">
                <div class="m-k">${S.wbMetricLatency}</div>
                <div class="m-v mono">${secs(m.tobe_latency_ms)} vs ${secs(m.asis_latency_ms)}</div>
              </div>
              <div class="metric-cell">
                <div class="m-k">${S.wbMetricLlmCalls}</div>
                <div class="m-v mono">${fmtTok(m.tobe_llm_calls)} vs ${fmtTok(m.asis_llm_calls)}</div>
              </div>
            </div>

            <div style="margin-bottom:14px;">
              <div style="font-size:12.5px;font-weight:700;color:var(--text);margin-bottom:6px;">${S.wbBarTitle}</div>
              <div class="dual-bar-track">
                <div class="bar-line">
                  <span class="mono" style="font-size:11px;width:52px;color:var(--red);font-weight:700;">As-Is</span>
                  <div style="flex:1;background:#E8EAED;border-radius:4px;overflow:hidden;"><div class="bar-fill-asis" style="width:${w(m.asis_adk_prompt_tokens)}%;"></div></div>
                  <span class="mono" style="font-size:11.5px;width:110px;text-align:right;">${fmtTok(m.asis_adk_prompt_tokens)} tok</span>
                </div>
                <div class="bar-line">
                  <span class="mono" style="font-size:11px;width:52px;color:var(--green);font-weight:700;">To-Be</span>
                  <div style="flex:1;background:#E8EAED;border-radius:4px;overflow:hidden;"><div class="bar-fill-tobe" style="width:${w(m.tobe_adk_prompt_tokens)}%;"></div></div>
                  <span class="mono" style="font-size:11.5px;width:110px;text-align:right;color:var(--green);font-weight:700;">${fmtTok(m.tobe_adk_prompt_tokens)} tok</span>
                </div>
              </div>
            </div>

            ${traceHtml}
            ${turnCurveHtml}
            ${stateHtml}
            ${referenceBoxHtml(res.reference || (isBaseline ? findReferenceSnapshot(res.prompt_executed) : null), !res.reference)}

            <div class="ab-split-grid">
              <div class="ab-col-card asis">
                <div class="ab-col-head">
                  <span class="ab-col-title">${escapeHtml(asis.label || "As-Is")}</span>
                  <span class="mono" style="font-size:11.8px;font-weight:600;">ADK ${fmtTok(asisAdk.prompt_tokens)} tok · ${secs(asis.latency_ms)}</span>
                </div>
                <div class="ab-col-body">
                  ${sideErrors(asis)}
                  <div class="answer-box">${formatAgentAnswer(asis.answer)}</div>
                  ${asis.markdown_table ? `<div>${parseMarkdownTableToHtml(asis.markdown_table)}</div>` : ""}
                  <details class="ab-sql-details">
                    <summary>${sqlToggleLabel}</summary>
                    <div class="mono" style="font-size:11.5px;color:var(--text-secondary);margin:8px 0;">
                      Tools: ${escapeHtml((asis.tool_calls || []).join(", ") || "none")} · ${S.wbMsgsPerCall}: ${escapeHtml(JSON.stringify(asis.bqca_messages_sent || []))} · ${S.wbToolResp}: ${fmtTok(asis.tool_response_chars)} chars · cached: ${fmtTok(asisAdk.cached_tokens)}
                    </div>
                    ${asis.generated_sql ? `<pre class="sql-block">${escapeHtml(asis.generated_sql)}</pre>` : ""}
                  </details>
                </div>
              </div>

              <div class="ab-col-card tobe">
                <div class="ab-col-head">
                  <span class="ab-col-title">${escapeHtml(tobe.label || "To-Be")}</span>
                  <span class="mono" style="font-size:11.8px;font-weight:700;">ADK ${fmtTok(tobeAdk.prompt_tokens)} tok · ${secs(tobe.latency_ms)}</span>
                </div>
                <div class="ab-col-body">
                  ${sideErrors(tobe)}
                  <div class="answer-box">${formatAgentAnswer(tobe.answer)}</div>
                  ${tobe.markdown_table ? `<div>${parseMarkdownTableToHtml(tobe.markdown_table)}</div>` : ""}
                  <details class="ab-sql-details">
                    <summary>${sqlToggleLabel}</summary>
                    <div class="mono" style="font-size:11.5px;color:var(--text-secondary);margin:8px 0;">
                      Agents: ${escapeHtml((tobeAdk.agents_invoked || []).join(" > ") || "none")} · BQCA: ${escapeHtml((tobe.bqca_agents || []).join(", ") || "none")} · ${S.wbMsgsPerCall}: ${escapeHtml(JSON.stringify(tobe.bqca_messages_sent || []))} · cached: ${fmtTok(tobeAdk.cached_tokens)}
                    </div>
                    ${tobe.generated_sql ? `<pre class="sql-block">${escapeHtml(tobe.generated_sql)}</pre>` : ""}
                  </details>
                </div>
              </div>
            </div>
          </div>
        </div>
      `;
    }


    // ------------------------------------------------------------------------------------------
    // Live execution flow. The backend streams each ADK event of the run as a `step`
    // (agent, tool call, tool response). FLOW_MAP ties ADK names to diagram elements; a name
    // that is not in the map lights nothing and is only named in the status line.
    // ------------------------------------------------------------------------------------------
    const FLOW_MIN_STEP_MS = 350;
    const flowRecorded = {};
    const flowState = {};
    const flowQueues = { tobe: { items: [], timer: null }, asis: { items: [], timer: null } };
    let flowRunningCode = null;

    function flowBoxHtml(code) {
      const S = UI_STRINGS;
      const hasRun = (flowRecorded[code] || []).length > 0;
      return `
        <div class="flow-box" id="wb-flow-box">
          <div class="flow-head">
            <div>
              <div class="flow-title">${S.flowTitle}</div>
              <div class="flow-desc">${S.flowDesc}</div>
            </div>
            <button type="button" class="btn-outline" id="flow-replay-btn" style="${hasRun ? "" : "display:none;"}">${S.flowReplay}</button>
          </div>
          <div class="flow-body-inner">
            <div class="flow-svg-wrap">${FLOW_SVG}</div>
            <div class="flow-status mono" id="flow-status-tobe"><b>[To-Be]</b> ${S.flowIdle}</div>
            <div class="flow-status mono" id="flow-status-asis"><b>[As-Is]</b> ${S.flowIdle}</div>
            <div class="flow-legend">
              <span><span class="flow-chip active"></span>${S.flowLegendActive}</span>
              <span><span class="flow-chip done"></span>${S.flowLegendDone}</span>
              <span><span class="flow-chip"></span>${S.flowLegendIdle}</span>
            </div>
            <details style="margin-top:6px;font-size:12px;color:var(--text-secondary);">
              <summary style="cursor:pointer;font-weight:600;color:var(--blue);">${(S.deck && S.deck.flowNoteSummary) || "Diagram streaming notes"}</summary>
              <div style="margin-top:4px;max-width:84ch;line-height:1.55;">${S.flowNote}</div>
            </details>
          </div>
        </div>`;
    }

    function flowRenderStatus(side) {
      const el = document.getElementById("flow-status-" + side);
      const st = flowState[side];
      if (!el) return;
      const tag = side === "tobe" ? "[To-Be]" : "[As-Is]";
      if (!st || !st.text) { el.innerHTML = `<b>${tag}</b> ${UI_STRINGS.flowIdle}`; return; }
      const secs = st.running ? " · " + ((Date.now() - st.stepAt) / 1000).toFixed(1) + "s" : "";
      el.innerHTML = `<b>${tag}</b> ${escapeHtml(st.text)}${secs}`;
    }

    function flowTick() { flowRenderStatus("tobe"); flowRenderStatus("asis"); }

    function flowReset(side) {
      document.querySelectorAll(`[id^="lf-${side}-"]`).forEach(el => el.classList.remove("lf-active", "lf-done"));
      flowState[side] = { entered: false, text: "", stepAt: Date.now(), running: false };
    }

    function flowSettle(side) {
      document.querySelectorAll(`[id^="lf-${side}-"].lf-active`).forEach(el => {
        el.classList.remove("lf-active");
        el.classList.add("lf-done");
      });
    }

    function flowMark(side, nodes, edges) {
      (nodes || []).forEach(id => {
        const el = document.getElementById(`lf-${side}-n-${id}`);
        if (el) { el.classList.remove("lf-done"); el.classList.add("lf-active"); }
      });
      (edges || []).forEach(id => {
        const el = document.getElementById(`lf-${side}-e-${id}`);
        if (el) {
          el.classList.remove("lf-done");
          el.classList.add("lf-active");
          el.parentNode.appendChild(el);   // edges share segments: draw the lit one on top
        }
      });
    }

    function flowApply(side, st) {
      const M = FLOW_MAP[side];
      const S = UI_STRINGS;
      if (!M) return;
      if (st.kind === "start") {
        flowReset(side);
        flowMark(side, [M.user], []);
        Object.assign(flowState[side], { text: S.flowStepStart + " " + (st.prompt || ""), stepAt: Date.now(), running: true });
        flowRenderStatus(side);
        return;
      }
      const state = flowState[side] || (flowState[side] = { entered: false, text: "", stepAt: Date.now(), running: true });
      const a = M.agents[st.agent];
      let note = "";
      if (!state.entered && a) {
        state.entered = true;
        flowSettle(side);
        flowMark(side, [a], a === M.entry ? [M.entryEdge] : []);
        if (a !== M.entry) note = " (" + S.flowNoRootHop + ")";
      }
      let text = state.text;
      if (st.kind === "call") {
        flowSettle(side);
        const nodes = a ? [a] : [];
        const edges = [];
        let known = true;
        if (st.name === "transfer_to_agent") {
          const t = M.agents[st.target];
          if (a && t) {
            nodes.push(t);
            (M.transfers[a + "|" + t] || M.transfers[t + "|" + a] || []).forEach(e => edges.push(e));
          } else { known = false; }
        } else if (M.fanout && st.name === M.fanout.tool) {
          nodes.push(M.fanout.node);
          edges.push(M.fanout.edge);
          (st.domains || []).forEach(d => {
            const x = M.fanout.domains[d];
            if (x) { x.nodes.forEach(n => nodes.push(n)); x.edges.forEach(e => edges.push(e)); }
          });
        } else if (M.tools[st.name]) {
          M.tools[st.name].nodes.forEach(n => nodes.push(n));
          M.tools[st.name].edges.forEach(e => edges.push(e));
        } else { known = false; }
        flowMark(side, nodes, edges);
        const arg = st.target ? "(" + st.target + ")" : ((st.domains || []).length ? "(" + st.domains.join(", ") + ")" : "");
        const fanCalls = (M.fanout && st.name === M.fanout.tool && (st.domains || []).length) ? " · " + S.flowFanCalls.replace("{N}", st.domains.length) : "";
        text = st.agent + " → " + st.name + arg + fanCalls + (known ? "" : " " + S.flowNotOnDiagram) + note;
      } else if (st.kind === "response") {
        if (st.name !== "transfer_to_agent") {
          flowSettle(side);
          if (a) flowMark(side, [a], []);
          text = st.name + " → " + st.agent + " (" + S.flowReturned + ")";
        }
      } else if (st.kind === "final") {
        flowSettle(side);
        flowMark(side, [M.user], []);
        text = st.agent + ": " + S.flowFinal + note;
      } else if (st.kind === "end") {
        flowSettle(side);
        text = S.flowDone + " " + ((st.t_ms || 0) / 1000).toFixed(1) + "s";
      }
      state.text = text;
      state.stepAt = Date.now();
      state.running = st.kind !== "end";
      flowRenderStatus(side);
    }

    function flowDrain(side) {
      const q = flowQueues[side];
      const item = q.items.shift();
      if (!item) { q.timer = null; return; }
      flowApply(side, item);
      q.timer = setTimeout(() => flowDrain(side), FLOW_MIN_STEP_MS);
    }

    function flowEnqueue(side, st) {
      const q = flowQueues[side];
      if (!q) return;
      q.items.push(st);
      if (!q.timer) flowDrain(side);
    }

    function flowClearQueues() {
      Object.values(flowQueues).forEach(q => { q.items = []; if (q.timer) clearTimeout(q.timer); q.timer = null; });
    }

    function flowOnStep(code, evt) {
      (flowRecorded[code] = flowRecorded[code] || []).push(evt);
      const shown = BENCHMARK_DATA.scenarios[activeScenarioIdx];
      if (shown && shown.code === code) flowEnqueue(evt.side, evt);
    }

    // Re-applies the recorded steps of a scenario: at once after a re-render, or step by step for a replay.
    function flowRestore(code, animate) {
      flowClearQueues();
      const steps = flowRecorded[code] || [];
      if (!steps.length) return;
      if (animate) { flowReset("tobe"); flowReset("asis"); steps.forEach(s => flowEnqueue(s.side, s)); }
      else { steps.forEach(s => flowApply(s.side, s)); }
    }

    function flowBind(code) {
      const btn = document.getElementById("flow-replay-btn");
      if (btn) btn.addEventListener("click", () => { if (flowRunningCode !== code) flowRestore(code, true); });
      flowRestore(code, false);
    }

    async function triggerWorkbenchDualStream(scenarioCode, s4Mode) {
      if (workbenchRunning) return;
      const S = UI_STRINGS;
      const ta = document.getElementById("wb-prompt-input");
      const promptText = (ta ? ta.value : "").trim();
      if (!promptText) return;

      customPromptDrafts[scenarioCode] = promptText;
      workbenchRunning = true;

      const dualBtn = document.getElementById("wb-run-dual-btn");
      const appendBtn = document.getElementById("wb-append-turn-btn");
      const sseContainer = document.getElementById("wb-sse-stream-container");
      const cardContainer = document.getElementById("wb-live-dual-card-container");

      if (dualBtn) {
        dualBtn.disabled = true;
        dualBtn.textContent = S.wbRunningDual.replace("{CODE}", scenarioCode);
      }
      if (appendBtn) appendBtn.disabled = true;
      if (cardContainer) {
        const pendTitle = ((S.deck && S.deck.pendingResultTitle) || "Running Live Dual A/B on Google Cloud ({CODE})...").replace("{CODE}", escapeHtml(scenarioCode));
        const pendSub = (S.deck && S.deck.pendingResultSub) || "Executing As-Is and To-Be in parallel on Vertex AI and BigQuery. Results will appear here automatically.";
        cardContainer.innerHTML = `
          <div class="live-skeleton-card" role="status" aria-live="polite">
            <div class="module-banner wb-banner">
              <h3 class="module-banner-title">${pendTitle}</h3>
              <span class="module-banner-badge">RUNNING</span>
            </div>
            <div style="padding:18px 20px;">
              <div style="font-size:13px;color:var(--text-secondary);margin-bottom:14px;">${pendSub}</div>
              <div class="ab-split-grid">
                <div style="display:flex;flex-direction:column;gap:10px;"><div class="skel-bar" style="width:45%;height:18px;"></div><div class="skel-bar"></div><div class="skel-bar" style="width:82%;"></div></div>
                <div style="display:flex;flex-direction:column;gap:10px;"><div class="skel-bar" style="width:45%;height:18px;"></div><div class="skel-bar"></div><div class="skel-bar" style="width:86%;"></div></div>
              </div>
            </div>
          </div>`;
      }

      const startMs = Date.now();
      const logs = [];
      flowClearQueues();
      flowRecorded[scenarioCode] = [];
      flowRunningCode = scenarioCode;
      flowReset("tobe");
      flowReset("asis");
      flowTick();
      const renderLogs = () => {
        if (!sseContainer) return;
        const elapsed = ((Date.now() - startMs) / 1000).toFixed(1);
        const itemsHtml = logs.map(item => {
          const cls = item.side === "asis" ? "sse-tag-asis" : (item.side === "tobe" ? "sse-tag-tobe" : "sse-tag-both");
          const tag = item.side === "asis" ? "[As-Is]" : (item.side === "tobe" ? "[To-Be]" : "[Dual Engine]");
          return `<div class="sse-item mono"><span class="${cls}">${tag}</span> ${escapeHtml(item.detail)}</div>`;
        }).join("");
        sseContainer.innerHTML = `
          <div class="sse-log-box">
            <div class="mono" style="display:flex;justify-content:space-between;color:#93C5FD;font-weight:700;margin-bottom:6px;border-bottom:1px solid #374151;padding-bottom:4px;">
              <span>${S.wbSseHeader} (${escapeHtml(scenarioCode)})</span>
              <span>${elapsed}s</span>
            </div>
            ${itemsHtml}
          </div>
        `;
        const box = sseContainer.querySelector(".sse-log-box");
        if (box) box.scrollTop = box.scrollHeight;
      };

      logs.push({ side: "both", detail: S.callingEndpoint + " (" + BENCHMARK_DATA.environment.gcp_project + ")..." });
      renderLogs();
      const timerId = setInterval(() => { renderLogs(); flowTick(); }, 400);

      try {
        const resp = await fetch("/api/workbench/stream", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            visitor_id: getVisitorId(),
            scenario_code: scenarioCode,
            prompt: promptText,
            s4_mode: s4Mode || "burst",
          }),
        });

        if (!resp.ok || !resp.body) {
          throw new Error("HTTP " + resp.status);
        }

        const reader = resp.body.getReader();
        const decoder = new TextDecoder("utf-8");
        let buf = "";

        while (true) {
          const { value, done } = await reader.read();
          if (done) break;
          buf += decoder.decode(value, { stream: true });
          const parts = buf.split("\n\n");
          buf = parts.pop() || "";

          for (const chunk of parts) {
            const line = chunk.trim();
            if (!line.startsWith("data:")) continue;
            const jsonStr = line.slice(5).trim();
            if (!jsonStr) continue;
            let evt = null;
            try { evt = JSON.parse(jsonStr); } catch (_) { continue; }
            if (!evt) continue;

            if (evt.type === "progress") {
              logs.push({ side: evt.side || "both", detail: evt.detail || "" });
              renderLogs();
            } else if (evt.type === "step") {
              flowOnStep(scenarioCode, evt);
            } else if (evt.type === "complete" && evt.payload) {
              clearInterval(timerId);
              liveRunResults[scenarioCode] = evt.payload;
              if (cardContainer) {
                cardContainer.innerHTML = buildDualComparisonCardHtml(evt.payload);
                const liveCard = cardContainer.querySelector(".live-dual-card");
                if (liveCard) {
                  liveCard.classList.add("live-result-flash");
                  liveCard.scrollIntoView({ behavior: "smooth", block: "nearest" });
                }
              }
              renderProgressiveTracker();
              if (scenarioCode === "S4") {
                renderScenario(activeScenarioIdx);
              }
            } else if (evt.type === "error") {
              logs.push({ side: "asis", detail: "Error: " + (evt.message || "Unknown error") });
              renderLogs();
            }
          }
        }
      } catch (err) {
        logs.push({ side: "asis", detail: "Stream error: " + err.message });
        renderLogs();
      } finally {
        clearInterval(timerId);
        workbenchRunning = false;
        flowRunningCode = null;
        const replayBtn = document.getElementById("flow-replay-btn");
        if (replayBtn && (flowRecorded[scenarioCode] || []).length) replayBtn.style.display = "";
        if (dualBtn) {
          dualBtn.disabled = false;
          dualBtn.textContent = S.wbBtnRunDual.replace("{CODE}", scenarioCode);
        }
        if (appendBtn) appendBtn.disabled = false;
        renderProgressiveTracker();
      }
    }

    async function resetWorkbenchSession() {
      if (!liveApiAvailable || workbenchRunning) return;
      try {
        await fetch("/api/workbench/reset", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ visitor_id: getVisitorId() }),
        });
      } catch (_) {}
      Object.keys(liveRunResults).forEach(k => delete liveRunResults[k]);
      Object.keys(customPromptDrafts).forEach(k => delete customPromptDrafts[k]);
      renderScenario(activeScenarioIdx);
    }

    function s4MeasuredRows() {
      return (BENCHMARK_DATA.s4_turn_curve || []).filter(r => r.bqca_basis === "measured");
    }

    // Total input tokens per turn (measured ADK prompt + measured BQCA input) over the S4 session.
    function renderTurnScalingSvg() {
      const S = UI_STRINGS;
      const el = document.getElementById("svg-turn-chart");
      if (!el) return;
      const pts = s4MeasuredRows();
      if (pts.length < 2) {
        el.innerHTML = `<div style="font-size:13px;color:var(--text-secondary);">${S.chartNoData}</div>`;
        return;
      }
      const W = 560, H = 260, padL = 58, padR = 20, padT = 22, padB = 38;
      const maxY = Math.max(...pts.map(p => Math.max(p.asis_total_input_tokens, p.tobe_total_input_tokens))) * 1.15;
      const xPos = i => padL + (i / (pts.length - 1)) * (W - padL - padR);
      const yPos = v => padT + (1 - v / maxY) * (H - padT - padB);
      const poly = key => pts.map((p, i) => `${xPos(i).toFixed(1)},${yPos(p[key]).toFixed(1)}`).join(" ");
      let grid = "";
      for (let g = 0; g <= 4; g++) {
        const val = (maxY / 4) * g;
        const y = yPos(val).toFixed(1);
        grid += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="#E8EAED" stroke-width="1"/>`;
        grid += `<text x="${padL - 8}" y="${Number(y) + 4}" text-anchor="end" font-size="10.5" fill="#5F6368" font-family="Roboto Mono">${Math.round(val / 1000)}K</text>`;
      }
      const xLabels = pts.map((p, i) => `<text x="${xPos(i).toFixed(1)}" y="${H - 12}" text-anchor="middle" font-size="10.5" fill="#5F6368">T${p.turn}</text>`).join("");
      const dots = (key, color) => pts.map((p, i) => `<circle cx="${xPos(i).toFixed(1)}" cy="${yPos(p[key]).toFixed(1)}" r="3.2" fill="${color}"/>`).join("");
      el.innerHTML = `
        <svg viewBox="0 0 ${W} ${H}" width="100%" height="auto" role="img">
          ${grid}
          ${xLabels}
          <polyline fill="none" stroke="#C5221F" stroke-width="2.5" points="${poly("asis_total_input_tokens")}"/>
          <polyline fill="none" stroke="#137333" stroke-width="2.8" points="${poly("tobe_total_input_tokens")}"/>
          ${dots("asis_total_input_tokens", "#C5221F")}
          ${dots("tobe_total_input_tokens", "#137333")}
          <rect x="${padL}" y="4" width="12" height="10" rx="2" fill="#C5221F"/>
          <text x="${padL + 17}" y="13" font-size="11" fill="#5F6368">As-Is</text>
          <rect x="${padL + 70}" y="4" width="12" height="10" rx="2" fill="#137333"/>
          <text x="${padL + 87}" y="13" font-size="11" fill="#5F6368">To-Be</text>
        </svg>
      `;
    }

    // ADK prompt tokens per turn (Vertex AI usage_metadata) over the S4 session.
    function renderAdkMeasuredSvg() {
      const el = document.getElementById("svg-adk-measured-chart");
      if (!el) return;
      const items = BENCHMARK_DATA.s4_turn_curve || [];
      const W = 560, H = 260, padL = 52, padR = 24, padT = 26, padB = 40;
      const maxT = Math.max(1000, ...items.map(r => Math.max(r.asis_adk_prompt_tokens, r.tobe_adk_prompt_tokens))) * 1.18;
      const slotW = (W - padL - padR) / Math.max(1, items.length);
      const yPos = v => padT + (1 - v / maxT) * (H - padT - padB);
      const baseY = H - padB;
      let bars = "";
      items.forEach((it, i) => {
        const cx = padL + slotW * i + slotW / 2;
        const yAsis = yPos(it.asis_adk_prompt_tokens);
        const yTobe = yPos(it.tobe_adk_prompt_tokens);
        bars += `<rect x="${(cx - 20).toFixed(1)}" y="${yAsis.toFixed(1)}" width="18" height="${(baseY - yAsis).toFixed(1)}" rx="3" fill="#EA4335"/>`;
        bars += `<text x="${(cx - 11).toFixed(1)}" y="${(yAsis - 4).toFixed(1)}" text-anchor="middle" font-size="9" fill="#C5221F" font-family="Roboto Mono">${(it.asis_adk_prompt_tokens / 1000).toFixed(1)}K</text>`;
        bars += `<rect x="${(cx + 2).toFixed(1)}" y="${yTobe.toFixed(1)}" width="18" height="${(baseY - yTobe).toFixed(1)}" rx="3" fill="#137333"/>`;
        bars += `<text x="${(cx + 11).toFixed(1)}" y="${(yTobe - 4).toFixed(1)}" text-anchor="middle" font-size="9" font-weight="700" fill="#137333" font-family="Roboto Mono">${(it.tobe_adk_prompt_tokens / 1000).toFixed(1)}K</text>`;
        bars += `<text x="${cx.toFixed(1)}" y="${H - 14}" text-anchor="middle" font-size="10.5" font-weight="600" fill="#202124">T${it.turn}</text>`;
      });
      el.innerHTML = `
        <svg viewBox="0 0 ${W} ${H}" width="100%" height="auto" role="img">
          <line x1="${padL}" y1="${baseY}" x2="${W - padR}" y2="${baseY}" stroke="#DADCE0" stroke-width="1"/>
          <rect x="${padL}" y="4" width="12" height="10" rx="2" fill="#EA4335"/>
          <text x="${padL + 17}" y="13" font-size="11" fill="#5F6368">As-Is</text>
          <rect x="${padL + 70}" y="4" width="12" height="10" rx="2" fill="#137333"/>
          <text x="${padL + 87}" y="13" font-size="11" fill="#5F6368">To-Be</text>
          ${bars}
        </svg>
      `;
    }

    // Yearly cost at list prices, scaled linearly from the measured average cost per turn of the S4 session.
    function updateTcoCalculator() {
      const S = UI_STRINGS;
      const avg = BENCHMARK_DATA.s4_average_per_turn || {};
      const qpd = Number(document.getElementById("rng-qpd").value);
      document.getElementById("lbl-qpd").textContent = `${qpd.toLocaleString()} / day`;
      const fmtUsd = v => "$" + Math.round(v).toLocaleString();
      if (!avg.asis_cost_usd || avg.tobe_cost_usd === null || avg.tobe_cost_usd === undefined) {
        document.getElementById("tco-annual-savings").textContent = "n/a";
        return;
      }
      const yrAsis = qpd * 365 * avg.asis_cost_usd;
      const yrTobe = qpd * 365 * avg.tobe_cost_usd;
      const pct = pctDelta(yrAsis, yrTobe);
      document.getElementById("tco-annual-savings").textContent = `${fmtUsd(yrAsis - yrTobe)} / yr`;
      document.getElementById("tco-annual-savings").style.color = deltaColor(pct);
      document.getElementById("tco-pct-note").textContent = S.tcoPctTemplate.replace("{PCT}", fmtDelta(pct));
      document.getElementById("tco-asis").textContent = fmtUsd(yrAsis);
      document.getElementById("tco-tobe").textContent = fmtUsd(yrTobe);
      document.getElementById("tco-asis-turn").textContent = `$${Number(avg.asis_cost_usd).toFixed(4)} / turn · ${fmtTok(avg.asis_total_input_tokens)} input tok`;
      document.getElementById("tco-tobe-turn").textContent = `$${Number(avg.tobe_cost_usd).toFixed(4)} / turn · ${fmtTok(avg.tobe_total_input_tokens)} input tok`;
    }


    let activeSlideIdx = 0;
    const SLIDE_HASHES = ["#one-pager", "#demo-guide", "#scenarios", "#overview", "#architecture", "#benchmarks", "#repository"];

    function goToSlide(targetIdx, opts) {
      const options = opts || {};
      const slides = Array.from(document.querySelectorAll("section.portal-slide"));
      if (!slides.length) return;
      const clamped = Math.max(0, Math.min(slides.length - 1, Number(targetIdx) || 0));

      if (document.body.classList.contains("scroll-mode")) {
        const el = slides[clamped];
        if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
        activeSlideIdx = clamped;
        syncDeckControls();
        return;
      }

      const prevSlideIdx = activeSlideIdx;
      const dir = clamped >= prevSlideIdx ? "anim-next" : "anim-prev";
      slides.forEach((sec, i) => {
        sec.classList.remove("active-slide", "anim-next", "anim-prev");
        if (i === clamped) {
          sec.classList.add("active-slide");
          if (clamped !== prevSlideIdx) sec.classList.add(dir);
        }
      });
      activeSlideIdx = clamped;
      syncDeckControls();

      if (!options.skipHash && SLIDE_HASHES[clamped]) {
        try {
          history.replaceState(null, "", SLIDE_HASHES[clamped]);
        } catch (e) {}
      }
      if (options.scrollTargetId) {
        const sub = document.getElementById(options.scrollTargetId);
        if (sub) {
          sub.scrollIntoView({ behavior: "smooth", block: "start" });
          return;
        }
      }
      window.scrollTo({ top: 0, behavior: options.instantScroll ? "auto" : "smooth" });
    }

    function syncDeckControls() {
      const D = UI_STRINGS.deck || {};
      const tot = SLIDE_HASHES.length;

      document.querySelectorAll("#deck-stepper .slide-tab-btn").forEach((btn, idx) => {
        const isAct = idx === activeSlideIdx && document.body.classList.contains("deck-mode");
        btn.setAttribute("role", "tab");
        btn.setAttribute("aria-selected", isAct ? "true" : "false");
        btn.classList.toggle("active", isAct);
        if (isAct) btn.setAttribute("aria-current", "step");
        else btn.removeAttribute("aria-current");
      });

      const prevBtn = document.getElementById("deck-prev-btn");
      const nextBtn = document.getElementById("deck-next-btn");
      if (prevBtn) prevBtn.disabled = activeSlideIdx <= 0;
      if (nextBtn) nextBtn.disabled = activeSlideIdx >= tot - 1;
    }

    function initDeckNavigation() {
      const D = UI_STRINGS.deck || {};

      document.querySelectorAll("[data-goto-slide]").forEach(el => {
        el.addEventListener("click", e => {
          e.preventDefault();
          const idx = Number(el.dataset.gotoSlide);
          if (!isNaN(idx)) goToSlide(idx);
        });
      });

      document.querySelectorAll("[data-open-stage]").forEach(el => {
        el.addEventListener("click", e => {
          e.preventDefault();
          const stIdx = Number(el.dataset.openStage);
          if (!isNaN(stIdx) && BENCHMARK_DATA.scenarios[stIdx]) {
            renderScenario(stIdx, { animateStage: false });
            goToSlide(2);
          }
        });
      });

      const prevBtn = document.getElementById("deck-prev-btn");
      const nextBtn = document.getElementById("deck-next-btn");
      if (prevBtn) prevBtn.addEventListener("click", () => goToSlide(activeSlideIdx - 1));
      if (nextBtn) nextBtn.addEventListener("click", () => goToSlide(activeSlideIdx + 1));

      const viewToggle = document.getElementById("view-mode-toggle");
      if (viewToggle) {
        viewToggle.addEventListener("click", () => {
          const toScroll = document.body.classList.contains("deck-mode");
          document.body.classList.toggle("deck-mode", !toScroll);
          document.body.classList.toggle("scroll-mode", toScroll);
          viewToggle.classList.toggle("active-full", toScroll);
          viewToggle.textContent = toScroll
            ? (D.slideModeBtn || "Slide Deck View")
            : (D.fullPageBtn || "Full Page View");
          syncDeckControls();
          if (!toScroll) goToSlide(activeSlideIdx, { instantScroll: true });
        });
      }

      document.addEventListener("keydown", e => {
        if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
        if (!document.body.classList.contains("deck-mode")) return;
        const modal = document.getElementById("fig-modal");
        if (modal && modal.classList.contains("open")) return;
        const ae = document.activeElement;
        if (ae && (ae.tagName === "INPUT" || ae.tagName === "TEXTAREA" || ae.tagName === "SELECT" || ae.isContentEditable)) return;
        if (e.key === "ArrowRight") {
          if (activeSlideIdx < SLIDE_HASHES.length - 1) {
            e.preventDefault();
            goToSlide(activeSlideIdx + 1);
          }
        } else if (e.key === "ArrowLeft") {
          if (activeSlideIdx > 0) {
            e.preventDefault();
            goToSlide(activeSlideIdx - 1);
          }
        }
      });

      window.addEventListener("hashchange", () => {
        const h = (window.location.hash || "").toLowerCase();
        const m = SLIDE_HASHES.indexOf(h);
        if (m >= 0 && m !== activeSlideIdx) {
          goToSlide(m, { skipHash: true });
        }
      });

      const initialHash = (window.location.hash || "").toLowerCase();
      const matchedIdx = SLIDE_HASHES.indexOf(initialHash);
      if (matchedIdx >= 0) {
        goToSlide(matchedIdx, { skipHash: true, instantScroll: true });
      } else {
        syncDeckControls();
      }
    }

    function initPortal() {
      const S = UI_STRINGS;
      document.getElementById("bench-ts").textContent = BENCHMARK_DATA.generated_at_utc;
      renderHeroKpis();

      const disclosureHtml = S.baselineDisclosureHtml;
      const heroGrid = document.getElementById("hero-kpi-grid");
      if (heroGrid) heroGrid.insertAdjacentHTML("afterend", disclosureHtml);
      const benchDesc = document.querySelector("#benchmarks .section-desc");
      if (benchDesc) benchDesc.insertAdjacentHTML("afterend", disclosureHtml);

      document.querySelectorAll("#diagram-tabs .tab-btn").forEach((btn, dIdx) => {
        btn.setAttribute("role", "tab");
        btn.setAttribute("aria-selected", dIdx === 0 ? "true" : "false");
        btn.addEventListener("click", () => {
          document.querySelectorAll("#diagram-tabs .tab-btn").forEach(b => {
            b.classList.remove("active");
            b.setAttribute("aria-selected", "false");
          });
          btn.classList.add("active");
          btn.setAttribute("aria-selected", "true");
          const f = S.figures[btn.dataset.fig];
          document.getElementById("fig-img").src = f.src;
          document.getElementById("fig-title").textContent = f.title;
          document.getElementById("fig-caption").textContent = f.caption;
        });
      });

      const modal = document.getElementById("fig-modal");
      const openModal = () => {
        document.getElementById("modal-img").src = document.getElementById("fig-img").src;
        document.getElementById("modal-title").textContent = document.getElementById("fig-title").textContent;
        modal.classList.add("open");
      };
      document.getElementById("zoom-fig-btn").addEventListener("click", openModal);
      document.getElementById("fig-img").addEventListener("click", openModal);
      document.getElementById("close-modal-btn").addEventListener("click", () => modal.classList.remove("open"));
      modal.addEventListener("click", e => { if (e.target === modal) modal.classList.remove("open"); });
      document.addEventListener("keydown", e => { if (e.key === "Escape") modal.classList.remove("open"); });

      const tabContainer = document.getElementById("scenario-tabs");
      BENCHMARK_DATA.scenarios.forEach((sc, idx) => {
        const b = document.createElement("button");
        b.className = "tab-btn" + (idx === 0 ? " active" : "");
        b.textContent = S.shortTitles[sc.code] || sc.code;
        b.addEventListener("click", () => renderScenario(idx));
        tabContainer.appendChild(b);
      });

      renderScenario(0);
      renderTurnScalingSvg();
      renderAdkMeasuredSvg();
      updateTcoCalculator();

      initDeckNavigation();

      document.querySelectorAll("[data-jump-scenario]").forEach(btn => {
        btn.addEventListener("click", () => {
          const idx = Number(btn.dataset.jumpScenario);
          if (!isNaN(idx) && BENCHMARK_DATA.scenarios[idx]) {
            renderScenario(idx, { animateStage: false });
            goToSlide(2);
          }
        });
      });

      document.getElementById("rng-qpd").addEventListener("input", updateTcoCalculator);

      if (window.location.protocol.startsWith("http")) {
        fetch("/api/health").then(r => r.ok ? r.json() : null).then(d => {
          if (d && d.status === "ok") {
            liveApiAvailable = true;
            document.getElementById("live-status-text").textContent = S.liveConnected.replace("{PROJ}", d.project_id);
            renderScenario(activeScenarioIdx);
          }
        }).catch(() => {});
      }
    }

    initPortal();
"""


UI_EN = {
    "deck": {
        "fullPageBtn": "Full Page View",
        "slideModeBtn": "Slide Deck View",
        "prevStageBtn": "← Prev Stage",
        "nextStageBtn": "Next Stage →",
        "resetStageBtn": "Reset Live Session",
        "whyStageSummary": "View Stage Context: As-Is Problem vs. To-Be Mechanism",
        "sqlDetailsSummary": "Generated SQL & Call Telemetry",
        "flowNoteSummary": "Diagram streaming notes",
        "pendingResultTitle": "Running Live Dual A/B on Google Cloud ({CODE})...",
        "pendingResultSub": "Executing As-Is and To-Be in parallel on Vertex AI and BigQuery. Results will appear here automatically.",
    },
    "heroKpis": {
        "k1Label": "S1 · BQCA input tokens per turn",
        "k1Sub": "To-Be vs As-Is, from Cloud Trace.",
        "k2Label": "S1 · Total input tokens (ADK + BQCA)",
        "k2Sub": "To-Be vs As-Is for the same question.",
        "k3Label": "S4 · Average total input per turn",
        "k3Sub": "Cost per turn:",
        "k4Label": "S5 · Recall in a new session",
        "k4Unit": "BQCA calls",
        "k4Sub": "To-Be answered from memory in",
    },
    "figures": {
        "fig1": {
            "src": "./diagrams/fig1_3tier_system_architecture.svg",
            "title": "Fig 1. End-to-End 3-Tier Enterprise System Architecture",
            "caption": "Tier 1 (ADK Root Orchestrator & 4-Scope State/Memory) → Tier 2 (6 Domain-Scoped Data Agents + Warehouse-wide Fallback) → Tier 3 (32-Table BigQuery Warehouse & Scoped Glossary).",
        },
        "fig2": {
            "src": "./diagrams/fig2_state_architectures_comparison.svg",
            "title": "Fig 2. Stateless One-Shot vs. Stateful ConversationReference vs. Proposed Hybrid",
            "caption": "Contrasts ADK Default DataAgentToolset (1-message stateless calls), Managed ConversationReference (single-agent lock-in), and ADK 3-Turn Sliding Window over Stateless Chat API.",
        },
        "fig3": {
            "src": "./diagrams/fig3_routing_paths_abc.svg",
            "title": "Fig 3. Root-to-SubAgent 3-Way Hybrid Routing (Paths A, B, C)",
            "caption": "Path A: Single-domain transfer_to_agent | Path B: Direct Peer-to-Peer Handoff | Path C: ThreadPoolExecutor Concurrent Chat API Fan-Out.",
        },
        "fig4": {
            "src": "./diagrams/fig4_token_diet_4scope_lifecycle.svg",
            "title": "Fig 4. ADK 4-Scope State Lifecycle & 2-Tier Token Diet",
            "caption": "Combines Turn Scope (temp) auto-eviction, before_model_callback 3-turn ADK compaction, 3-Turn Window BQCA window, and MemoryService short-circuiting.",
        },
    },
    "shortTitles": {
        "S1": "S1 · Routing & Schema Scoping",
        "S2": "S2 · Follow-Up Context",
        "S3": "S3 · Domain Switch & Fan-Out",
        "S4": "S4 · 8-Turn Token Development",
        "S5": "S5 · New Session Recall",
    },
    "scenarioBadge": "Empirical A/B Verification",
    "challengeLabel": "As-Is PoC Bottleneck",
    "mechanismLabel": "To-Be Best Practice Mechanism",
    "btnRunDisabled": "Live Re-Run Available on Cloud Run Deployment",
    "callingEndpoint": "Calling Vertex AI ADK + geminidataanalytics.googleapis.com/v1 live",
    "liveConnected": "Live GCP Connected ({PROJ})",
    "tcoPctTemplate": "{PCT} yearly cost, To-Be relative to As-Is",
    "trackerEyebrow": "S1 to S5 Tracker · Input Tokens",
    "trackerLiveCountLabel": "steps run live",
    "trackerTitle": "Total Input Tokens per Step: As-Is vs To-Be",
    "trackerDesc": "Bars show ADK prompt tokens plus BQCA input tokens. Baseline rows were measured in the pre-run, with BQCA tokens taken from the Cloud Trace spans of that run. When you run a step, its row switches to your run: ADK tokens are measured and BQCA tokens use the Cloud Trace median per data agent.",
    "trackerLiveTag": "LIVE RUN",
    "trackerBaseTag": "Baseline · measured",
    "layerLabels": {
        "S1": "Router + Scoped Data Agents",
        "S2": "3-Turn Message Window",
        "S3": "Peer Switch & Parallel Calls",
        "S4": "Bounded ADK History",
        "S5": "Session State & Memory",
    },
    "layerShort": {
        "S1": "Schema scoping",
        "S2": "Follow-up context",
        "S3": "Domain switch",
        "S4": "8-turn session",
        "S5": "New session recall",
    },
    "wbBadge": "Interactive Full Live Dual A/B Workbench",
    "wbTitle": "Test Custom Evaluator Prompt Live on GCP",
    "wbSubtitle": "Runs your prompt on both pipelines at once on Google Cloud. As-Is is a plain ADK agent using the built-in data agent tools on one data agent bound to all 32 tables. To-Be is the Root Router with six domain Sub-Agents, each with a data agent bound to 3 to 13 tables, and a fallback Sub-Agent on the warehouse-wide data agent.",
    "wbSchemaSummary": "View Available Dataset Schema & Business KPIs",
    "wbSchemaBodyHtml": "<strong>Dataset:</strong> <span class='mono'>cymbal_enterprise_dw</span>, 32 tables with table and column descriptions: thelook e-commerce (<span class='mono'>users, events, orders, order_items, products, inventory_items, distribution_centers</span>) and TPC-DS retail (<span class='mono'>store_sales, web_sales, catalog_sales, returns, inventory, item, customer, promotion</span> and more).<br/><strong>Scenario data:</strong> VIP customer (<span class='mono'>&gt;= $500</span> or <span class='mono'>&gt;= 5 orders</span>), channels (<span class='mono'>Search, Organic, Email, Display</span>), brands (<span class='mono'>Nordic Luxe, TheLook Atelier</span>), distribution centers (<span class='mono'>Memphis TN, Chicago IL</span>). The online shop tables (thelook) hold the seeded scenario data; the retail channel tables (TPC-DS: store, catalog, web) hold fixed data from 1998 to 2003. The To-Be domain data agents cover 31 tables and the fallback reaches all 32.",
    "wbPresetLabel": "Quick Evaluator Prompt Variations (Click to Load or Type Any Question Below):",
    "wbPlaceholder": "Enter any analytical question to execute live against both As-Is and To-Be pipelines...",
    "wbBtnRunDual": "Run Full Live Dual A/B on GCP ({CODE}: As-Is vs To-Be)",
    "wbRunningDual": "Streaming Parallel As-Is & To-Be on GCP ({CODE})...",
    "wbBtnAppendTurn": "+ Run this prompt as the next turn of the live S4 session",
    "wbBtnNextStep": "Next Stage ({NEXT}) →",
    "wbBtnReset": "Reset Live Session & Tracker",
    "wbSseHeader": "Live GCP Parallel SSE Execution Stream",
    "lang": "en",
    "refTitle": "Reference values for this preset question",
    "refSqlSummary": "Show the reference SQL",
    "refError": "Reference query failed",
    "refRowsCapped": "First {N} of {T} rows.",
    "refLiveNote": "Hand-written query, run on BigQuery during this run at (UTC)",
    "refSnapshotNote": "Hand-written query, run on BigQuery after the baseline run, at (UTC)",
    "refDisclaimer": "It is one reading of the question, built from the glossary definitions, and neither answer is graded against it automatically. Compare the two answers with these rows yourself. Figures over rolling date windows change as time passes, so a snapshot can differ slightly from an earlier run.",
    "flowTitle": "Live execution flow",
    "flowDesc": "Each ADK event of your run (agent, tool call, tool response) lights the matching element as it arrives, for both pipelines at once.",
    "flowIdle": "Run a step to see the path.",
    "flowReplay": "Replay recorded path",
    "flowLegendActive": "Running now",
    "flowLegendDone": "Used in this turn",
    "flowLegendIdle": "Not used",
    "flowNote": "Each step stays on screen for at least 0.35 s, so the display can trail the run slightly. Steps inside a BQCA chat call (SQL generation, BigQuery execution) are not streamed: the data agent and BigQuery stay lit for the whole call. In As-Is, list_accessible_data_agents and get_data_agent_info are built-in discovery tools registered by DataAgentToolset; analytical prompts call ask_data_agent directly (which runs an internal metadata lookup per call), so those two tool boxes remain idle unless a prompt asks to list or inspect agents. Session state and callbacks emit no events and are not shown. A replay uses the recorded order, not the recorded timing.",
    "flowStepStart": "Prompt received:",
    "flowNotOnDiagram": "(not on the diagram)",
    "flowReturned": "result returned",
    "flowFanCalls": "{N} BQCA chat calls in parallel",
    "flowFinal": "final answer",
    "flowDone": "Turn finished in",
    "flowNoRootHop": "turn resumed at this sub-agent, no Root Router call",
    "wbLiveCardBadge": "Live Dual A/B Execution Result",
    "wbExecutedPromptLabel": "Custom Prompt Executed",
    "wbLiveS4TableTitle": "Measured ADK prompt tokens per turn in this live session",
    "refBaselineHeading": "Measured Pre-Run Baseline",
    "wbTraceTitleMeasured": "BQCA tier: measured from the Cloud Trace spans of this run",
    "wbTraceNoteMeasured": "BQCA writes its internal LLM calls to Cloud Trace. These figures sum the token usage of the chat calls made in this run. Cost uses published rates with 0.1x on cached spans.",
    "baselineCardBadge": "Measured baseline run",
    "fanoutHeading": "Measured baseline: one question across three domains",
    "storeHeading": "Measured baseline: single-domain question on the retail store channel",
    "crossHeading": "Measured baseline: one result across three retail channels (warehouse-wide fallback)",
    "trackerAdkOnly": "ADK only",
    "trackerAvgTag": "8-turn average",
    "chartNoData": "Not enough measured turns to draw this chart.",
    "wbMetricAdk": "ADK prompt tokens, measured (To-Be vs As-Is)",
    "wbMetricCalls": "BQCA chat calls, measured (To-Be vs As-Is)",
    "wbMetricLatency": "Latency, measured (To-Be vs As-Is)",
    "wbMetricLlmCalls": "ADK LLM calls, measured (To-Be vs As-Is)",
    "wbBarTitle": "ADK-tier prompt tokens for this run (Vertex AI usage_metadata)",
    "wbTraceTitle": "BQCA tier: Cloud Trace uncached-turn medians, not measured for this run",
    "wbTraceNote": "The chat API returns no token usage. These figures use the Cloud Trace median of uncached chat turns (cache_read = 0) for each data agent called, so warm and cold turns are compared on the same basis. Baseline rows instead sum the actual Cloud Trace spans of that pre-run (which can include cached passes). Cost uses published rates with 0.1x on cached spans. Calibration time (UTC):",
    "wbTraceUnavailable": "No Cloud Trace calibration exists for one of the data agents called, so BQCA-tier tokens are not shown.",
    "wbPrereqNote": "Turn 1 ran first because this session had no earlier turn:",
    "wbErrorLabel": "Error",
    "wbMsgsPerCall": "messages per BQCA call",
    "wbToolResp": "tool response returned to the root LLM",
    "wbStateTitle": "New session state after this turn:",
    "wbS4Hint": "The first S4 run executes three real warm-up turns on both pipelines before your prompt and takes one to two minutes.",
    "wbPresets": {
        "S1": [
            {"label": "Customer: 30-Day VIP Revenue & AOV by Channel", "prompt": "Show VIP customer count, total gross revenue, and average order value (AOV) by acquisition traffic source over the last 30 days."},
            {"label": "Product: Outerwear Brand Margin, Return Rate & Profit", "prompt": "For Women's Outerwear & Coats (order_id >= 9900000), compare gross margin % (from product retail_price and cost), return and cancellation rate %, and realized gross profit by brand."},
            {"label": "Supply Chain: Recent Orders Delivery Lead Time & Unsold Cost by DC", "prompt": "Compare average delivery lead time in days and unsold inventory holding cost ($) across distribution centers for recent orders (order_id >= 9900000)."},
            {"label": "Store Channel: Net Sales & Net Profit by Year", "prompt": "For the retail store channel, show net sales and net profit by year."},
            {"label": "Catalog Channel: Net Sales & Net Profit by Year", "prompt": "For the retail catalog channel, show net sales and net profit by year."},
        ],
        "S2": [
            {"label": "Customer Follow-Up 1 (after S1 #1): Join 14-Day Cart Abandonment", "prompt": "Keep those exact 30-day VIP-only columns from the previous result (VIP customer count, VIP gross revenue, and VIP AOV, all restricted to VIP customers only) and join our 14-day cart session count and cart abandonment rate (%) for each traffic_source."},
            {"label": "Customer Follow-Up 2 (after S1 #1): Top 3 Channels by VIP AOV & Share", "prompt": "From those exact acquisition channels in our previous 30-day VIP query, rank the top 3 channels by VIP AOV (VIP customers only) and show each channel's share of total 30-day VIP customers (%)."},
            {"label": "Customer Follow-Up 3 (after S1 #1): Add 90-Day Dormant Customers", "prompt": "Using the same traffic_source breakdown from our previous 30-day VIP result, add the count of dormant customers with zero orders in the last 90 days."},
            {"label": "Product Follow-Up 4 (after S1 #2): Brand Retail vs Sale Price & Discount %", "prompt": "From those exact Women's Outerwear & Coats brands in our previous query (order_id >= 9900000), compare average unit retail_price, average actual sale_price, and average discount rate (%) by brand."},
            {"label": "Store Follow-Up 5 (after S1 #4): Net Sales & Store Return Amount by Year", "prompt": "For the retail store channel from our previous query, show net sales and total store return amount (sr_return_amt) by year."},
        ],
        "S3": [
            {"label": "Root 3-Domain Fan-Out (Customer + Product + Supply)", "prompt": "Why is Women's Outerwear & Coats realized profit dropping despite strong VIP sales? Run a parallel cross-domain analysis across: (1) all-category last 30-day VIP orders & gross demand where order_id >= 9900000 (without product category filter), (2) Women's 'Outerwear & Coats' unit margin %, return rate %, and realized profit by brand (order_id >= 9900000), and (3) recent Women's Outerwear average delivery lead time in days and unsold inventory holding cost across all Women's Outerwear by distribution center (order_id >= 9900000 for delivery lead time)."},
            {"label": "Peer Switch (Path B): Pivot Directly to Supply Chain DC", "prompt": "Now pivot to Supply Chain: compare average delivery lead time in days and unsold inventory holding cost ($) across all distribution centers."},
            {"label": "Root 2-Domain Fan-Out (Product Returns vs Supply DC Lead Time)", "prompt": "Run a parallel cross-domain check comparing Women's Outerwear return rate % by brand (order_id >= 9900000) alongside average delivery lead time by distribution center (order_id >= 9900000)."},
            {"label": "Warehouse Fallback: Three Retail Channels in One Result", "prompt": "Compare net profit by year across the retail store, catalog and web channels side by side in one table."},
            {"label": "Web Channel: Sales, Net Profit & Return Amount by Web Site", "prompt": "For the retail web channel, show net sales, net profit and return amount by web site name."},
        ],
        "S4": [
            {"label": "Supply Chain (Turn 5): DC Outerwear Lead Time & Unsold Cost", "prompt": "Compare average delivery lead time in days and unsold inventory holding cost ($) by distribution center for Women's Outerwear (order_id >= 9900000)."},
            {"label": "Customer (Turn 5): 30-Day VIP Revenue & Customer Count", "prompt": "Show VIP customer count and total gross revenue by traffic_source over the last 30 days."},
            {"label": "Product (Turn 5): Nordic Luxe vs TheLook Atelier Return & Profit", "prompt": "Compare return and cancellation rate % and realized gross profit ($) between Nordic Luxe and TheLook Atelier (order_id >= 9900000)."},
            {"label": "Catalog Channel (Turn 5): Net Profit by Call Center & Ship Mode", "prompt": "For the retail catalog channel, show net profit by call center name and ship mode type."},
            {"label": "Store Channel (Turn 5): Top 5 Return Reasons by Return Amount", "prompt": "For the retail store channel, rank the top 5 return reasons by total return amount (sr_return_amt) and return item count."},
        ],
        "S5": [
            {"label": "Memory Recall 1: Summarize Root Cause (0 BQCA Scan)", "prompt": "Without running any BigQuery SQL, inspect my rehydrated profile and long-term memory, summarize the pinned Nordic Luxe and Memphis TN DC #1 root-cause anomaly, and give 2 concrete remediation steps."},
            {"label": "Memory Recall 2: Preferred KPIs & Executive Action Plan", "prompt": "Based strictly on my saved analyst profile, preferred KPIs, and long-term memory from Session A, draft a 3-bullet executive action plan without querying BigQuery."},
            {"label": "Memory Recall 3: Audit 4-Scope State & Pinned Insights", "prompt": "Inspect my current session and memory status without running SQL, and list my rehydrated analyst role, preferred KPIs, and pinned cross-session insights."},
            {"label": "Memory Recall 4: Weekly Monitoring Thresholds from Preferred KPIs", "prompt": "Without querying BigQuery, review my saved preferred KPIs from long-term memory and list the top 3 alert thresholds we should monitor weekly."},
            {"label": "Memory Recall 5: Exact Metrics Recall (Nordic Luxe & Memphis DC #1)", "prompt": "Without running any SQL, recall the exact return rate (%) for Nordic Luxe and the delivery lead time (days) for Memphis TN DC #1 from our earlier session findings."},
        ],
    },
}


UI_KO = {
    "deck": {
        "fullPageBtn": "전체 펼쳐보기",
        "slideModeBtn": "Slide 보기",
        "prevStageBtn": "← 이전 Stage",
        "nextStageBtn": "다음 Stage →",
        "resetStageBtn": "Session 초기화",
        "whyStageSummary": "이 Stage의 검증 배경 보기: As-Is 문제점 vs To-Be 해결 원리",
        "sqlDetailsSummary": "생성된 SQL 및 세부 호출 Telemetry 보기",
        "flowNoteSummary": "실행 흐름 Diagram 표시 기준 안내",
        "pendingResultTitle": "Google Cloud 실시간 Dual A/B 병렬 실행 중 ({CODE})...",
        "pendingResultSub": "Vertex AI와 BigQuery에서 As-Is와 To-Be를 동시에 실행하고 있습니다. 완료 즉시 아래에 결과 Card가 표시됩니다.",
    },
    "heroKpis": {
        "k1Label": "S1 · Turn당 BQCA Input Token",
        "k1Sub": "To-Be vs As-Is, Cloud Trace 기준.",
        "k2Label": "S1 · Input Token 합계 (ADK + BQCA)",
        "k2Sub": "같은 질문에 대한 To-Be vs As-Is.",
        "k3Label": "S4 · Turn당 평균 Input Token 합계",
        "k3Sub": "Turn당 비용:",
        "k4Label": "S5 · 신규 Session 기억 복원",
        "k4Unit": "BQCA 호출",
        "k4Sub": "To-Be가 Memory로 답한 시간:",
    },
    "figures": {
        "fig1": {
            "src": "./diagrams/fig1_3tier_system_architecture.svg",
            "title": "Fig 1. End-to-End 3-Tier Enterprise System Architecture",
            "caption": "Tier 1 (ADK Root Orchestrator 및 4-Scope State/Memory) → Tier 2 (Domain별 Data Agent 6개 + Warehouse 전체 Fallback) → Tier 3 (32-Table BigQuery Warehouse 및 Domain 용어집).",
        },
        "fig2": {
            "src": "./diagrams/fig2_state_architectures_comparison.svg",
            "title": "Fig 2. One-Shot Stateless vs 관리형 ConversationReference vs 제안 Hybrid 비교",
            "caption": "ADK 기본 Toolset(단발성 1-Message 호출), 단일 DataAgent 종속형 ConversationReference, 그리고 Stateless Chat API 위 ADK 3-Turn Sliding Window의 구조적 차이를 대조합니다.",
        },
        "fig3": {
            "src": "./diagrams/fig3_routing_paths_abc.svg",
            "title": "Fig 3. Root-to-SubAgent 3-Way Hybrid Routing (Path A, B, C)",
            "caption": "Path A: 단일 Domain transfer_to_agent | Path B: Sub-Agent 간 직접 Peer 전환(Root 생략) | Path C: ThreadPoolExecutor 동시 병렬 Fan-out.",
        },
        "fig4": {
            "src": "./diagrams/fig4_token_diet_4scope_lifecycle.svg",
            "title": "Fig 4. ADK 4-Scope State 수명주기 및 2-Tier Token Diet 구조",
            "caption": "Turn Scope (temp) 즉시 소거, before_model_callback 3-Turn 이력 압축, 3-Turn Window BQCA Window, MemoryService 우회가 결합되어 전 구간 Token 상한선을 고정합니다.",
        },
    },
    "shortTitles": {
        "S1": "S1 · Routing과 Schema 분리",
        "S2": "S2 · 후속 질문 문맥",
        "S3": "S3 · Domain 전환과 Fan-out",
        "S4": "S4 · 8-Turn Token 추이",
        "S5": "S5 · 신규 Session 기억 복원",
    },
    "scenarioBadge": "As-Is vs To-Be 실측 대조",
    "challengeLabel": "고객 As-Is 문제상황 (Bottleneck)",
    "mechanismLabel": "제안 To-Be Best Practice 해결 구조",
    "btnRunDisabled": "Cloud Run 배포 URL에서 실시간 재실행 가능",
    "callingEndpoint": "Vertex AI ADK + geminidataanalytics.googleapis.com/v1 실시간 호출 중",
    "liveConnected": "실시간 GCP 연결됨 ({PROJ})",
    "tcoPctTemplate": "To-Be의 연간 비용, As-Is 대비 {PCT}",
    "trackerEyebrow": "S1 ~ S5 Tracker · Input Token",
    "trackerLiveCountLabel": "단계 실시간 실행",
    "trackerTitle": "단계별 Input Token 합계: As-Is vs To-Be",
    "trackerDesc": "막대는 ADK Prompt Token과 BQCA Input Token의 합입니다. 기준치 행은 사전 실행에서 측정했고, BQCA Token은 그 실행의 Cloud Trace Span에서 읽었습니다. 단계를 직접 실행하면 그 행이 실행 결과로 바뀌며, 이때 ADK Token은 실측이고 BQCA Token은 Data Agent별 Cloud Trace 중앙값입니다.",
    "trackerLiveTag": "실시간 실행",
    "trackerBaseTag": "기준치 · 실측",
    "layerLabels": {
        "S1": "Router + Domain별 Data Agent",
        "S2": "3-Turn Message Window",
        "S3": "Peer 전환과 병렬 호출",
        "S4": "ADK 이력 제한",
        "S5": "Session State와 Memory",
    },
    "layerShort": {
        "S1": "Schema 분리",
        "S2": "후속 질문 문맥",
        "S3": "Domain 전환",
        "S4": "8-Turn Session",
        "S5": "신규 Session 복원",
    },
    "wbBadge": "심사자 직접 입력 · Full Live Dual A/B Workbench",
    "wbTitle": "커스텀 Prompt 실시간 GCP 병렬 비교 실행",
    "wbSubtitle": "입력한 질문을 두 구성에서 동시에 실행합니다. As-Is는 32개 Table 전체가 연결된 Data Agent 하나에 ADK 내장 data agent Tool을 그대로 쓰는 Agent입니다. To-Be는 Root Router와 Domain별 Sub-Agent 6개이고 각 Data Agent에는 Table 3~13개가 연결됩니다. 여러 Domain을 한 결과로 묶는 질문은 Warehouse 전체 Data Agent를 쓰는 Fallback Sub-Agent가 처리합니다.",
    "wbSchemaSummary": "질문 가능한 Dataset Table 및 핵심 KPI Guide 펼치기",
    "wbSchemaBodyHtml": "<strong>대상 Dataset:</strong> <span class='mono'>cymbal_enterprise_dw</span>, Table과 Column 설명이 붙은 32개 Table입니다. thelook e-commerce(<span class='mono'>users, events, orders, order_items, products, inventory_items, distribution_centers</span>)와 TPC-DS Retail Table(<span class='mono'>store_sales, web_sales, catalog_sales, returns, inventory, item, customer, promotion</span> 등)로 구성됩니다.<br/><strong>Scenario Data:</strong> VIP 고객(<span class='mono'>$500 이상</span> 또는 <span class='mono'>5회 이상 주문</span>), 유입 경로(<span class='mono'>Search, Organic, Email, Display</span>), Brand(<span class='mono'>Nordic Luxe, TheLook Atelier</span>), 물류센터(<span class='mono'>Memphis TN, Chicago IL</span>). Online Shop Table(thelook)에는 Scenario용 Seed Data가 있고, Retail Channel Table(TPC-DS: Store, Catalog, Web)에는 1998~2003년 고정 Data가 있습니다. To-Be Domain Data Agent는 31개 Table을 다루고 Fallback은 32개 전부에 닿습니다.",
    "wbPresetLabel": "단계별 추천 실험 Prompt (클릭하여 불러오거나 아래 입력창에 자유롭게 수정·입력하세요):",
    "wbPlaceholder": "검증하고 싶은 분석 질문을 영문 또는 한국어로 자유롭게 입력하세요...",
    "wbBtnRunDual": "GCP 실시간 Dual A/B 병렬 실행 ({CODE}: As-Is vs To-Be 동시 비교)",
    "wbRunningDual": "GCP에서 {CODE} As-Is 및 To-Be 동시 병렬 실행 및 계측 중...",
    "wbBtnAppendTurn": "+ 이 질문을 현재 S4 Session의 다음 Turn으로 실행",
    "wbBtnNextStep": "다음 Stage ({NEXT})로 이동 →",
    "wbBtnReset": "실시간 Session 및 그래프 초기화",
    "wbSseHeader": "실시간 GCP Dual A/B 병렬 SSE 실행 타임라인",
    "lang": "ko",
    "refTitle": "이 Preset 질문의 기준 값",
    "refSqlSummary": "기준 SQL 보기",
    "refError": "기준 Query 실행 실패",
    "refRowsCapped": "전체 {T}행 중 처음 {N}행.",
    "refLiveNote": "직접 작성한 Query를 이번 실행 중 BigQuery에서 실행한 결과입니다. 실행 시각(UTC):",
    "refSnapshotNote": "직접 작성한 Query를 기준치 실행 이후 BigQuery에서 실행한 결과입니다. 실행 시각(UTC):",
    "refDisclaimer": "Glossary 정의를 따른 한 가지 해석이며, 두 답변을 이 값과 자동으로 채점하지 않습니다. 두 답변을 아래 행과 직접 비교해 주세요. 기간이 현재 시각 기준인 수치는 시간이 지나면 달라지므로, 기준 값이 앞선 실행 결과와 조금 다를 수 있습니다.",
    "flowTitle": "실시간 실행 흐름",
    "flowDesc": "실행 중 발생하는 ADK Event(Agent, Tool 호출, Tool 응답)가 도착하는 순서대로 해당 요소를 켭니다. 두 Pipeline을 동시에 표시합니다.",
    "flowIdle": "단계를 실행하면 경로가 표시됩니다.",
    "flowReplay": "기록된 경로 다시 보기",
    "flowLegendActive": "현재 실행 중",
    "flowLegendDone": "이번 Turn에서 사용됨",
    "flowLegendIdle": "사용 안 됨",
    "flowNote": "각 단계는 최소 0.35초 동안 표시되므로 화면이 실제 실행보다 조금 늦을 수 있습니다. BQCA Chat 호출 내부 단계(SQL 생성, BigQuery 실행)는 Stream되지 않으므로 호출이 끝날 때까지 Data Agent와 BigQuery가 켜진 상태로 유지됩니다. As-Is 가운데 열의 list_accessible_data_agents와 get_data_agent_info는 DataAgentToolset이 함께 등록하는 내장 조회용 Tool이며, 일반 Data 질문에서는 대상 Data Agent 경로가 지정되어 있어 ask_data_agent만 호출되어 점등됩니다(내부에서는 매번 Metadata 조회가 함께 실행됨). Session State와 Callback은 Event를 내지 않으므로 표시하지 않습니다. 다시 보기는 기록된 순서를 따르며 실제 소요 시간은 반영하지 않습니다.",
    "flowStepStart": "Prompt 수신:",
    "flowNotOnDiagram": "(Diagram에 없는 항목)",
    "flowReturned": "결과 반환",
    "flowFanCalls": "BQCA Chat 호출 {N}건 병렬 실행",
    "flowFinal": "최종 답변",
    "flowDone": "Turn 완료, 소요 시간",
    "flowNoRootHop": "이 Sub-Agent에서 Turn 재개, Root Router 호출 없음",
    "wbLiveCardBadge": "심사자 입력 실시간 Dual A/B 실행 결과",
    "wbExecutedPromptLabel": "실행된 입력 Prompt",
    "wbLiveS4TableTitle": "이번 실시간 Session의 Turn별 ADK Prompt Token 실측치",
    "refBaselineHeading": "사전 실행 실측 기준치",
    "wbTraceTitleMeasured": "BQCA 계층: 이 실행의 Cloud Trace Span에서 측정",
    "wbTraceNoteMeasured": "BQCA는 내부 LLM 호출을 Cloud Trace에 기록합니다. 이 실행에서 발생한 Chat 호출의 Token 사용량을 합산했고, 비용은 공시 단가(Cache 구간 0.1x 할인) 기준입니다.",
    "baselineCardBadge": "실측 기준 실행",
    "fanoutHeading": "실측 기준치: 세 Domain에 걸친 질문",
    "storeHeading": "실측 기준치: Retail Store Channel 단일 Domain 질문",
    "crossHeading": "실측 기준치: 세 Retail Channel을 한 결과로 묶는 질문 (Warehouse 전체 Fallback)",
    "trackerAdkOnly": "ADK만",
    "trackerAvgTag": "8-Turn 평균",
    "chartNoData": "Chart를 그릴 만큼 측정된 Turn이 없습니다.",
    "wbMetricAdk": "ADK Prompt Token 실측 (To-Be vs As-Is)",
    "wbMetricCalls": "BQCA Chat 호출 수 실측 (To-Be vs As-Is)",
    "wbMetricLatency": "Latency 실측 (To-Be vs As-Is)",
    "wbMetricLlmCalls": "ADK LLM 호출 수 실측 (To-Be vs As-Is)",
    "wbBarTitle": "이번 실행의 ADK 계층 Prompt Token (Vertex AI usage_metadata)",
    "wbTraceTitle": "BQCA 계층: Cloud Trace Uncached Turn 중앙값이며 이번 실행의 측정값이 아님",
    "wbTraceNote": "Chat API는 Token 사용량을 반환하지 않습니다. 호출된 Data Agent별로 Cloud Trace에서 Uncached Chat Turn(cache_read = 0)의 중앙값을 사용해 동일 조건에서 비교합니다. 반면 기준치 행은 사전 실행 한 번의 실제 Span을 그대로 합산한 값(Cache 재조회 포함 가능)이라 차이가 날 수 있습니다. 비용은 공시 단가(Cache 구간 0.1x 할인) 기준입니다. 측정 시각(UTC):",
    "wbTraceUnavailable": "호출된 Data Agent 중 Cloud Trace 측정값이 없는 것이 있어 BQCA 계층 Token은 표시하지 않습니다.",
    "wbPrereqNote": "이 Session에 선행 Turn이 없어 Turn 1을 먼저 실행했습니다:",
    "wbErrorLabel": "오류",
    "wbMsgsPerCall": "BQCA 호출당 Message 수",
    "wbToolResp": "Root LLM에 반환된 Tool 응답",
    "wbStateTitle": "이번 Turn 이후 신규 Session State:",
    "wbS4Hint": "S4 첫 실행은 입력한 질문 앞에 실제 Turn 3개를 두 구성 모두에서 먼저 실행하므로 1~2분이 걸립니다.",
    "wbPresets": {
        "S1": [
            {"label": "Customer: 최근 30일 유입 경로별 VIP 고객수·매출·AOV", "prompt": "Show VIP customer count, total gross revenue, and average order value (AOV) by acquisition traffic source over the last 30 days."},
            {"label": "Product: 여성 아우터 Brand별 Margin·반품률·실현 이익", "prompt": "For Women's Outerwear & Coats (order_id >= 9900000), compare gross margin % (from product retail_price and cost), return and cancellation rate %, and realized gross profit by brand."},
            {"label": "Supply Chain: 최근 주문 물류센터별 배송 소요일·미판매 원가", "prompt": "Compare average delivery lead time in days and unsold inventory holding cost ($) across distribution centers for recent orders (order_id >= 9900000)."},
            {"label": "Store Channel: 연도별 Net Sales와 Net Profit", "prompt": "For the retail store channel, show net sales and net profit by year."},
            {"label": "Catalog Channel: 연도별 Net Sales와 Net Profit", "prompt": "For the retail catalog channel, show net sales and net profit by year."},
        ],
        "S2": [
            {"label": "Customer 후속 1 (S1 #1 이후): 14일 장바구니 이탈률 결합", "prompt": "Keep those exact 30-day VIP-only columns from the previous result (VIP customer count, VIP gross revenue, and VIP AOV, all restricted to VIP customers only) and join our 14-day cart session count and cart abandonment rate (%) for each traffic_source."},
            {"label": "Customer 후속 2 (S1 #1 이후): VIP AOV 상위 3개 채널 및 점유율", "prompt": "From those exact acquisition channels in our previous 30-day VIP query, rank the top 3 channels by VIP AOV (VIP customers only) and show each channel's share of total 30-day VIP customers (%)."},
            {"label": "Customer 후속 3 (S1 #1 이후): 90일 휴면 고객 수 추가 결합", "prompt": "Using the same traffic_source breakdown from our previous 30-day VIP result, add the count of dormant customers with zero orders in the last 90 days."},
            {"label": "Product 후속 4 (S1 #2 이후): Brand별 정가·실판매가·할인율(%)", "prompt": "From those exact Women's Outerwear & Coats brands in our previous query (order_id >= 9900000), compare average unit retail_price, average actual sale_price, and average discount rate (%) by brand."},
            {"label": "Store 후속 5 (S1 #4 이후): 연도별 Net Sales 및 반품액 비교", "prompt": "For the retail store channel from our previous query, show net sales and total store return amount (sr_return_amt) by year."},
        ],
        "S3": [
            {"label": "Root 3-Domain 병렬 Fan-Out (Customer+Product+Supply)", "prompt": "Why is Women's Outerwear & Coats realized profit dropping despite strong VIP sales? Run a parallel cross-domain analysis across: (1) all-category last 30-day VIP orders & gross demand where order_id >= 9900000 (without product category filter), (2) Women's 'Outerwear & Coats' unit margin %, return rate %, and realized profit by brand (order_id >= 9900000), and (3) recent Women's Outerwear average delivery lead time in days and unsold inventory holding cost across all Women's Outerwear by distribution center (order_id >= 9900000 for delivery lead time)."},
            {"label": "Peer 직접 전환 (Path B): Supply Chain 전체 DC로 전환", "prompt": "Now pivot to Supply Chain: compare average delivery lead time in days and unsold inventory holding cost ($) across all distribution centers."},
            {"label": "Root 2-Domain 병렬 비교 (Product 반품률 vs Supply DC)", "prompt": "Run a parallel cross-domain check comparing Women's Outerwear return rate % by brand (order_id >= 9900000) alongside average delivery lead time by distribution center (order_id >= 9900000)."},
            {"label": "Warehouse Fallback: 3개 Retail Channel 한 번에 비교", "prompt": "Compare net profit by year across the retail store, catalog and web channels side by side in one table."},
            {"label": "Web Channel: Web Site별 매출·이익·반품액", "prompt": "For the retail web channel, show net sales, net profit and return amount by web site name."},
        ],
        "S4": [
            {"label": "Supply Chain (Turn 5): 물류센터별 배송 소요일·미판매 재고", "prompt": "Compare average delivery lead time in days and unsold inventory holding cost ($) by distribution center for Women's Outerwear (order_id >= 9900000)."},
            {"label": "Customer (Turn 5): 최근 30일 유입 경로별 VIP 고객 수·매출", "prompt": "Show VIP customer count and total gross revenue by traffic_source over the last 30 days."},
            {"label": "Product (Turn 5): Nordic Luxe vs TheLook Atelier 반품률·이익", "prompt": "Compare return and cancellation rate % and realized gross profit ($) between Nordic Luxe and TheLook Atelier (order_id >= 9900000)."},
            {"label": "Catalog Channel (Turn 5): Call Center·Ship Mode별 Net Profit", "prompt": "For the retail catalog channel, show net profit by call center name and ship mode type."},
            {"label": "Store Channel (Turn 5): 반품 사유(Reason)별 반품액 Top 5", "prompt": "For the retail store channel, rank the top 5 return reasons by total return amount (sr_return_amt) and return item count."},
        ],
        "S5": [
            {"label": "Memory 복원 1: Root Cause 요약 (0 BQCA)", "prompt": "Without running any BigQuery SQL, inspect my rehydrated profile and long-term memory, summarize the pinned Nordic Luxe and Memphis TN DC #1 root-cause anomaly, and give 2 concrete remediation steps."},
            {"label": "Memory 복원 2: 선호 KPI 기반 실행 계획 수립", "prompt": "Based strictly on my saved analyst profile, preferred KPIs, and long-term memory from Session A, draft a 3-bullet executive action plan without querying BigQuery."},
            {"label": "Memory 복원 3: 4-Scope State 및 고정 인사이트 감사", "prompt": "Inspect my current session and memory status without running SQL, and list my rehydrated analyst role, preferred KPIs, and pinned cross-session insights."},
            {"label": "Memory 복원 4: 저장된 KPI 기반 주간 경보 임계치 요약", "prompt": "Without querying BigQuery, review my saved preferred KPIs from long-term memory and list the top 3 alert thresholds we should monitor weekly."},
            {"label": "Memory 복원 5: 직전 세션 핵심 수치 정확 회상", "prompt": "Without running any SQL, recall the exact return rate (%) for Nordic Luxe and the delivery lead time (days) for Memphis TN DC #1 from our earlier session findings."},
        ],
    },
}


KO_SCENARIO_OVERRIDES = {
    "S1": {
        "track": "Routing과 Schema 분리",
        "title": "통합 Data Agent 하나 vs Router와 Domain별 Data Agent",
        "challenge": "As-Is Agent는 모든 질문을 Warehouse 전체(설명이 붙은 32개 Table)와 모든 Domain 용어집이 연결된 Data Agent 하나로 보냅니다. BQCA는 내부 LLM 호출마다 그 Schema를 다시 읽습니다.",
        "architecture_mechanism": "Root Router가 질문을 Domain Sub-Agent 6개 중 하나로 넘깁니다. 각 Sub-Agent는 Table 3~13개와 자기 Domain 용어집만 연결된 Data Agent를 호출하므로 BQCA가 호출마다 읽는 Context가 작습니다. 한 Query로 Join해야 하는 Table은 같은 Data Agent에 둡니다.",
    },
    "S2": {
        "track": "Stateless Chat API에서의 Multi-Turn 문맥",
        "title": "후속 질문: 호출당 Message 1개 vs 3-Turn Message Window",
        "challenge": "ADK 내장 ask_data_agent Tool은 현재 질문만 BQCA에 보냅니다. 이전 결과를 가리키는 후속 질문에서는 Root LLM이 문맥을 직접 다시 써 주지 않으면 Data Agent가 이전 내용을 알 수 없습니다.",
        "architecture_mechanism": "Sub-Agent가 Domain별로 최근 3개 문답을 ADK Session State에 보관하고 새 질문과 함께 보냅니다. Server 측 대화 없이도 BQCA가 이전 Turn을 봅니다.",
    },
    "S3": {
        "track": "Domain 전환과 병렬 Fan-out",
        "title": "Session 도중 Domain 전환, 그리고 세 Domain 동시 질문",
        "challenge": "Data Agent가 하나면 Domain 전환도 같은 큰 Context에 던지는 또 하나의 질문일 뿐이고, 여러 Domain에 걸친 질문은 긴 호출 하나로 처리됩니다.",
        "architecture_mechanism": "Sub-Agent가 다른 Domain의 Sub-Agent로 직접 넘길 수 있습니다. 여러 Domain에 대한 별개 질문은 Root Router가 Domain별 Data Agent를 동시에 호출한 뒤 하나로 정리합니다. 한 결과에 여러 Domain의 Table이 필요한 질문은 Warehouse 전체 Data Agent를 쓰는 Fallback Sub-Agent로 보내며, 이때 BQCA Input은 As-Is와 비슷합니다.",
    },
    "S4": {
        "track": "긴 Session의 Token 증가",
        "title": "연속 8 Turn: ADK와 BQCA Input Token의 변화",
        "challenge": "As-Is Agent는 LLM 호출마다 ask_data_agent 원본 응답을 포함한 Session 전체를 재전송하므로, Turn이 늘수록 ADK Prompt가 커집니다.",
        "architecture_mechanism": "To-Be Agent는 최근 3개 User Turn만 Prompt에 유지하고, Data 호출 결과는 답변과 행 수를 제한한 Table만 보관하며, 단일 Domain Turn은 요약용 LLM 호출 없이 Tool 결과로 끝냅니다.",
    },
    "S5": {
        "track": "Session State와 Session 간 Memory",
        "title": "새 Session에서 이전 작업을 묻는 질문",
        "challenge": "As-Is Agent에는 Session 간 Memory가 없습니다. 새 Session에서는 이전 결과를 참조할 수 없어 분석을 다시 요청해야 합니다.",
        "architecture_mechanism": "To-Be Root Router는 사용자 Profile과 고정한 Insight를 User Scope State와 Memory Service에 보관하고, 기억을 묻는 질문에는 BQCA 호출 없이 답합니다.",
    },
}


def build_ko_benchmark_data(en_data: dict) -> dict:
    ko_data = copy.deepcopy(en_data)
    for sc in ko_data["scenarios"]:
        sc.update(KO_SCENARIO_OVERRIDES.get(sc["code"], {}))
    return ko_data


CALIBRATION_JSON = BENCHMARK_JSON.parent / "bqca_trace_token_calibration.json"


def build_disclosure_html(lang: str, data: dict) -> str:
    """States how the baseline numbers were produced and what the live workbench measures."""
    day = str(data.get("generated_at_utc", ""))[:10]
    env = data.get("environment", {})
    adk = env.get("adk_version", "")
    n_runs = _repeat_runs()["runs_measured"]
    if lang == "ko":
        body = (
            f"두 구성 모두 {day}에 Google Cloud에서 실제로 실행했습니다(<span class='mono'>google-adk {adk}</span>). "
            "ADK 계층 Token은 Vertex AI usage_metadata, BQCA 계층 Token은 각 실행에서 발생한 Chat 호출의 Cloud Trace Span에서 읽었고, 가정으로 계산한 값은 없습니다. "
            "Warehouse는 기업 규모 Schema를 재현한 합성 구성입니다. thelook 7개와 TPC-DS 25개, 모두 32개 Table에 규칙으로 생성한 Table·Column 설명을 붙였습니다. "
            "As-Is는 32개 Table 전체와 모든 Domain 용어집을 Data Agent 하나에 연결하고, To-Be는 Domain별 Data Agent 6개에 Table 3~13개씩 연결하고, 한 결과에 여러 Domain이 필요한 질문은 Warehouse 전체 Data Agent로 보냅니다. 개별 행의 Token 차이에는 BQCA Cache 상태가 섞이므로 비용과 함께 봐 주세요. "
            f"같은 Code로 이날 Scenario를 {n_runs}회 측정했습니다. Card에는 그중 Gemini 호출 대기가 분 단위로 길어진 구간이 없는 1회를 측정 후에 골라 표시했고, 개별 행의 Token 차이는 실행 간 20~30%p 달랐습니다(전체 실행: \u003cspan class='mono'\u003ebenchmarks/repeat_runs.json\u003c/span\u003e). "
            "실시간 Workbench 실행에서는 ADK 계층을 직접 측정하고, Chat API가 Token 사용량을 반환하지 않으므로 BQCA 계층은 Data Agent별 Cloud Trace 중앙값을 표시합니다."
        )
        return (
            "<details class='methodology-disclosure'>"
            f"<summary><strong>수치 산출 기준 요약 ({day}, {n_runs}회 반복 실측)</strong> — Vertex AI usage_metadata + Cloud Trace Span 직접 계측 · <span style='color:var(--blue);'>상세 전제 및 측정 방법 펼치기</span></summary>"
            f"<div class='meth-body'>{body}</div>"
            "</details>"
        )
    body = (
        f"Both pipelines ran on Google Cloud on {day} (<span class='mono'>google-adk {adk}</span>). "
        "ADK-tier tokens come from Vertex AI usage_metadata. BQCA-tier tokens come from the Cloud Trace spans of the chat calls made in each run. Nothing is modeled. "
        "The warehouse is a synthetic reproduction of an enterprise-scale schema: 32 tables (thelook 7 and TPC-DS 25) with table and column descriptions generated by rule. "
        "As-Is binds all 32 tables and every domain glossary to one data agent. To-Be binds 3 to 13 tables to each of six domain data agents and sends questions that need several domains in one result to the warehouse-wide data agent. Token deltas of single rows mix cached and uncached BQCA turns, so read them with the cost. "
        f"The scenarios were measured {n_runs} times that day with the same code. The cards show one run, picked afterwards because it had no wait of several minutes on a Gemini call; single-row token deltas differed by 20 to 30 points between the runs (all runs: \u003cspan class='mono'\u003ebenchmarks/repeat_runs.json\u003c/span\u003e). "
        "Live workbench runs measure the ADK tier directly and show the Cloud Trace median per data agent for the BQCA tier, because the chat API returns no token usage."
    )
    return (
        "<details class='methodology-disclosure'>"
        f"<summary><strong>Measurement Methodology ({day}, {n_runs} repeat GCP runs)</strong> — Measured from Vertex AI usage_metadata &amp; Cloud Trace spans · <span style='color:var(--blue);'>Click to expand full notes</span></summary>"
        f"<div class='meth-body'>{body}</div>"
        "</details>"
    )


CALIBRATION_FILE = REPO_ROOT / "benchmarks" / "bqca_trace_token_calibration.json"
ANSWER_CHECK_FILE = REPO_ROOT / "benchmarks" / "answer_check_results.json"
REPEAT_RUNS_FILE = REPO_ROOT / "benchmarks" / "repeat_runs.json"


def _repeat_runs() -> dict:
    """The three runs measured with the same code; the benchmark file holds the one marked `_shown`."""
    return json.loads(REPEAT_RUNS_FILE.read_text(encoding="utf-8"))


def _repeat_range(label: str, ko: bool) -> str:
    """Token and cost delta ranges of one row over all measured runs, e.g. `-51.8% to -28.9% / -59.8% to -36.8%`."""
    rows = [r["rows"][label] for r in _repeat_runs()["runs"]]
    sep = "~" if ko else " to "
    span = lambda k: f"{min(x[k] for x in rows):+.1f}%{sep}{max(x[k] for x in rows):+.1f}%"
    return f"{span('total_input_delta_pct')} / {span('cost_delta_pct')}"
_SHOP_AGENTS = ("cymbal_customer_marketing_ca", "cymbal_product_profitability_ca", "cymbal_supply_chain_ca")
_RETAIL_AGENTS = ("cymbal_store_channel_ca", "cymbal_catalog_channel_ca", "cymbal_web_channel_ca")
_MONO_AGENT = "cymbal_enterprise_monolithic_ca"
_CHECK_LABELS = {
    "s1_vip_by_source": ("online shop S1", "Online Shop S1"),
    "s1_store_by_year": ("retail store S1", "Retail Store S1"),
    "s2_follow_up_cart": ("follow-up S2", "후속 질문 S2"),
    "s3_switch_supply_chain": ("domain switch S3", "Domain 전환 S3"),
    "s3_three_domains": ("three domains S3", "3-Domain S3"),
    "s3_cross_channel_fallback": ("cross-channel S3", "Channel 비교 S3"),
    "s4_dc_outerwear": ("S4 preset", "S4 Preset"),
}



def build_onepager_html(lang: str, data: dict) -> str:
    """Slide 1: Cover Title + Brief Plain-Language Summary + Clickable 7-Slide Table of Contents."""
    ko = lang == "ko"
    sc = {x["code"]: x for x in data["scenarios"]}
    cal = json.loads(CALIBRATION_FILE.read_text(encoding="utf-8"))["per_data_agent"]
    med = lambda a: int(cal[a]["median_input_tokens_per_turn"])
    mono = med(_MONO_AGENT)
    names = {
        "cymbal_customer_marketing_ca": "Customer",
        "cymbal_product_profitability_ca": "Product",
        "cymbal_supply_chain_ca": "Supply Chain",
        "cymbal_store_channel_ca": "Store",
        "cymbal_catalog_channel_ca": "Catalog",
        "cymbal_web_channel_ca": "Web",
    }
    red = {a: (1 - med(a) / mono) * 100 for a in names}
    gain = [a for a in names if red[a] >= 5]
    flat = [a for a in names if red[a] < 5]
    g_lo, g_hi = f"{min(red[a] for a in gain):.0f}%", f"{max(red[a] for a in gain):.0f}%"
    flat_names = ", ".join(names[a] for a in flat)

    rr = _repeat_runs()["runs"]
    s4_cost_vals = [abs(r["rows"]["s4_average_8_turns"]["cost_delta_pct"]) for r in rr]
    s4_tok_vals = [abs(r["rows"]["s4_average_8_turns"]["total_input_delta_pct"]) for r in rr]
    cost_lo, cost_hi = f"{min(s4_cost_vals):.0f}%", f"{max(s4_cost_vals):.0f}%"
    tok_lo, tok_hi = f"{min(s4_tok_vals):.0f}%", f"{max(s4_tok_vals):.0f}%"

    curve = data["s4_turn_curve"]
    asis_first, asis_last = curve[0]["asis_adk_prompt_tokens"], max(r["asis_adk_prompt_tokens"] for r in curve)
    tobe_min, tobe_max = min(r["tobe_adk_prompt_tokens"] for r in curve), max(r["tobe_adk_prompt_tokens"] for r in curve)
    s5 = sc["S5"]["result"]["comparison_summary"]["measured"]
    s5_calls, s5_secs = s5["tobe_bqca_calls"], s5["tobe_latency_ms"] / 1000
    measured_date = str(data.get("generated_at_utc", ""))[:10]

    if ko:
        return f"""<div class="onepager-shell">
        <div class="op-header">
          <div class="op-kicker-row">
            <span class="op-kicker">Slide 1 · Overview &amp; Table of Contents</span>
            <span class="op-audience-note">비전공자·의사결정자용 개요 및 전체 목차 (실측 기준일: {measured_date})</span>
          </div>
          <h1 class="op-title">기업용 대화형 분석 PoC 확장 전략: 단일 Agent의 한계와 6-Domain 분업 구조</h1>
          <p class="op-lead">
            소수 Table로 시작한 대화형 분석 PoC는 빠르게 성공하지만, 여러 사업부가 함께 쓰는 전사 Data Warehouse(32개 Table)에 그대로 연결하면 질문마다 전체 설명서를 처음부터 다시 읽느라 느리고 비싸집니다. 본 검증 사이트는 만능 단일 Data Agent(<strong>As-Is</strong>) 대신 <strong>안내 창구(Router) + 6개 부서 전담 Data Agent + 통합 Fallback + 요약 Memory</strong> 분업 구조(<strong>To-Be</strong>)를 실제 Google Cloud에서 대조 실증합니다.
          </p>
        </div>

        <div class="op-summary-strip">
          <div class="op-mini-box before">
            <div class="op-mini-title"><span>기존 방식 (As-Is) · 단일 통합 Agent</span><span class="tag tag-red" style="margin:0;">병목 원인</span></div>
            <ul class="op-mini-list">
              <li>단순 질문에도 32개 Table 정의 전체를 매번 재독 (중앙값 <strong>{mono:,} Token</strong>)</li>
              <li>연속 대화 시 이전 답변 원본이 누적되어 8회차 상위 Prompt 약 6배 팽창 (<strong>{asis_first:,}→{asis_last:,}</strong>)</li>
              <li>새 Session을 열면 직전 분석 결과와 선호 지표 기억 상실</li>
            </ul>
          </div>
          <div class="op-mini-box after">
            <div class="op-mini-title"><span>개선 방식 (To-Be) · 안내 Router + 6개 전담 분업</span><span class="tag tag-green" style="margin:0;">해결 원리</span></div>
            <ul class="op-mini-list">
              <li>질문 부서에 맞는 전담 Sub-Agent 6종(각 3~13개 Table)만 열람, 교차 합산만 Fallback 전달</li>
              <li>최근 3회 요약만 전달해 8회 연속 대화 내내 일정한 크기 유지 (<strong>{tobe_min:,}~{tobe_max:,} Token</strong>)</li>
              <li>부서 간 즉시 전환 및 새 Session에서 추가 조회 없이 이전 핵심 결과 복원</li>
            </ul>
          </div>
          <div class="op-mini-box metrics">
            <div class="op-mini-title"><span>실측 핵심 지표 (3회 반복 검증)</span><span class="tag tag-blue" style="margin:0;">Cloud Trace 실측</span></div>
            <div class="op-kpi-row">
              <div class="op-kpi-pill"><div class="num">{cost_lo}~{cost_hi}</div><div class="lbl">8-Turn 평균 비용 절감<br/>(입력 {tok_lo}~{tok_hi} 감소)</div></div>
              <div class="op-kpi-pill"><div class="num">{g_lo}~{g_hi}</div><div class="lbl">{len(gain)}/6 Domain 입력 감소<br/>({flat_names} 1곳은 동일)</div></div>
              <div class="op-kpi-pill"><div class="num">{s5_calls}회 호출</div><div class="lbl">새 Session 기억 복원<br/>({s5_secs:.1f}초 내 요약)</div></div>
            </div>
            <div style="font-size:11.3px;color:var(--text-secondary);line-height:1.38;">한계 투명 공개: {flat_names} 영역 단건 질의는 절감이 없으며, 3개 영역 동시 병렬 호출은 단일 호출 대비 비용이 높습니다.</div>
          </div>
        </div>

        <div>
          <div class="toc-section-head">
            <h2 class="toc-section-title">전체 발표 목차 (원하는 Slide를 선택하면 바로 이동합니다)</h2>
            <span style="font-size:12px;color:var(--text-secondary);">상단 고정 Slide 1 ~ Slide 7 선택 막대에서도 언제든 이동 가능</span>
          </div>
          <div class="toc-grid">
            <button type="button" class="toc-card featured" data-goto-slide="1">
              <div class="toc-card-top"><span class="toc-slide-num">Slide 2 · 권장 다음 순서</span><span class="toc-arrow">열기 →</span></div>
              <div class="toc-card-title">Live Demo Guide (체험 방법 안내)</div>
              <div class="toc-card-desc">실시간 비교 Demo를 실행하는 3단계 방법과 Stage 1(S1)~Stage 5(S5)별 핵심 관전 포인트를 먼저 안내합니다.</div>
            </button>
            <button type="button" class="toc-card featured" data-goto-slide="2">
              <div class="toc-card-top"><span class="toc-slide-num">Slide 3 · 직접 실행</span><span class="toc-arrow">열기 →</span></div>
              <div class="toc-card-title">실시간 Dual A/B Live Demo (S1–S5)</div>
              <div class="toc-card-desc">Stage 1부터 Stage 5까지 옆으로 넘기며 실제 Google Cloud에서 As-Is와 To-Be를 동시에 실행해 답변·SQL·Token을 비교합니다.</div>
            </button>
            <button type="button" class="toc-card" data-goto-slide="3">
              <div class="toc-card-top"><span class="toc-slide-num">Slide 4 · 실측 비교표</span><span class="toc-arrow">열기 →</span></div>
              <div class="toc-card-title">단계별 누적 Token 비교 및 Scorecard</div>
              <div class="toc-card-desc">S1~S5 단계별 총 Input Token 비교 막대(실시간 실행 연동)와 전 구간 Cloud Trace·기준 SQL 검증표를 수록했습니다.</div>
            </button>
            <button type="button" class="toc-card" data-goto-slide="4">
              <div class="toc-card-top"><span class="toc-slide-num">Slide 5 · 구조 설계</span><span class="toc-arrow">열기 →</span></div>
              <div class="toc-card-title">Multi-Agent System Architecture</div>
              <div class="toc-card-desc">3계층 전체 구조, 상태 관리 방식, 3갈래 Routing 경로 Diagram 4종과 설계 대안별 Trade-off 비교표입니다.</div>
            </button>
            <button type="button" class="toc-card" data-goto-slide="5">
              <div class="toc-card-top"><span class="toc-slide-num">Slide 6 · 비용 효과</span><span class="toc-arrow">열기 →</span></div>
              <div class="toc-card-title">8-Turn Token 추이 및 연간 비용 계산기</div>
              <div class="toc-card-desc">8회 연속 대화 시 Turn별 Token 증가 추이 곡선과 일일 질문 수에 따른 연간 환산 비용 절감 계산기입니다.</div>
            </button>
            <button type="button" class="toc-card" data-goto-slide="6">
              <div class="toc-card-top"><span class="toc-slide-num">Slide 7 · 구현·재현</span><span class="toc-arrow">열기 →</span></div>
              <div class="toc-card-title">Git Repository 구조 및 재현 절차</div>
              <div class="toc-card-desc">실제 구현된 ADK·FastAPI·Terraform 원천 File 위치와 동일한 환경으로 재현하기 위한 실행 명령어를 안내합니다.</div>
            </button>
          </div>
        </div>
      </div>"""

    return f"""<div class="onepager-shell">
        <div class="op-header">
          <div class="op-kicker-row">
            <span class="op-kicker">Slide 1 · Overview &amp; Table of Contents</span>
            <span class="op-audience-note">Executive Summary &amp; Navigation Map · Measured on Google Cloud ({measured_date})</span>
          </div>
          <h1 class="op-title">Scaling Enterprise Conversational Analytics: Why Single Agents Stall and How Domain Routing Works</h1>
          <p class="op-lead">
            Conversational analytics prototypes succeed quickly on a few tables, then turn slow and expensive once connected to a shared 32-table enterprise warehouse. This live showcase compares one overloaded generalist Data Agent (<strong>As-Is</strong>) against a <strong>Front-Desk Router + 6 Department-Scoped Data Agents + Shared Fallback + Saved Memory</strong> architecture (<strong>To-Be</strong>) on Google Cloud.
          </p>
        </div>

        <div class="op-summary-strip">
          <div class="op-mini-box before">
            <div class="op-mini-title"><span>Before (As-Is) · 1 Monolithic Agent</span><span class="tag tag-red" style="margin:0;">Why PoCs Stall</span></div>
            <ul class="op-mini-list">
              <li>Re-reads all 32 table schemas &amp; glossaries on every question (<strong>{mono:,}</strong> median input tokens)</li>
              <li>Raw answers accumulate on follow-ups, growing the upstream prompt ~6x across 8 turns (<strong>{asis_first:,}→{asis_last:,}</strong>)</li>
              <li>Opening a new session erases prior findings and analyst KPI preferences</li>
            </ul>
          </div>
          <div class="op-mini-box after">
            <div class="op-mini-title"><span>After (To-Be) · Router + 6 Specialists</span><span class="tag tag-green" style="margin:0;">How It Solves It</span></div>
            <ul class="op-mini-list">
              <li>Routes to 6 department specialists (3–13 tables each), sending cross-department joins to a shared Fallback</li>
              <li>Passes a compact 3-turn rolling summary, keeping 8-turn upstream prompts flat (<strong>{tobe_min:,}–{tobe_max:,}</strong> tokens)</li>
              <li>Switches departments mid-chat and recalls saved insights in new sessions without re-querying BigQuery</li>
            </ul>
          </div>
          <div class="op-mini-box metrics">
            <div class="op-mini-title"><span>Verified GCP Outcomes (3 Repeat Runs)</span><span class="tag tag-blue" style="margin:0;">Cloud Trace</span></div>
            <div class="op-kpi-row">
              <div class="op-kpi-pill"><div class="num">{cost_lo}–{cost_hi}</div><div class="lbl">Lower 8-turn avg cost<br/>({tok_lo}–{tok_hi} less input)</div></div>
              <div class="op-kpi-pill"><div class="num">{g_lo}–{g_hi}</div><div class="lbl">Less input on {len(gain)}/6 domains<br/>({flat_names} stayed flat)</div></div>
              <div class="op-kpi-pill"><div class="num">{s5_calls} DB Calls</div><div class="lbl">New-session recall<br/>(answered in {s5_secs:.1f}s)</div></div>
            </div>
            <div style="font-size:11.3px;color:var(--text-secondary);line-height:1.38;">Openly disclosed limits: the {flat_names} specialist stayed flat, and 3-domain parallel fan-out costs more when As-Is answers in 1 call.</div>
          </div>
        </div>

        <div>
          <div class="toc-section-head">
            <h2 class="toc-section-title">Presentation Contents — Click Any Slide to Jump Directly</h2>
            <span style="font-size:12px;color:var(--text-secondary);">All 7 slides remain pinned in the top selector bar at all times</span>
          </div>
          <div class="toc-grid">
            <button type="button" class="toc-card featured" data-goto-slide="1">
              <div class="toc-card-top"><span class="toc-slide-num">Slide 2 · Start Here</span><span class="toc-arrow">Open →</span></div>
              <div class="toc-card-title">Live Demo Guide (How to Test)</div>
              <div class="toc-card-desc">A visual 3-step guide explaining how to run custom questions live on Google Cloud and what Stages S1 through S5 verify.</div>
            </button>
            <button type="button" class="toc-card featured" data-goto-slide="2">
              <div class="toc-card-top"><span class="toc-slide-num">Slide 3 · Interactive</span><span class="toc-arrow">Open →</span></div>
              <div class="toc-card-title">Live Dual A/B Demo (Stages S1–S5)</div>
              <div class="toc-card-desc">Step horizontally from Stage 1 to Stage 5 with the live prompt evaluator right at the top to compare As-Is vs. To-Be in real time.</div>
            </button>
            <button type="button" class="toc-card" data-goto-slide="3">
              <div class="toc-card-top"><span class="toc-slide-num">Slide 4 · Scorecard</span><span class="toc-arrow">Open →</span></div>
              <div class="toc-card-title">Step-by-Step Tokens &amp; Full Scorecard</div>
              <div class="toc-card-desc">Cumulative input token bars across S1–S5 (updated live as you test) plus the complete Cloud Trace &amp; reference SQL scorecard.</div>
            </button>
            <button type="button" class="toc-card" data-goto-slide="4">
              <div class="toc-card-top"><span class="toc-slide-num">Slide 5 · Blueprint</span><span class="toc-arrow">Open →</span></div>
              <div class="toc-card-title">Multi-Agent System Architecture</div>
              <div class="toc-card-desc">Four zoomable architecture, state, and routing diagrams paired with a 3-way engineering trade-off comparison matrix.</div>
            </button>
            <button type="button" class="toc-card" data-goto-slide="5">
              <div class="toc-card-top"><span class="toc-slide-num">Slide 6 · Economics</span><span class="toc-arrow">Open →</span></div>
              <div class="toc-card-title">8-Turn Token Curve &amp; Annual Cost</div>
              <div class="toc-card-desc">Turn-by-turn token trajectories over an 8-question session and an interactive annualized cost calculator at published rates.</div>
            </button>
            <button type="button" class="toc-card" data-goto-slide="6">
              <div class="toc-card-top"><span class="toc-slide-num">Slide 7 · Source Code</span><span class="toc-arrow">Open →</span></div>
              <div class="toc-card-title">Git Repository &amp; Quickstart</div>
              <div class="toc-card-desc">Source file map across ADK agents, FastAPI SSE workbench, and Terraform IaC with step-by-step reproduction commands.</div>
            </button>
          </div>
        </div>
      </div>"""


def build_demo_guide_html(lang: str) -> str:
    """Slide 2: Visual 3-Step Live Demo Guide + S1-S5 Stage Reference & Direct Launchers."""
    if lang == "ko":
        return """<div class="guide-shell">
        <div class="guide-head">
          <div>
            <span class="op-kicker" style="display:inline-block;margin-bottom:6px;">Slide 2 · Live Demo Guide</span>
            <h2 style="font-size:23px;margin-bottom:6px;">2. 실시간 Dual A/B 비교 Demo 체험 방법 (3단계 안내)</h2>
            <p style="font-size:14px;color:var(--text-secondary);max-width:880px;line-height:1.5;">
              바로 다음 화면(<strong>Slide 3</strong>)에서는 사전 녹화본이 아니라 실제 Google Cloud 환경에서 <strong>기존 단일 방식(As-Is)</strong>과 <strong>6-Domain 분업 방식(To-Be)</strong>을 동시에 호출해 비교할 수 있습니다. 비전공 심사자분들도 아래 3단계만 따라 하시면 1분 안에 차이를 직접 확인하실 수 있습니다.
            </p>
          </div>
          <button type="button" class="top-arrow-btn primary" data-open-stage="0" style="font-size:13.5px;padding:10px 18px;">Slide 3 · Stage 1 (S1) 바로 체험하기 →</button>
        </div>

        <div class="guide-steps-grid">
          <div class="guide-step-card">
            <span class="guide-step-num">STEP 1 · Stage 및 질문 선택</span>
            <div class="guide-step-title">검증할 Stage(S1~S5)와 예시 질문을 고릅니다</div>
            <p class="guide-step-desc">
              Slide 3 상단의 가로 Stage 막대에서 <strong>Stage 1(S1) ~ Stage 5(S5)</strong>를 넘기며 선택할 수 있습니다. 각 Stage 바로 아래 실행창에 준비된 <strong>추천 예시 질문 Chip</strong>을 누르면 검증용 질문이 자동 입력되며, 직접 문장을 수정하셔도 됩니다.
            </p>
          </div>
          <div class="guide-step-card">
            <span class="guide-step-num">STEP 2 · 실시간 병렬 실행</span>
            <div class="guide-step-title">초록색 실시간 Dual A/B 실행 단추를 누릅니다</div>
            <p class="guide-step-desc">
              실행 단추를 누르면 실제 Google Cloud에서 <strong>As-Is(32개 Table 단일 Agent)</strong>와 <strong>To-Be(Router + 6개 전담 Agent + Fallback)</strong>가 동시에 질문을 처리합니다(일반 질의 약 15~30초 소요). 기다리지 않고 즉시 보시려면 실행창 아래의 <strong>사전 검증 기준 결과</strong>를 바로 확인하실 수도 있습니다.
            </p>
          </div>
          <div class="guide-step-card">
            <span class="guide-step-num">STEP 3 · 경로·답변·Token 비교</span>
            <div class="guide-step-title">실행 흐름 Diagram과 답변·비용 차이를 대조합니다</div>
            <p class="guide-step-desc">
              실행 중 <strong>실시간 실행 흐름 Diagram</strong>에 두 방식의 호출 경로가 점등되며, 완료 즉시 <strong>양쪽 답변·생성 SQL·기준 정답 SQL</strong>과 <strong>실측 Token·비용 차이</strong>가 나란히 표시됩니다. 실행한 결과는 <strong>Slide 4의 단계별 누적 막대</strong>에도 자동 반영됩니다.
            </p>
          </div>
        </div>

        <div>
          <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:8px;">
            <h3 style="font-size:15px;margin:0;">Stage 1 (S1) ~ Stage 5 (S5) 단계별 관전 포인트 (누르면 해당 Stage로 바로 진입합니다)</h3>
            <span style="font-size:12px;color:var(--text-secondary);">순서대로 넘기거나 관심 있는 Stage만 골라서 실행해도 됩니다</span>
          </div>
          <div class="guide-stages-grid">
            <button type="button" class="guide-stage-card" data-open-stage="0">
              <div>
                <span class="tag tag-blue" style="margin-bottom:6px;">Stage 1 · S1</span>
                <div style="font-size:13.5px;font-weight:700;color:var(--text);margin-bottom:4px;">단일 부서 질문과 Schema 분리</div>
                <div style="font-size:12px;color:var(--text-secondary);line-height:1.44;">고객 부서 질문 하나에 32개 전체 대신 관련 4개 Table만 열어 입력량을 절반으로 줄이는지 확인합니다.</div>
              </div>
              <span class="guide-stage-cta">Stage 1 열기 →</span>
            </button>
            <button type="button" class="guide-stage-card" data-open-stage="1">
              <div>
                <span class="tag tag-blue" style="margin-bottom:6px;">Stage 2 · S2</span>
                <div style="font-size:13.5px;font-weight:700;color:var(--text);margin-bottom:4px;">연속 후속 질문 문맥 유지</div>
                <div style="font-size:12px;color:var(--text-secondary);line-height:1.44;">직전 답변에 이어 조건을 좁혀 물을 때 전체 이력 재전송 없이 최근 3-Turn 창만으로 문맥을 잇는지 봅니다.</div>
              </div>
              <span class="guide-stage-cta">Stage 2 열기 →</span>
            </button>
            <button type="button" class="guide-stage-card" data-open-stage="2">
              <div>
                <span class="tag tag-blue" style="margin-bottom:6px;">Stage 3 · S3</span>
                <div style="font-size:13.5px;font-weight:700;color:var(--text);margin-bottom:4px;">부서 전환 및 다중 부서 질의</div>
                <div style="font-size:12px;color:var(--text-secondary);line-height:1.44;">대화 중 고객에서 물류 부서로 주제를 바꾸거나, 3개 부서 동시 질문·통합 Fallback 경로를 비교합니다.</div>
              </div>
              <span class="guide-stage-cta">Stage 3 열기 →</span>
            </button>
            <button type="button" class="guide-stage-card" data-open-stage="3">
              <div>
                <span class="tag tag-blue" style="margin-bottom:6px;">Stage 4 · S4</span>
                <div style="font-size:13.5px;font-weight:700;color:var(--text);margin-bottom:4px;">장기 연속 대화 비용 억제</div>
                <div style="font-size:12px;color:var(--text-secondary);line-height:1.44;">질문이 여러 번 이어질 때 As-Is의 눈덩이처럼 커지는 Prompt 대비 To-Be가 일정한 크기를 유지하는지 확인합니다.</div>
              </div>
              <span class="guide-stage-cta">Stage 4 열기 →</span>
            </button>
            <button type="button" class="guide-stage-card" data-open-stage="4">
              <div>
                <span class="tag tag-blue" style="margin-bottom:6px;">Stage 5 · S5</span>
                <div style="font-size:13.5px;font-weight:700;color:var(--text);margin-bottom:4px;">새 Session 장기 기억 복원</div>
                <div style="font-size:12px;color:var(--text-secondary);line-height:1.44;">새 대화창을 열었을 때 추가 Data Warehouse 조회(0회) 없이 이전 핵심 분석 결과를 기억해 요약하는지 확인합니다.</div>
              </div>
              <span class="guide-stage-cta">Stage 5 열기 →</span>
            </button>
          </div>
        </div>
      </div>"""

    return """<div class="guide-shell">
        <div class="guide-head">
          <div>
            <span class="op-kicker" style="display:inline-block;margin-bottom:6px;">Slide 2 · Live Demo Guide</span>
            <h2 style="font-size:23px;margin-bottom:6px;">2. How to Use the Live Dual A/B Demo (3-Step Reviewer Walkthrough)</h2>
            <p style="font-size:14px;color:var(--text-secondary);max-width:880px;line-height:1.5;">
              On the next slide (<strong>Slide 3</strong>), you can run both architectures—the <strong>single monolithic Data Agent (As-Is)</strong> and the <strong>6-Domain Specialist Router + Fallback (To-Be)</strong>—live in parallel on Google Cloud. Follow the three simple steps below, or click any Stage card to jump right in.
            </p>
          </div>
          <button type="button" class="top-arrow-btn primary" data-open-stage="0" style="font-size:13.5px;padding:10px 18px;">Launch Slide 3 · Stage 1 (S1) Now →</button>
        </div>

        <div class="guide-steps-grid">
          <div class="guide-step-card">
            <span class="guide-step-num">STEP 1 · Pick a Stage &amp; Prompt</span>
            <div class="guide-step-title">Select Stage 1–5 &amp; a sample question</div>
            <p class="guide-step-desc">
              Use the horizontal Stage bar at the top of Slide 3 to step across <strong>Stage 1 (S1) through Stage 5 (S5)</strong>. Click any <strong>preset sample question chip</strong> inside the evaluator box to populate a realistic business question, or type your own prompt.
            </p>
          </div>
          <div class="guide-step-card">
            <span class="guide-step-num">STEP 2 · Run Live on GCP</span>
            <div class="guide-step-title">Click “Run Dual A/B Live on GCP”</div>
            <p class="guide-step-desc">
              Clicking the green run button executes <strong>As-Is (all 32 tables)</strong> and <strong>To-Be (Router + 6 domain specialists + Fallback)</strong> simultaneously on Vertex AI and BigQuery (~15–30s). If you prefer instant review without waiting, pre-verified GCP baseline results sit directly below the box.
            </p>
          </div>
          <div class="guide-step-card">
            <span class="guide-step-num">STEP 3 · Compare Flow, SQL &amp; Cost</span>
            <div class="guide-step-title">Watch the live flow &amp; inspect both answers</div>
            <p class="guide-step-desc">
              Watch the <strong>Live Execution Flow diagram</strong> light up each agent hop in real time, then compare both answers against the <strong>BigQuery reference SQL table</strong>, measured ADK prompt tokens, and Cloud Trace BQCA medians. Live runs also update the cumulative bars on <strong>Slide 4</strong>.
            </p>
          </div>
        </div>

        <div>
          <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:8px;">
            <h3 style="font-size:15px;margin:0;">What Each Stage (S1 – S5) Verifies — Click Any Card to Open That Stage</h3>
            <span style="font-size:12px;color:var(--text-secondary);">Step sequentially with Prev / Next Stage or jump to any stage directly</span>
          </div>
          <div class="guide-stages-grid">
            <button type="button" class="guide-stage-card" data-open-stage="0">
              <div>
                <span class="tag tag-blue" style="margin-bottom:6px;">Stage 1 · S1</span>
                <div style="font-size:13.5px;font-weight:700;color:var(--text);margin-bottom:4px;">Single-Domain Schema Scoping</div>
                <div style="font-size:12px;color:var(--text-secondary);line-height:1.44;">See how routing a Customer question to a 4-table specialist cuts BQCA input roughly in half vs. reading all 32 tables.</div>
              </div>
              <span class="guide-stage-cta">Open Stage 1 →</span>
            </button>
            <button type="button" class="guide-stage-card" data-open-stage="1">
              <div>
                <span class="tag tag-blue" style="margin-bottom:6px;">Stage 2 · S2</span>
                <div style="font-size:13.5px;font-weight:700;color:var(--text);margin-bottom:4px;">Follow-Up Context Window</div>
                <div style="font-size:12px;color:var(--text-secondary);line-height:1.44;">Ask a follow-up drill-down and see how a 3-turn rolling window preserves context without replaying the entire chat log.</div>
              </div>
              <span class="guide-stage-cta">Open Stage 2 →</span>
            </button>
            <button type="button" class="guide-stage-card" data-open-stage="2">
              <div>
                <span class="tag tag-blue" style="margin-bottom:6px;">Stage 3 · S3</span>
                <div style="font-size:13.5px;font-weight:700;color:var(--text);margin-bottom:4px;">Department Switch &amp; Multi-Domain</div>
                <div style="font-size:12px;color:var(--text-secondary);line-height:1.44;">Switch from Customer to Supply Chain mid-session, or test parallel 3-domain fan-out and cross-channel fallback.</div>
              </div>
              <span class="guide-stage-cta">Open Stage 3 →</span>
            </button>
            <button type="button" class="guide-stage-card" data-open-stage="3">
              <div>
                <span class="tag tag-blue" style="margin-bottom:6px;">Stage 4 · S4</span>
                <div style="font-size:13.5px;font-weight:700;color:var(--text);margin-bottom:4px;">Long Multi-Turn Session Control</div>
                <div style="font-size:12px;color:var(--text-secondary);line-height:1.44;">Run or append multi-turn questions to see To-Be keep prompt size flat while As-Is snowballs across turns.</div>
              </div>
              <span class="guide-stage-cta">Open Stage 4 →</span>
            </button>
            <button type="button" class="guide-stage-card" data-open-stage="4">
              <div>
                <span class="tag tag-blue" style="margin-bottom:6px;">Stage 5 · S5</span>
                <div style="font-size:13.5px;font-weight:700;color:var(--text);margin-bottom:4px;">New-Session Memory Recall</div>
                <div style="font-size:12px;color:var(--text-secondary);line-height:1.44;">Start a brand-new session and recall saved analyst preferences and prior findings with 0 extra BigQuery calls.</div>
              </div>
              <span class="guide-stage-cta">Open Stage 5 →</span>
            </button>
          </div>
        </div>
      </div>"""


def build_overview_html(lang: str, data: dict) -> str:
    """The three overview cards. Every figure is read from the benchmark, calibration and answer-check files."""
    ko = lang == "ko"
    sc = {x["code"]: x for x in data["scenarios"]}
    cal = json.loads(CALIBRATION_FILE.read_text(encoding="utf-8"))["per_data_agent"]
    med = lambda a: int(cal[a]["median_input_tokens_per_turn"])
    thin = [a for a in (*_SHOP_AGENTS, *_RETAIL_AGENTS, _MONO_AGENT) if cal[a].get("median_basis") != "uncached_turns"]
    if thin:
        raise SystemExit(f"[ERROR] No uncached Cloud Trace turn sampled for {thin}; run more questions, then scripts/05 again.")
    shop, retail, mono = [med(a) for a in _SHOP_AGENTS], [med(a) for a in _RETAIL_AGENTS], med(_MONO_AGENT)
    # Agents whose uncached median is at least 5% below the warehouse-wide agent, and those that are not.
    names = {"cymbal_customer_marketing_ca": "Customer", "cymbal_product_profitability_ca": "Product", "cymbal_supply_chain_ca": "Supply Chain",
             "cymbal_store_channel_ca": "Store", "cymbal_catalog_channel_ca": "Catalog", "cymbal_web_channel_ca": "Web"}
    red = {a: (1 - med(a) / mono) * 100 for a in names}
    gain = [a for a in names if red[a] >= 5]
    flat = [a for a in names if red[a] < 5]
    g_lo, g_hi = f"{min(red[a] for a in gain):.0f}%", f"{max(red[a] for a in gain):.0f}%"
    per_agent = ", ".join(f"{names[a]} {med(a):,}" for a in names)
    flat_names = ", ".join(names[a] for a in flat)
    if ko:
        head_tail = f", {flat_names} Domain은 감소 없음" if flat else ""
        flat_note = " ".join(
            f"{names[a]} Data Agent는 표본 {cal[a]['chat_turns_sampled']}개 Turn 모두 {int(cal[a]['min_input_tokens_per_turn']):,} tok 이상으로 Warehouse 전체 Data Agent와 같은 수준이었습니다(중앙값 {med(a):,}). "
            "연결한 Schema와 Instruction 크기는 Catalog Data Agent와 비슷하며, 원인은 확인하지 못했습니다."
            for a in flat)
    else:
        head_tail = f", none on the {flat_names} domain" if flat else ""
        flat_note = " ".join(
            f"The {names[a]} data agent stayed level with the warehouse-wide data agent: all {cal[a]['chat_turns_sampled']} sampled turns were at {int(cal[a]['min_input_tokens_per_turn']):,} tokens or more (median {med(a):,}). "
            "Its bound schema and instruction are about the same size as the Catalog data agent's, and the cause is not identified."
            for a in flat)
    less = lambda v: f"{(1 - v / mono) * 100:.0f}%"
    pct = lambda v: "n/a" if v is None else f"{v:+.1f}%"

    def deltas(payload: dict) -> tuple[str, str]:
        t = payload["comparison_summary"]["trace_estimate"] or {}
        return pct(t.get("total_input_delta_pct")), pct(t.get("cost_delta_pct"))

    s1_tok, s1_cost = deltas(sc["S1"]["result"])
    rr = _repeat_runs()
    shown = [r for r in rr["runs"] if r["run"].endswith("_shown")][0]
    if shown["generated_at_utc"] != data["generated_at_utc"]:
        raise SystemExit("[ERROR] benchmarks/repeat_runs.json does not describe the current benchmark file; refresh it.")
    n_runs = rr["runs_measured"]
    rng = lambda label: _repeat_range(label, ko)
    st_tok, st_cost = deltas(sc["S1"]["store_channel"])
    cx_tok, cx_cost = deltas(sc["S3"]["cross_channel"])
    fan = sc["S3"]["fanout"]
    fan_tok, fan_cost = deltas(fan)
    fan_m = fan["comparison_summary"]["measured"]
    avg = data["s4_average_per_turn"]
    avg_tok = pct((avg["tobe_total_input_tokens"] / avg["asis_total_input_tokens"] - 1) * 100)
    avg_cost = pct((avg["tobe_cost_usd"] / avg["asis_cost_usd"] - 1) * 100)
    curve = data["s4_turn_curve"]
    asis_first, asis_last = curve[0]["asis_adk_prompt_tokens"], max(r["asis_adk_prompt_tokens"] for r in curve)
    s5 = sc["S5"]["result"]["comparison_summary"]["measured"]
    s5_calls, s5_secs = s5["tobe_bqca_calls"], s5["tobe_latency_ms"] / 1000

    check_html = ""
    if ANSWER_CHECK_FILE.is_file():
        chk = json.loads(ANSWER_CHECK_FILE.read_text(encoding="utf-8"))
        parts = [
            f"{_CHECK_LABELS[q['key']][1 if ko else 0]} {q['tobe_all_found']} vs {q['asis_all_found']}"
            for q in chk["questions"] if q["key"] in _CHECK_LABELS and q["runs"]
        ]
        n = chk["runs_per_question"]
        er = (chk.get("earlier_run") or {}).get("runs_without_any_reference_figure")
        if er and ko:
            earlier = (f" 같은 날 먼저 실행한 1차 대조에서는 기준 수치가 하나도 나오지 않은 실행이 To-Be {er['tobe']}회, As-Is {er['asis']}회 있었습니다. "
                       "1차 실행은 출력을 남기지 않아 원인을 확인하지 못했고, 횟수는 <span class=\"mono\">benchmarks/answer_check_results.json</span>에 함께 기록했습니다.")
        elif er:
            earlier = (f" A first run the same day had {er['tobe']} To-Be and {er['asis']} As-Is runs in which no reference figure was found. "
                       "It kept no outputs, so the cause is unknown; its counts are in <span class=\"mono\">benchmarks/answer_check_results.json</span>.")
        else:
            earlier = ""
        if ko:
            check_html = (f"<li><strong>답변 대조 (질문당 {n}회, To-Be vs As-Is):</strong> 기준 값의 모든 수치가 결과에 있던 횟수는 "
                          + ", ".join(parts) + "입니다. 표본이 작아 실행마다 달라지며, 정확도 평가가 아닙니다." + earlier + "</li>")
        else:
            check_html = (f"<li><strong>Answer check ({n} runs per question, To-Be vs As-Is):</strong> runs in which every reference figure appeared in the result: "
                          + ", ".join(parts) + ". The sample is small and varies between runs; this is not an accuracy evaluation." + earlier + "</li>")

    chips = "".join(
        f'<button type="button" class="jump-chip" data-jump-scenario="{i}">{label}</button>'
        for i, label in enumerate(
            ["S1 · Schema 분리", "S2 · 후속 문맥", "S3 · 전환·병렬·Fallback", "S4 · 8-Turn", "S5 · Memory 복원"] if ko
            else ["S1 · Scoped Routing", "S2 · Follow-Up", "S3 · Switch, Fan-Out, Fallback", "S4 · 8 Turns", "S5 · Memory Recall"]
        )
    )
    mono_ = '<span class="mono">'
    if ko:
        return f"""<div class="story-grid">
        <div class="story-card pain">
          <div>
            <span class="tag tag-red">1. 현장 상황과 Pain Point</span>
            <h3>단일 Data Agent 구성이 Warehouse 규모에서 겪는 문제</h3>
          </div>
          <p class="story-intro">여러 사업부가 함께 쓰는 Data Warehouse에 대화형 Agent를 연결하면 두 계층에서 다음 세 가지가 나타납니다.</p>
          <ul class="story-list">
            <li><strong>호출마다 다시 읽는 Schema와 쌓이는 이력:</strong> BQCA Chat Turn은 보통 내부 LLM 호출 2회로 처리되고 호출마다 연결된 Schema와 Glossary를 읽습니다. 32개 Table을 연결한 Data Agent의 Uncached Turn 중앙값은 {mono:,} tok입니다. ADK 기본 Session은 Tool 원본 응답을 계속 재전송해 8 Turn 동안 Prompt가 {asis_first:,}에서 {asis_last:,} tok으로 늘었습니다.</li>
            <li><strong>호출당 Message 1개, 또는 대화당 Data Agent 1개:</strong> ADK 내장 {mono_}ask_data_agent</span>는 현재 질문 하나만 보내므로 이전 조건은 Root LLM이 질문에 다시 써 넣어야 합니다. Server 관리형 {mono_}ConversationReference</span>는 이력을 보관하지만 대화가 Data Agent 하나에 묶입니다.</li>
            <li><strong>Session 사이에 이어지는 것이 없음:</strong> 새 Session에서는 앞선 분석 결과와 사용자 선호를 참조할 수 없습니다.</li>
          </ul>
        </div>

        <div class="story-card approach">
          <div>
            <span class="tag tag-blue">2. 기술적 해결 구조</span>
            <h3>Domain별 Data Agent와 ADK가 관리하는 State</h3>
          </div>
          <p class="story-intro">Schema 범위를 Domain별로 나누고 대화 문맥은 ADK 계층에서 관리합니다. 나눌 수 없는 질문은 Warehouse 전체 Data Agent로 보냅니다.</p>
          <ul class="story-list">
            <li><strong>Domain Data Agent 6개와 Fallback:</strong> Root Router가 Online Shop 3개(Customer, Product, Supply Chain)와 Retail Channel 3개(Store, Catalog, Web) Sub-Agent로 질문을 넘깁니다. 각 Data Agent에는 Table 3~13개와 전용 Glossary만 연결합니다. 한 Query로 Join해야 하는 Table은 같은 Data Agent에 둡니다. 한 결과에 여러 Domain이 필요하거나 맞는 Domain이 없으면 Warehouse 전체 Data Agent를 쓰는 Fallback Sub-Agent가 처리합니다.</li>
            <li><strong>두 계층의 크기 제한:</strong> Stateless {mono_}:chat</span> 호출에는 해당 Domain의 최근 3 Turn({mono_}[-6:]</span>)만 함께 보냅니다. ADK 계층은 고정 Instruction, Sub-Agent당 Tool 1개, 최근 사용자 질문 3개까지의 이력, 축약한 Tool 결과, 단일 Domain 요약 생략({mono_}skip_summarization</span>)을 씁니다.</li>
            <li><strong>State 범위와 Memory:</strong> {mono_}temp:</span>, Session, {mono_}user:</span>, {mono_}app:</span> 범위를 나누고 {mono_}MemoryService</span>와 연결해 새 Session에서 저장된 내용을 BQCA 호출 없이 읽습니다.</li>
          </ul>
        </div>

        <div class="story-card outcome">
          <div>
            <span class="tag tag-green">3. 측정 결과와 확인 위치</span>
            <h3>Domain 6개 중 {len(gain)}개에서 BQCA Input 약 {g_lo}~{g_hi} 감소{head_tail}</h3>
          </div>
          <p class="story-intro">아래 단계(S1~S5)에서 사전 측정값, 실시간 Dual A/B 실행, 실행 흐름 Diagram, 기준 SQL 결과를 함께 볼 수 있습니다.</p>
          <ul class="story-list">
            <li><strong>Domain별 Turn당 BQCA Input (Cloud Trace Uncached 중앙값):</strong> {per_agent} tok, Warehouse 전체 Data Agent {mono:,} tok입니다. {len(gain)}개 Data Agent는 Warehouse 전체보다 {g_lo}~{g_hi} 적습니다. Store와 Catalog는 Fact에 공용 Dimension이 따라와 Online Shop Domain보다 차이가 작습니다. {flat_note}</li>
            <li><strong>측정 행 (Input Token / 비용):</strong> Online Shop 질문(S1) {s1_tok} / {s1_cost}, Retail Store 질문(S1) {st_tok} / {st_cost}, 8-Turn Session 평균(S4) {avg_tok} / {avg_cost}. {n_runs}회 측정 중 1회의 값이며, {n_runs}회 전체 범위는 차례로 {rng("s1_online_shop")}, {rng("s1_retail_store")}, {rng("s4_average_8_turns")}입니다. 신규 Session 기억 질문(S5)은 BQCA 호출 {s5_calls}회, {s5_secs:.1f}초였습니다. 개별 행의 Token 차이에는 BQCA Cache 상태가 섞이므로 비용과 함께 봐 주세요.</li>
            <li><strong>차이가 없거나 실행에 따라 달라지는 경우:</strong> 세 Retail Channel을 한 결과로 묶는 질문은 Fallback이 Warehouse 전체 Data Agent를 호출합니다({cx_tok} / {cx_cost}, {n_runs}회 범위 {rng("s3_cross_channel")}). 세 Domain에 대한 별개 질문은 To-Be가 Domain마다 한 번씩 호출하므로 As-Is의 호출 수에 따라 결과가 달라집니다(이번 측정 {fan_tok} / {fan_cost}, {n_runs}회 범위 {rng("s3_fanout")}, 호출 {fan_m['tobe_bqca_calls']}회 대 {fan_m['asis_bqca_calls']}회).</li>
            {check_html}
          </ul>
          <div class="jump-chip-row" aria-label="Scenario 바로가기">{chips}</div>
        </div>
      </div>"""
    return f"""<div class="story-grid">
        <div class="story-card pain">
          <div>
            <span class="tag tag-red">1. Customer context &amp; pain points</span>
            <h3>What a single data agent runs into at warehouse scale</h3>
          </div>
          <p class="story-intro">Connecting a conversational agent to a warehouse shared by several departments shows three things across the ADK and BQCA tiers.</p>
          <ul class="story-list">
            <li><strong>Schema read on every call, history that keeps growing:</strong> a BQCA chat turn usually runs two internal LLM calls, and each reads the schema and glossary bound to the data agent. The data agent bound to all 32 tables has an uncached median of {mono:,} input tokens per turn. The default ADK session replays raw tool responses, so its prompt grew from {asis_first:,} to {asis_last:,} tokens over 8 turns.</li>
            <li><strong>One message per call, or one data agent per conversation:</strong> the built-in {mono_}ask_data_agent</span> sends only the current question, so the root LLM has to write earlier conditions back into it. The server-managed {mono_}ConversationReference</span> keeps history but ties the conversation to one data agent.</li>
            <li><strong>Nothing carries over between sessions:</strong> a new session cannot refer to earlier findings or user preferences.</li>
          </ul>
        </div>

        <div class="story-card approach">
          <div>
            <span class="tag tag-blue">2. Technical approach</span>
            <h3>Domain data agents with state managed in ADK</h3>
          </div>
          <p class="story-intro">The schema is split by domain and the conversation context is kept in the ADK tier. Questions that cannot be split go to the warehouse-wide data agent.</p>
          <ul class="story-list">
            <li><strong>Six domain data agents and a fallback:</strong> the Root Router hands a question to one of three online shop Sub-Agents (Customer, Product, Supply Chain) or three retail channel Sub-Agents (Store, Catalog, Web). Each data agent is bound to 3 to 13 tables and its own glossary. Tables that have to be joined in one query stay in the same data agent. When one result needs several domains, or no domain fits, a fallback Sub-Agent calls the warehouse-wide data agent.</li>
            <li><strong>Bounded size in both tiers:</strong> a stateless {mono_}:chat</span> call carries the domain's last 3 turns ({mono_}[-6:]</span>). The ADK tier uses static instructions, one tool per Sub-Agent, a history of the last 3 user prompts, reduced tool results and no summarization call on single-domain turns ({mono_}skip_summarization</span>).</li>
            <li><strong>State scopes and memory:</strong> {mono_}temp:</span>, session, {mono_}user:</span> and {mono_}app:</span> state with a {mono_}MemoryService</span> let a new session read saved content without a BQCA call.</li>
          </ul>
        </div>

        <div class="story-card outcome">
          <div>
            <span class="tag tag-green">3. Measured outcomes &amp; guide</span>
            <h3>About {g_lo} to {g_hi} less BQCA input on {len(gain)} of 6 domains{head_tail}</h3>
          </div>
          <p class="story-intro">Each step below (S1 to S5) pairs the measured baseline with a live Dual A/B run, an execution flow diagram and reference SQL results.</p>
          <ul class="story-list">
            <li><strong>BQCA input per turn by domain (uncached Cloud Trace medians):</strong> {per_agent} tokens, warehouse-wide data agent {mono:,}. {len(gain)} data agents are {g_lo} to {g_hi} below the warehouse-wide one. Store and Catalog save less than the online shop domains because each sales fact brings shared dimension tables with it. {flat_note}</li>
            <li><strong>Measured rows (input tokens / cost):</strong> online shop question (S1) {s1_tok} / {s1_cost}, retail store question (S1) {st_tok} / {st_cost}, 8-turn session average (S4) {avg_tok} / {avg_cost}. These are one of {n_runs} runs; over all {n_runs} the ranges were {rng("s1_online_shop")}, {rng("s1_retail_store")} and {rng("s4_average_8_turns")}. New-session recall (S5) made {s5_calls} BQCA calls and took {s5_secs:.1f}s. Token deltas of single rows mix cached and uncached BQCA turns, so read them with the cost.</li>
            <li><strong>No gain, or dependent on the run:</strong> one result across the three retail channels goes through the fallback to the warehouse-wide data agent ({cx_tok} / {cx_cost}; {n_runs} runs: {rng("s3_cross_channel")}). For separate questions on three domains To-Be makes one call per domain, so the result depends on how many calls As-Is makes ({fan_tok} / {fan_cost} in this run, {rng("s3_fanout")} over {n_runs} runs, {fan_m['tobe_bqca_calls']} vs {fan_m['asis_bqca_calls']} calls).</li>
            {check_html}
          </ul>
          <div class="jump-chip-row" aria-label="Jump to scenario">{chips}</div>
        </div>
      </div>"""


def render_page(template: str, data_obj: dict, ui_obj: dict, lang: str, en_data: dict) -> str:
    return (
        template.replace("__SHARED_CSS__", SHARED_CSS)
        .replace("__ONEPAGER_HTML__", build_onepager_html(lang, en_data))
        .replace("__DEMO_GUIDE_HTML__", build_demo_guide_html(lang))
        .replace("__OVERVIEW_CARDS__", build_overview_html(lang, en_data))
        .replace("__BENCHMARK_JSON_PAYLOAD__", json.dumps(data_obj, ensure_ascii=False))
        .replace("__UI_STRINGS_PAYLOAD__", json.dumps(ui_obj, ensure_ascii=False))
        .replace("__FLOW_MAP_PAYLOAD__", json.dumps(FLOW_MAP))
        .replace("__REFERENCE_PAYLOAD__", json.dumps(load_reference_snapshot(), ensure_ascii=False).replace("</", "<\\/"))
        .replace("__FLOW_SVG_PAYLOAD__", json.dumps(load_flow_svg(), ensure_ascii=False).replace("</", "<\\/"))
        .replace("__PORTAL_JS__", PORTAL_JS)
    )


def main() -> None:
    en_data = json.loads(BENCHMARK_JSON.read_text(encoding="utf-8"))
    ko_data = build_ko_benchmark_data(en_data)

    UI_EN["baselineDisclosureHtml"] = build_disclosure_html("en", en_data)
    UI_KO["baselineDisclosureHtml"] = build_disclosure_html("ko", en_data)

    html_en = render_page(HTML_EN, en_data, UI_EN, "en", en_data)
    html_ko = render_page(HTML_KO, ko_data, UI_KO, "ko", en_data)

    OUT_HTML_EN.write_text(html_en, encoding="utf-8")
    OUT_HTML_KO.write_text(html_ko, encoding="utf-8")
    print(f"[OK] Generated EN portal: {OUT_HTML_EN} ({len(html_en):,} bytes)")
    print(f"[OK] Generated KO portal: {OUT_HTML_KO} ({len(html_ko):,} bytes)")


if __name__ == "__main__":
    main()
