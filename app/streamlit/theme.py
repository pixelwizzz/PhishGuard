"""Custom dark security-ops console CSS theme engine for PhishGuard Streamlit UI."""

from __future__ import annotations

import streamlit as st

DARK_THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');

:root {
    --bg-base: #0B0E11;
    --bg-surface: #151A21;
    --bg-surface-alt: #1C232C;
    --text-primary: #E6E9EF;
    --text-muted: #8A94A6;
    --accent-primary: #3DDC97;
    --accent-secondary: #4C8DFF;
    --border-default: #2A313C;
    --state-error: #F0475C;
    --state-warning: #F2B84B;
    --state-success: #3DDC97;
    --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    --font-mono: 'JetBrains Mono', monospace;
}

/* Page base background */
.stApp {
    background-color: var(--bg-base) !important;
    color: var(--text-primary) !important;
    font-family: var(--font-sans) !important;
}

/* Hide default Streamlit header and footer */
header[data-testid="stHeader"] {
    background-color: transparent !important;
}
footer {
    visibility: hidden;
}

/* Main container constraints */
.main .block-container {
    max-width: 860px !important;
    padding-top: 2rem !important;
    padding-bottom: 4rem !important;
}

/* Input fields styling */
.stTextInput > div > div > input {
    background-color: var(--bg-surface) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border-default) !important;
    border-radius: 8px !important;
    font-family: var(--font-mono) !important;
    font-size: 0.95rem !important;
    padding: 0.75rem 1rem !important;
}

.stTextInput > div > div > input:focus {
    border-color: var(--accent-secondary) !important;
    box-shadow: 0 0 0 1px var(--accent-secondary) !important;
}

/* Primary Button Styling */
.stButton > button {
    background-color: var(--accent-secondary) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: var(--font-sans) !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    padding: 0.75rem 1.5rem !important;
    transition: all 0.2s ease !important;
    width: 100% !important;
}

.stButton > button:hover {
    background-color: #3b75e0 !important;
    box-shadow: 0 4px 12px rgba(76, 141, 255, 0.3) !important;
}

/* Custom UI Cards */
.pg-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 1.25rem;
    margin-bottom: 2rem;
    border-bottom: 1px solid var(--border-default);
}

.pg-header-title {
    font-family: var(--font-sans);
    font-size: 1.5rem;
    font-weight: 700;
    color: var(--text-primary);
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

.pg-header-badge {
    background-color: rgba(61, 220, 151, 0.1);
    color: var(--accent-primary);
    border: 1px solid rgba(61, 220, 151, 0.3);
    font-family: var(--font-mono);
    font-size: 0.75rem;
    padding: 0.25rem 0.6rem;
    border-radius: 9999px;
}

.pg-card {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1.5rem;
}

.pg-card-alt {
    background-color: var(--bg-surface-alt);
    border: 1px solid var(--border-default);
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1.5rem;
}

.pg-verdict-phishing {
    background: linear-gradient(135deg, rgba(240, 71, 92, 0.12) 0%, var(--bg-surface) 100%);
    border: 1px solid var(--state-error);
}

.pg-verdict-legitimate {
    background: linear-gradient(135deg, rgba(61, 220, 151, 0.12) 0%, var(--bg-surface) 100%);
    border: 1px solid var(--state-success);
}

.pg-verdict-badge {
    font-family: var(--font-sans);
    font-size: 1.25rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    display: inline-block;
    padding: 0.4rem 1rem;
    border-radius: 6px;
    margin-bottom: 0.75rem;
}

.badge-phishing {
    background-color: var(--state-error);
    color: #FFFFFF;
}

.badge-legitimate {
    background-color: var(--state-success);
    color: #0B0E11;
}

.pg-url-display {
    font-family: var(--font-mono);
    font-size: 0.9rem;
    color: var(--text-muted);
    word-break: break-all;
    background-color: rgba(0, 0, 0, 0.3);
    padding: 0.5rem 0.75rem;
    border-radius: 6px;
    border: 1px solid var(--border-default);
}

/* Feature Item Row */
.pg-feat-row {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    padding: 0.85rem 0;
    border-bottom: 1px solid var(--border-default);
}

.pg-feat-row:last-child {
    border-bottom: none;
}

.pg-feat-name {
    font-family: var(--font-sans);
    font-weight: 600;
    font-size: 0.9rem;
    color: var(--text-primary);
}

.pg-feat-desc {
    font-family: var(--font-sans);
    font-size: 0.8rem;
    color: var(--text-muted);
    margin-top: 0.2rem;
}

.pg-feat-val {
    font-family: var(--font-mono);
    font-weight: 700;
    font-size: 0.9rem;
    color: var(--accent-secondary);
}
</style>
"""


def inject_custom_theme() -> None:
    """Inject centralized dark security-ops console stylesheet."""
    st.markdown(DARK_THEME_CSS, unsafe_allow_html=True)
