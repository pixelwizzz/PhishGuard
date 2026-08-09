"""Reusable UI rendering components for PhishGuard Streamlit dashboard."""

from __future__ import annotations

from typing import Any
import streamlit as st


def render_header() -> None:
    """Render top console header bar."""
    st.markdown(
        """
        <div class="pg-header">
            <div class="pg-header-title">
                <span>🛡️</span> PhishGuard
            </div>
            <div class="pg-header-badge">
                LIVE INFERENCE ENGINE v1.0
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_verdict_card(result: dict[str, Any]) -> None:
    """Render verdict card containing prediction verdict, confidence, and URL.

    Args:
        result: Analysis response dictionary from API.
    """
    verdict = result.get("verdict", "unknown").lower()
    url = result.get("url", "")
    confidence = float(result.get("confidence", 0.0)) * 100
    risk_score = int(result.get("risk_score", 0))

    is_phishing = verdict == "phishing"
    card_class = "pg-verdict-phishing" if is_phishing else "pg-verdict-legitimate"
    badge_class = "badge-phishing" if is_phishing else "badge-legitimate"
    verdict_text = "⚠️ HIGH RISK — PHISHING DETECTED" if is_phishing else "✅ LEGITIMATE — LOW RISK"

    st.markdown(
        f"""
        <div class="pg-card {card_class}">
            <div class="pg-verdict-badge {badge_class}">
                {verdict_text}
            </div>
            <div style="margin-top: 0.5rem; margin-bottom: 1rem;">
                <span style="color: var(--text-muted); font-size: 0.85rem; font-weight: 500;">TARGET URL:</span>
                <div class="pg-url-display">{url}</div>
            </div>
            <div style="display: flex; gap: 2rem; margin-top: 1rem;">
                <div>
                    <span style="color: var(--text-muted); font-size: 0.8rem; text-transform: uppercase;">Confidence Level</span>
                    <div style="font-family: var(--font-mono); font-size: 1.4rem; font-weight: 700; color: var(--text-primary);">
                        {confidence:.1f}%
                    </div>
                </div>
                <div>
                    <span style="color: var(--text-muted); font-size: 0.8rem; text-transform: uppercase;">Risk Score</span>
                    <div style="font-family: var(--font-mono); font-size: 1.4rem; font-weight: 700; color: {'var(--state-error)' if is_phishing else 'var(--state-success)'};">
                        {risk_score} / 100
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_risk_meter(risk_score: int) -> None:
    """Render threat tier visual meter.

    Args:
        risk_score: Score from 0 to 100.
    """
    st.markdown(
        """
        <div style="margin-bottom: 0.5rem; font-size: 0.9rem; font-weight: 600; color: var(--text-primary);">
            Threat Tier Meter
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Use native Streamlit progress bar styled appropriately
    st.progress(risk_score / 100.0)


def render_explanation_panel(features: list[dict[str, Any]]) -> None:
    """Render explainable AI breakdown panel listing key contributing features.

    Args:
        features: List of feature explanation dictionaries.
    """
    st.markdown(
        """
        <div class="pg-card-alt">
            <div style="font-size: 1.05rem; font-weight: 700; color: var(--text-primary); margin-bottom: 0.25rem;">
                🔍 Explainable AI Feature Breakdown
            </div>
            <div style="font-size: 0.82rem; color: var(--text-muted); margin-bottom: 1.25rem;">
                Key structural URL signals that influenced the classification decision:
            </div>
        """,
        unsafe_allow_html=True,
    )

    rows_html = ""
    for feat in features:
        name = feat.get("name", feat.get("feature_id", ""))
        val = feat.get("value", "")
        exp = feat.get("explanation", "")
        contrib = feat.get("contribution_type", "neutral")

        color = (
            "var(--state-error)"
            if contrib == "phishing_risk"
            else "var(--state-success)"
            if contrib == "legitimate_indicator"
            else "var(--accent-secondary)"
        )

        rows_html += f"""
        <div class="pg-feat-row">
            <div>
                <div class="pg-feat-name">{name}</div>
                <div class="pg-feat-desc">{exp}</div>
            </div>
            <div class="pg-feat-val" style="color: {color};">
                {val}
            </div>
        </div>
        """

    st.markdown(rows_html + "</div>", unsafe_allow_html=True)
