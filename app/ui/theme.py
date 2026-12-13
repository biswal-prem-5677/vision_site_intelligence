"""Global stylesheet."""
from __future__ import annotations

import streamlit as st


def inject_theme() -> None:
    """Inject the dashboard CSS."""
    st.markdown("""
    <head>
        <meta property="og:title" content="Vision-Driven Site Intelligence | Industrial Command Center" />
        <meta property="og:description" content="Real-Time Computer Vision • Multi-Zone Safety Engine • Operational Analytics" />
        <meta property="og:type" content="website" />
        <meta property="og:url" content="https://vision-site-intelligence.streamlit.app" />
        <meta property="og:site_name" content="Vision-Driven Site Intelligence" />
    </head>
    <style>
        :root {
            --bg-primary: #090d12;
            --bg-secondary: #121820;
            --bg-card: #18202c;
            --bg-hover: #222c3c;
            --border: #253040;
            --border-light: #34445c;
            --text-primary: #e8eaed;
            --text-secondary: #a0aec0;
            --text-muted: #64748b;
            --accent-blue: #3b82f6;
            --accent-green: #10b981;
            --accent-amber: #f59e0b;
            --accent-red: #ef4444;
            --accent-purple: #8b5cf6;
        }

        * { box-sizing: border-box; }

        body {
            background: var(--bg-primary);
            color: var(--text-primary);
            font-family: 'Inter', -apple-system, system-ui, sans-serif;
        }

        .main .block-container {
            padding: 0.8rem 1.2rem;
            max-width: 100%;
        }

        /* Target Streamlit Native Bordered Containers */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: var(--bg-card) !important;
            border: 1px solid var(--border) !important;
            border-radius: 6px !important;
            padding: 16px !important;
            margin-bottom: 10px !important;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] > div {
            gap: 0.5rem !important;
        }

        /* Command Header */
        .command-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0.8rem 1.2rem;
            background: var(--bg-secondary);
            border: 1px solid var(--border);
            border-radius: 6px;
            margin-bottom: 1rem;
        }
        .command-title {
            font-size: 1.2rem;
            font-weight: 800;
            letter-spacing: 0.06em;
            color: var(--text-primary);
            text-transform: uppercase;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .command-subtitle {
            font-size: 0.72rem;
            color: var(--text-muted);
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-top: 2px;
        }
        .status-badge-container {
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .status-pill {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 4px 10px;
            border-radius: 4px;
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
        }
        .pill-green { background: rgba(16, 185, 129, 0.15); color: var(--accent-green); border: 1px solid rgba(16, 185, 129, 0.3); }
        .pill-amber { background: rgba(245, 158, 11, 0.15); color: var(--accent-amber); border: 1px solid rgba(245, 158, 11, 0.3); }
        .pill-red { background: rgba(239, 68, 68, 0.15); color: var(--accent-red); border: 1px solid rgba(239, 68, 68, 0.3); }
        .pill-gray { background: rgba(100, 116, 139, 0.15); color: var(--text-muted); border: 1px solid rgba(100, 116, 139, 0.3); }

        .panel-title {
            font-size: 0.72rem;
            font-weight: 700;
            color: var(--text-muted);
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-bottom: 6px;
        }

        /* KPI Cards */
        .metric-card {
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 6px;
            padding: 12px 14px;
        }
        .metric-label {
            font-size: 0.68rem;
            font-weight: 600;
            color: var(--text-muted);
            letter-spacing: 0.06em;
            text-transform: uppercase;
        }
        .metric-value {
            font-size: 1.6rem;
            font-weight: 800;
            color: var(--text-primary);
            line-height: 1.2;
            margin: 4px 0 2px;
        }
        .metric-sub {
            font-size: 0.68rem;
            color: var(--text-secondary);
        }

        /* Event Rows */
        .event-row {
            padding: 8px 10px;
            border-radius: 4px;
            margin-bottom: 6px;
            font-size: 0.8rem;
            border-left: 3px solid var(--border-light);
            background: var(--bg-secondary);
        }
        .event-row-high { border-left-color: var(--accent-red); background: rgba(239, 68, 68, 0.08); }
        .event-row-medium { border-left-color: var(--accent-amber); background: rgba(245, 158, 11, 0.08); }
        .event-row-low { border-left-color: var(--accent-green); background: rgba(16, 185, 129, 0.08); }

        /* Badges */
        .badge {
            display: inline-block;
            padding: 2px 6px;
            border-radius: 3px;
            font-size: 0.65rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
        }
        .badge-green { background: rgba(16, 185, 129, 0.2); color: var(--accent-green); }
        .badge-amber { background: rgba(245, 158, 11, 0.2); color: var(--accent-amber); }
        .badge-red { background: rgba(239, 68, 68, 0.2); color: var(--accent-red); }
        .badge-blue { background: rgba(59, 130, 246, 0.2); color: var(--accent-blue); }
        .badge-gray { background: rgba(100, 116, 139, 0.2); color: var(--text-muted); }
    </style>
    """, unsafe_allow_html=True)
