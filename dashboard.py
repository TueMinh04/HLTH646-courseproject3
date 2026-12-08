#!/usr/bin/env python3
"""
dashboard.py
HLTH 646M -- Course Project Part 3: Deliverable 2
One-Page Global Antimicrobial Resistance (AMR) Surveillance Dashboard

Author: Minh Vuong (Student ID: 21288373)
Course: HLTH 646M (Health Informatics)
Institution: School of Public Health Sciences, University of Waterloo
Academic Term: Fall 2026
"""

import streamlit as st  # type: ignore
import pandas as pd  # type: ignore
import dashboard_utils as utils

# -------------------------------------------------------------
# 1. STREAMLIT APPLICATION CONFIGURATION
# -------------------------------------------------------------
st.set_page_config(
    page_title="GLOBAL ANTIMICROBIAL RESISTANCE (AMR) SURVEILLANCE DASHBOARD",
    page_icon=":shield:",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# -------------------------------------------------------------
# 2. HIGH-DENSITY BI DASHBOARD CSS (POWER BI / TABLEAU STYLE)
# -------------------------------------------------------------
st.markdown("""
<style>
    /* 1. Eliminate Streamlit default header overlay that clips content */
    header[data-testid="stHeader"] {
        display: none !important;
        height: 0 !important;
    }
    #MainMenu, footer, .stDeployButton {
        display: none !important;
    }

    /* 2. Global Compact Page Styling & Font Sharpness */
    html, body, [class*="css"], .stMarkdown {
        -webkit-font-smoothing: antialiased !important;
        -moz-osx-font-smoothing: grayscale !important;
        text-rendering: optimizeLegibility !important;
    }
    .block-container {
        padding-top: 0.25rem !important;
        padding-bottom: 0.25rem !important;
        padding-left: 0.65rem !important;
        padding-right: 0.65rem !important;
        max-width: 1560px !important;
    }
    
    /* Minimize vertical spacing between Streamlit blocks */
    [data-testid="stVerticalBlock"] > div {
        gap: 0.18rem !important;
    }
    div[data-testid="stHorizontalBlock"] {
        gap: 0.35rem !important;
    }

    /* 3. Top Navigation / Header (Crisp White Title on Dark Navy) */
    .dash-header {
        background: linear-gradient(90deg, #101B34 0%, #1E293B 100%);
        border-radius: 6px;
        padding: 5px 12px;
        margin-bottom: 2px;
        min-height: 42px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 2px solid #2563EB;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }
    .dash-title-box {
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    .dash-title {
        font-size: 18px !important;
        font-weight: 800 !important;
        color: #FFFFFF !important;
        letter-spacing: 0.5px !important;
        text-transform: uppercase !important;
        margin: 0 !important;
        padding: 0 !important;
        line-height: 1.2 !important;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif !important;
    }
    .dash-subtitle {
        font-size: 10.5px !important;
        color: #CBD5E1 !important;
        margin: 1px 0 0 0 !important;
        padding: 0 !important;
        line-height: 1.2 !important;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif !important;
    }
    .dash-badge {
        background: rgba(37, 99, 235, 0.22) !important;
        border: 1px solid rgba(147, 197, 253, 0.4) !important;
        border-radius: 4px !important;
        padding: 3px 9px !important;
        font-size: 9.5px !important;
        color: #E2E8F0 !important;
        text-align: right !important;
        line-height: 1.25 !important;
        white-space: nowrap !important;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif !important;
    }
    .dash-badge b {
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }

    /* 4. Compact KPI Cards -- No Rigid Heights, No Ellipsis Clipping */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 6px;
        padding: 5px 9px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03);
        height: 56px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        margin-bottom: 1px;
        box-sizing: border-box;
        overflow: visible !important;
    }
    .kpi-1 { border-left: 4px solid #D97706; } /* Amber */
    .kpi-2 { border-left: 4px solid #059669; } /* Emerald */
    .kpi-3 { border-left: 4px solid #DC2626; } /* Crimson */
    .kpi-4 { border-left: 4px solid #2563EB; } /* Royal Blue */

    .kpi-title {
        font-size: 10px !important;
        font-weight: 800 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.3px !important;
        color: #64748B !important;
        margin: 0 !important;
        line-height: 1.15 !important;
        white-space: normal !important;
        overflow: visible !important;
    }
    .kpi-value-row {
        display: flex;
        align-items: baseline;
        gap: 5px;
        margin: 1px 0;
    }
    .kpi-value {
        font-size: 19px !important;
        font-weight: 800 !important;
        color: #0F172A !important;
        margin: 0 !important;
        line-height: 1.0 !important;
    }
    .kpi-sub {
        font-size: 9.5px !important;
        color: #64748B !important;
        margin: 0 !important;
        line-height: 1.2 !important;
        white-space: normal !important;
        overflow: visible !important;
    }

    /* 5. Chart Panels -- Crisp Headers & Compact Padding */
    .chart-panel {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 6px;
        padding: 3px 7px 0 7px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.02);
        margin-bottom: 1px;
    }
    .chart-panel-header {
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        padding-bottom: 1px;
        margin-bottom: 0;
        border-bottom: 1px solid #F1F5F9;
    }
    .chart-panel-title {
        font-size: 12px !important;
        line-height: 1.1;
    }
    .chart-panel-subtitle {
        font-size: 9px !important;
        color: #64748B !important;
        margin: 0 !important;
    }

    /* 6. Supporting Table Container */
    .table-panel {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 6px 6px 0 0;
        padding: 4px 8px 2px 8px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.02);
        margin-bottom: 0;
    }
    .evidence-table {
        margin: 0;
    }
    .table-footer {
        font-size: 8.5px !important;
        color: #64748B !important;
        margin-top: 2px !important;
        margin-bottom: 0 !important;
        line-height: 1.2 !important;
    }
    
    /* Compact radio selectors inside chart panel headers */
    div[data-testid="stRadio"] > div {
        flex-direction: row !important;
        gap: 6px !important;
        margin-top: -3px !important;
        margin-bottom: 0px !important;
    }
    div[data-testid="stRadio"] label {
        font-size: 9.5px !important;
        padding: 0 !important;
        color: #334155 !important;
        font-weight: 600 !important;
    }

    /* 7. Compact Bordered Switch Panels */
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 6px !important;
        border-color: #E2E8F0 !important;
        background: #FFFFFF;
        padding: 3px 7px 0 7px;
    }

    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stHorizontalBlock"] {
        align-items: center;
        min-height: 24px;
    }
</style>
""", unsafe_allow_html=True)


# -------------------------------------------------------------
# 3. COMPACT HEADER COMPONENT (CRISP WHITE TITLE ON DARK NAVY)
# -------------------------------------------------------------
st.markdown("""
<div class="dash-header">
    <div class="dash-title-box">
        <div class="dash-title" style="color: #FFFFFF !important; font-size: 18px; font-weight: 800;">
            GLOBAL ANTIMICROBIAL RESISTANCE (AMR) SURVEILLANCE DASHBOARD
        </div>
        <div class="dash-subtitle" style="color: #CBD5E1 !important; font-size: 10.5px;">
            Regional Resistance, Antibiotic Consumption &amp; Health-System Indicators | 2016-2023
        </div>
    </div>
    <div class="dash-badge">
        <b style="color: #FFFFFF !important;">HLTH 646M Course Project Part 3</b><br />
        Source: WHO GLASS 2025 | Murray et al. (2022) | University of Waterloo
    </div>
</div>
""", unsafe_allow_html=True)


# -------------------------------------------------------------
# 4. ROW 1: FOUR COMPACT KPI CARDS
# -------------------------------------------------------------
kpi_data = utils.load_one_page_kpis()

col_kpi1, col_kpi2, col_kpi3, col_kpi4 = st.columns(4)

with col_kpi1:
    st.markdown(f"""
    <div class="kpi-card kpi-1">
        <p class="kpi-title">{kpi_data['kpi1']['label']}</p>
        <div class="kpi-value-row">
            <span class="kpi-value">{kpi_data['kpi1']['value']}</span>
            <span style="font-size: 11.5px; font-weight: 700; color: #D97706;">({kpi_data['kpi1']['region']})</span>
        </div>
        <p class="kpi-sub">Africa (AFR) | 2023 GLASS surveillance</p>
    </div>
    """, unsafe_allow_html=True)

with col_kpi2:
    st.markdown(f"""
    <div class="kpi-card kpi-2">
        <p class="kpi-title">{kpi_data['kpi2']['label']}</p>
        <div class="kpi-value-row">
            <span class="kpi-value">{kpi_data['kpi2']['value']}</span>
            <span style="font-size: 11.5px; font-weight: 700; color: #059669;">({kpi_data['kpi2']['region']})</span>
        </div>
        <p class="kpi-sub">Western Pacific (WPR) | 2023 GLASS surveillance</p>
    </div>
    """, unsafe_allow_html=True)

with col_kpi3:
    st.markdown(f"""
    <div class="kpi-card kpi-3">
        <p class="kpi-title">{kpi_data['kpi3']['label']}</p>
        <div class="kpi-value-row">
            <span class="kpi-value">{kpi_data['kpi3']['value']}</span>
            <span style="font-size: 11px; font-weight: 700; color: #DC2626;">(Acinetobacter)</span>
        </div>
        <p class="kpi-sub">Acinetobacter spp. vs Imipenem (2016-2023)</p>
    </div>
    """, unsafe_allow_html=True)

with col_kpi4:
    st.markdown(f"""
    <div class="kpi-card kpi-4">
        <p class="kpi-title">{kpi_data['kpi4']['label']}</p>
        <div class="kpi-value-row">
            <span class="kpi-value">{kpi_data['kpi4']['value']}</span>
            <span style="font-size: 11px; font-weight: 700; color: #2563EB;">(Rank Correlation)</span>
        </div>
        <p class="kpi-sub">Spearman rank (n = 6 WHO regions, p = 0.019; non-causal)</p>
    </div>
    """, unsafe_allow_html=True)


# -------------------------------------------------------------
# 5. MAIN MOSAIC: TWO LARGE CHARTS
# -------------------------------------------------------------
df_regional_bsi = utils.load_one_page_regional_bsi()
df_trends = utils.load_one_page_longitudinal_trends()
df_change = utils.load_one_page_resistance_change()

row2_col1, row2_col2 = st.columns([1.06, 1.06], gap="small")

with row2_col1:
    st.markdown("""
    <div class="chart-panel">
        <div class="chart-panel-header">
            <h3 class="chart-panel-title">REGIONAL BSI RESISTANCE</h3>
            <span class="chart-panel-subtitle">Median resistance | 2023 GLASS</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    fig_bsi = utils.plot_one_page_regional_bsi(df_regional_bsi, height=210)
    st.plotly_chart(fig_bsi, use_container_width=True, config={"displayModeBar": False})

with row2_col2:
    with st.container(border=True):
        title_col, switch_col = st.columns([1.15, 1.85], gap="small")
        with title_col:
            st.markdown('<h3 class="chart-panel-title" style="margin:0; padding:2px 0 0 0;">GLOBAL RESISTANCE TRENDS</h3>', unsafe_allow_html=True)
        with switch_col:
            trend_view = st.radio(
                "Resistance Trend View",
                options=["Trajectories (2016–2023)", "Net Change (pp)"],
                horizontal=True,
                label_visibility="collapsed",
                key="trend_view_toggle"
            )

        if trend_view == "Trajectories (2016–2023)":
            fig_trends = utils.plot_one_page_trends(df_trends, height=210)
            st.plotly_chart(fig_trends, use_container_width=True, config={"displayModeBar": False})
        else:
            fig_change = utils.plot_one_page_resistance_change(df_change, height=210)
            st.plotly_chart(fig_change, use_container_width=True, config={"displayModeBar": False})


# -------------------------------------------------------------
# 6. SUPPORTING MOSAIC: CONSUMPTION & UHC RELATIONSHIP
# -------------------------------------------------------------
df_consumption = utils.load_one_page_consumption()
df_scatter = utils.load_one_page_scatter_data()
df_aware = utils.load_one_page_aware_composition()

row3_col1, row3_col2 = st.columns([1.06, 1.06], gap="small")

with row3_col1:
    with st.container(border=True):
        title_col, switch_col = st.columns([1.25, 1.75], gap="small")
        with title_col:
            st.markdown('<h3 class="chart-panel-title" style="margin:0; padding:2px 0 0 0;">REGIONAL ANTIBIOTIC CONSUMPTION</h3>', unsafe_allow_html=True)
        with switch_col:
            consumption_view = st.radio(
                "Antibiotic Consumption View",
                options=["Volume (DDD)", "AWaRe Mix (%)"],
                horizontal=True,
                label_visibility="collapsed",
                key="consumption_view_toggle"
            )

        if consumption_view == "Volume (DDD)":
            fig_consumption = utils.plot_one_page_consumption(df_consumption, height=205)
            st.plotly_chart(fig_consumption, use_container_width=True, config={"displayModeBar": False})
        else:
            fig_aware = utils.plot_one_page_aware_composition(df_aware, height=205)
            st.plotly_chart(fig_aware, use_container_width=True, config={"displayModeBar": False})

with row3_col2:
    st.markdown("""
    <div class="chart-panel">
        <div class="chart-panel-header">
            <h3 class="chart-panel-title">UHC COVERAGE VS. RESISTANCE</h3>
            <span class="chart-panel-subtitle">Exploratory association; non-causal</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    fig_scatter = utils.plot_one_page_scatter(df_scatter, height=205)
    st.plotly_chart(fig_scatter, use_container_width=True, config={"displayModeBar": False})


# -------------------------------------------------------------
# 7. COMPACT REGIONAL EVIDENCE TABLE
# -------------------------------------------------------------
df_table = utils.load_one_page_supporting_table()

display_df = pd.DataFrame({
    "WHO Region": df_table["WHO Region"],
    "BSI Resistance (%)": df_table["Median BSI Resistance (%)"].apply(lambda x: f"{x:.1f}%"),
    "Consumption (DDD/1k/day)": df_table["Antibiotic Consumption (DDD/1,000/day)"].apply(lambda x: f"{x:.1f}"),
    "UHC Index (2021)": df_table["UHC Service Coverage Index (2021)"].apply(lambda x: f"{x:.1f}"),
    "Reporting Countries": df_table["Reporting Countries (GLASS Surveillance)"].astype(int)
})

st.markdown("""
<div class="table-panel evidence-table">
    <div class="chart-panel-header" style="margin-bottom: 0;">
        <h3 class="chart-panel-title">REGIONAL EVIDENCE TABLE</h3>
        <span class="chart-panel-subtitle">6 WHO regions | exact validated values</span>
    </div>
</div>
""", unsafe_allow_html=True)

st.dataframe(
    display_df,
    hide_index=True,
    use_container_width=True,
    height=218
)

st.markdown("""
<p class="table-footer">
    Reported resistance is the regional median across monitored BSI pathogens. Consumption: DDD/1,000 people/day. UHC: 2021 coverage index. Spearman ρ = −0.89 (n = 6 WHO regions; p = 0.019) is an exploratory ecological association, not a causal estimate.
</p>
""", unsafe_allow_html=True)


# -------------------------------------------------------------
# 8. COLLAPSED SIDEBAR: PROJECT CONTEXT & ACADEMIC AUDIT TRAIL
# -------------------------------------------------------------
with st.sidebar:
    st.markdown("### HLTH 646M Project Info")
    st.markdown("""
    **Student:** Minh Vuong (ID: 21288373)  
    **Course:** HLTH 646M Health Informatics  
    **Institution:** University of Waterloo  
    **Term:** Fall 2026  
    
    ---
    **System Status:**
    - Database: `database/amr_database.db`
    - Foreign Keys: Active (`PRAGMA foreign_keys = ON`)
    - Schema: 10 Relational Tables (Star Schema)
    - Records: 137 verified rows
    
    ---
    **Reading Order:**
    1. **Summary KPIs** (Top headlines)
    2. **Regional & Trend Charts** (Primary AMR burden)
    3. **Relationship Visuals** (Consumption volume/AWaRe mix & UHC)
    4. **Supporting Matrix** (Auditable tabular evidence)
    """)
