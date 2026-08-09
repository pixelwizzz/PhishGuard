"""Root Streamlit entry point for Cloud Deployments (Render, Streamlit Cloud, HF Spaces)."""

from __future__ import annotations

import os
import sys

# Ensure root directory is on sys.path
root_dir = os.path.dirname(os.path.abspath(__file__))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

import streamlit as st

from app.streamlit.api_client import analyze_url_via_api, check_api_health
from app.streamlit.components import (
    render_explanation_panel,
    render_header,
    render_risk_meter,
    render_verdict_card,
)
from app.streamlit.theme import inject_custom_theme

# Configure page settings
st.set_page_config(
    page_title="PhishGuard — Intelligent Phishing URL Detection",
    page_icon="🛡️",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Inject dark mode theme stylesheet
inject_custom_theme()

# Render header top bar
render_header()

# Dashboard subtitle & instructions
st.markdown(
    """
    <div style="margin-bottom: 1.5rem; color: var(--text-muted); font-size: 0.95rem;">
        Paste any link below for real-time lexical threat analysis and explainable AI risk scoring.
    </div>
    """,
    unsafe_allow_html=True,
)

# Input form section
url_input = st.text_input(
    label="URL to analyze",
    placeholder="e.g. http://login.paypal.security-verify.com/signin",
    key="url_input_field",
    label_visibility="collapsed",
)

submit_button = st.button("🔍 Analyze URL", key="analyze_submit_btn")

# Analysis execution trigger
if submit_button or (url_input and st.session_state.get("trigger_analysis")):
    clean_url = url_input.strip()

    if not clean_url:
        st.warning("Please enter a valid URL before submitting.")
    else:
        with st.spinner("Analyzing lexical signals via FastAPI inference engine..."):
            result, error_msg = analyze_url_via_api(clean_url)

        if error_msg:
            st.error(f"⚠️ Analysis Error: {error_msg}")
        elif result:
            # 1. Render primary verdict card
            render_verdict_card(result)

            # 2. Render Threat Tier Meter
            render_risk_meter(int(result.get("risk_score", 0)))

            # 3. Render Explainable AI Feature Breakdown Panel
            features = result.get("top_contributing_features", [])
            if features:
                render_explanation_panel(features)

# Backend status footnote
is_api_healthy = check_api_health()
status_color = "var(--state-success)" if is_api_healthy else "var(--state-error)"
status_text = "FastAPI Backend Online" if is_api_healthy else "In-Process Engine Online"

st.markdown(
    f"""
    <div style="margin-top: 3rem; text-align: center; font-size: 0.8rem; color: var(--text-muted);">
        System Status: <span style="color: {status_color}; font-weight: 600;">● {status_text}</span>
    </div>
    """,
    unsafe_allow_html=True,
)
