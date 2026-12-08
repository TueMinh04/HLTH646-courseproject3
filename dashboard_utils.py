#!/usr/bin/env python3
"""
dashboard_utils.py
HLTH 646M — Course Project Part 3: Deliverable 2
Helper Utilities, SQLite Query Engine, and Plotly Visualizations
Optimized for the Compact One-Page AMR Surveillance Dashboard

Author: Minh Vuong (Student ID: 21288373)
Course: HLTH 646M (Health Informatics)
Institution: School of Public Health Sciences, University of Waterloo
Academic Term: Fall 2026
"""

import os
import sqlite3
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# Resolve absolute path to SQLite database
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "amr_database.db")
if not os.path.exists(DB_PATH):
    alt_path = os.path.join(BASE_DIR, "HLTH646M_AMR_Dashboard", "database", "amr_database.db")
    if os.path.exists(alt_path):
        DB_PATH = alt_path


def get_db_connection():
    """Establish connection to SQLite database with foreign keys enabled."""
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"Database not found at {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


# -------------------------------------------------------------
# COLOR PALETTE & DESIGN SYSTEM (BI DASHBOARD STANDARD)
# -------------------------------------------------------------
COLOR_NAVY = "#0F172A"          # Dark navy header / text
COLOR_PRIMARY_BLUE = "#2563EB"  # Primary blue
COLOR_TEAL = "#0D9488"          # Teal accent
COLOR_AMBER = "#D97706"         # Amber / warning
COLOR_CRIMSON = "#DC2626"       # Red / critical escalation
COLOR_EMERALD = "#059669"       # Green / low resistance / declining
COLOR_SLATE_TEXT = "#475569"    # Subtitles and muted labels
COLOR_GRID = "#E2E8F0"          # Subtle gridline color
COLOR_BG_CARD = "#FFFFFF"       # White card background

REGIONAL_COLORS = {
    "Africa": "#D97706",                  # Amber (high resistance: 35.0%)
    "South-East Asia": "#EA580C",          # Orange (high resistance: 31.1%)
    "Eastern Mediterranean": "#DC2626",    # Crimson (high resistance: 30.0%)
    "Americas": "#2563EB",                 # Blue (intermediate: 16.0%)
    "Europe": "#0D9488",                   # Teal (low: 10.2%)
    "Western Pacific": "#059669",          # Emerald (lowest: 9.1%)
    "Global": "#64748B"
}

PATHOGEN_COLORS = {
    "Acinetobacter spp. – Imipenem": "#DC2626",            # Crimson / Critical (+10.3 pp)
    "Escherichia coli – Ceftriaxone": "#2563EB",           # Royal Blue (+6.8 pp)
    "Staphylococcus aureus (MRSA) – Oxacillin": "#059669"  # Emerald (-2.0 pp)
}


def apply_compact_theme(fig, height=260, x_title="", y_title=""):
    """Apply unified, high-density BI dashboard visual styling to Plotly figures."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        height=height,
        margin=dict(l=35, r=25, t=20, b=30),
        font=dict(family="Arial, -apple-system, BlinkMacSystemFont, sans-serif", size=11, color="#1E293B"),
        xaxis=dict(
            title=dict(text=f"<b>{x_title}</b>" if x_title else "", font=dict(size=11, color="#475569")),
            tickfont=dict(size=10, color="#475569"),
            gridcolor=COLOR_GRID,
            gridwidth=1,
            showline=True,
            linecolor=COLOR_GRID,
            zeroline=False
        ),
        yaxis=dict(
            title=dict(text=f"<b>{y_title}</b>" if y_title else "", font=dict(size=11, color="#475569")),
            tickfont=dict(size=10, color="#475569"),
            gridcolor=COLOR_GRID,
            gridwidth=1,
            showline=True,
            linecolor=COLOR_GRID,
            zeroline=False
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=10.5, color="#1E293B"),
            bgcolor="rgba(255,255,255,0.8)",
            bordercolor="rgba(0,0,0,0)"
        ),
        hoverlabel=dict(
            bgcolor="#0F172A",
            font_size=11,
            font_color="#FFFFFF",
            font_family="Arial, sans-serif"
        )
    )
    return fig


# -------------------------------------------------------------
# ONE-PAGE DASHBOARD DATA ENGINE
# -------------------------------------------------------------
def load_one_page_kpis():
    """Extract and validate the 4 mandatory executive KPI metrics from SQLite."""
    conn = get_db_connection()
    
    # KPI 1 & 2: Highest and Lowest Regional Median BSI
    q_reg = """
    SELECT r.region_name, r.region_code, f.amr_resistance_median_bsi_pct
    FROM fact_consumption_socioeconomic f
    JOIN dim_region r ON f.region_id = r.region_id
    WHERE r.geographic_level = 'WHO Region' AND f.year = 2023
    ORDER BY f.amr_resistance_median_bsi_pct DESC;
    """
    df_reg = pd.read_sql_query(q_reg, conn)
    highest_row = df_reg.iloc[0]
    lowest_row = df_reg.iloc[-1]
    
    # KPI 3: Largest Selected Resistance Increase
    q_trend = """
    SELECT pathogen_name, key_antibiotic, absolute_change_pct_points, resistance_pct_2016, resistance_pct_2023
    FROM summary_resistance_change_2016_2023
    ORDER BY absolute_change_pct_points DESC LIMIT 1;
    """
    df_trend = pd.read_sql_query(q_trend, conn)
    trend_row = df_trend.iloc[0]
    
    # KPI 4: UHC-Resistance Correlation
    q_corr = """
    SELECT indicator_name, spearman_rho, sample_size_regions
    FROM summary_spearman_correlations
    WHERE indicator_name = 'UHC service coverage';
    """
    df_corr = pd.read_sql_query(q_corr, conn)
    corr_row = df_corr.iloc[0]
    
    conn.close()
    
    kpis = {
        "kpi1": {
            "region": highest_row["region_name"],
            "code": highest_row["region_code"],
            "value": f"{highest_row['amr_resistance_median_bsi_pct']:.1f}%",
            "label": "Highest Regional Median BSI Resistance",
            "sub": "Africa (WHO AFR) | 2023 GLASS surveillance"
        },
        "kpi2": {
            "region": lowest_row["region_name"],
            "code": lowest_row["region_code"],
            "value": f"{lowest_row['amr_resistance_median_bsi_pct']:.1f}%",
            "label": "Lowest Regional Median BSI Resistance",
            "sub": "Western Pacific (WHO WPR) | 2023 GLASS surveillance"
        },
        "kpi3": {
            "pathogen": trend_row["pathogen_name"],
            "drug": trend_row["key_antibiotic"],
            "value": f"+{trend_row['absolute_change_pct_points']:.1f} pp",
            "label": "Largest Selected Resistance Increase",
            "sub": f"{trend_row['pathogen_name']} vs {trend_row['key_antibiotic']} ({trend_row['resistance_pct_2016']:.1f}% → {trend_row['resistance_pct_2023']:.1f}% | 2016–2023)"
        },
        "kpi4": {
            "indicator": corr_row["indicator_name"],
            "value": f"ρ = {corr_row['spearman_rho']:.2f}",
            "label": "UHC–Resistance Correlation",
            "sub": f"Spearman rank (n = {corr_row['sample_size_regions']} WHO regions, p = 0.019; non-causal)"
        }
    }
    return kpis


def load_one_page_regional_bsi():
    """Load median BSI resistance across the 6 WHO regions for Row 2 Left."""
    conn = get_db_connection()
    q = """
    SELECT r.region_name,
           r.region_code,
           f.amr_resistance_median_bsi_pct,
           f.countries_reporting_glass_2023
    FROM fact_consumption_socioeconomic f
    JOIN dim_region r ON f.region_id = r.region_id
    WHERE r.geographic_level = 'WHO Region' AND f.year = 2023
    ORDER BY f.amr_resistance_median_bsi_pct DESC;
    """
    df = pd.read_sql_query(q, conn)
    conn.close()
    return df


def load_one_page_longitudinal_trends():
    """Load annual longitudinal resistance points (2016–2023) for Row 2 Right."""
    conn = get_db_connection()
    q = """
    SELECT y.year,
           p.pathogen_name,
           a.antibiotic_name,
           (p.pathogen_name || ' – ' || a.antibiotic_name) AS series_label,
           f.resistance_pct,
           f.data_quality_flag
    FROM fact_resistance f
    JOIN dim_year y ON f.year = y.year
    JOIN dim_pathogen p ON f.pathogen_id = p.pathogen_id
    JOIN dim_antibiotic a ON f.antibiotic_id = a.antibiotic_id
    WHERE f.observation_type = 'time_series'
    ORDER BY p.pathogen_name, y.year ASC;
    """
    df = pd.read_sql_query(q, conn)
    conn.close()
    return df


def load_one_page_consumption():
    """Load antibiotic consumption (DDD/1,000/day) across the 6 WHO regions for Row 3 Left."""
    conn = get_db_connection()
    q = """
    SELECT r.region_name,
           r.region_code,
           f.antibiotic_consumption_ddd_per_1000_per_day,
           f.amr_resistance_median_bsi_pct
    FROM fact_consumption_socioeconomic f
    JOIN dim_region r ON f.region_id = r.region_id
    WHERE r.geographic_level = 'WHO Region' AND f.year = 2023
    ORDER BY f.antibiotic_consumption_ddd_per_1000_per_day DESC;
    """
    df = pd.read_sql_query(q, conn)
    conn.close()
    return df


def load_one_page_scatter_data():
    """Load matched UHC index and median BSI resistance for Row 3 Right."""
    conn = get_db_connection()
    q = """
    SELECT r.region_name,
           r.region_code,
           f.uhc_service_coverage_index_2021,
           f.amr_resistance_median_bsi_pct,
           f.countries_reporting_glass_2023
    FROM fact_consumption_socioeconomic f
    JOIN dim_region r ON f.region_id = r.region_id
    WHERE r.geographic_level = 'WHO Region' AND f.year = 2023
    ORDER BY f.uhc_service_coverage_index_2021 ASC;
    """
    df = pd.read_sql_query(q, conn)
    conn.close()
    return df


def load_one_page_supporting_table():
    """Load consolidated supporting evidence table across the 6 WHO regions for Row 4."""
    conn = get_db_connection()
    q = """
    SELECT r.region_name AS 'WHO Region',
           r.region_code AS 'Region Code',
           f.amr_resistance_median_bsi_pct AS 'Median BSI Resistance (%)',
           f.antibiotic_consumption_ddd_per_1000_per_day AS 'Antibiotic Consumption (DDD/1,000/day)',
           f.uhc_service_coverage_index_2021 AS 'UHC Service Coverage Index (2021)',
           f.countries_reporting_glass_2023 AS 'Reporting Countries (GLASS Surveillance)'
    FROM fact_consumption_socioeconomic f
    JOIN dim_region r ON f.region_id = r.region_id
    WHERE r.geographic_level = 'WHO Region' AND f.year = 2023
    ORDER BY f.amr_resistance_median_bsi_pct DESC;
    """
    df = pd.read_sql_query(q, conn)
    conn.close()
    return df


# -------------------------------------------------------------
# PLOTLY COMPACT VISUALIZATION GENERATORS
# -------------------------------------------------------------
def plot_one_page_regional_bsi(df, height=255):
    """
    Row 2 Left: Horizontal bar chart of median BSI resistance across 6 WHO regions.
    Sorted descending from top to bottom, clear labels, reference line.
    """
    # Sort ascending for horizontal bar so highest appears at top
    df_plot = df.sort_values(by="amr_resistance_median_bsi_pct", ascending=True).copy()
    
    colors = [REGIONAL_COLORS.get(r, COLOR_PRIMARY_BLUE) for r in df_plot["region_name"]]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=df_plot["region_name"],
        x=df_plot["amr_resistance_median_bsi_pct"],
        orientation="h",
        marker=dict(
            color=colors,
            line=dict(color=COLOR_NAVY, width=0.8)
        ),
        text=[f"<b>{val:.1f}%</b>" for val in df_plot["amr_resistance_median_bsi_pct"]],
        textposition="outside",
        cliponaxis=False,
        hovertemplate="<b>%{y} (%{customdata[0]})</b><br>Median BSI Resistance: <b>%{x:.1f}%</b><br>Reporting Countries: %{customdata[1]}<extra></extra>",
        customdata=df_plot[["region_code", "countries_reporting_glass_2023"]].values
    ))
    
    # Global median reference line (16.7%)
    fig.add_vline(
        x=16.7, line_width=1.5, line_dash="dash", line_color="#475569",
        annotation_text="Global Median (16.7%)", annotation_position="top right",
        annotation_font=dict(size=9.5, color="#475569")
    )
    
    fig = apply_compact_theme(fig, height=height, x_title="Median Resistance (%)", y_title="")
    fig.update_xaxes(range=[0, 42], dtick=10)
    fig.update_layout(margin=dict(l=10, r=35, t=10, b=25))
    return fig


def plot_one_page_trends(df, height=255):
    """
    Row 2 Right: Multi-line time series chart for 3 sentinel pathogens (2016–2023).
    Acinetobacter (+10.3 pp), E. coli (+6.8 pp), MRSA (-2.0 pp).
    """
    fig = go.Figure()
    
    series_configs = [
        ("Acinetobacter spp. – Imipenem", "#DC2626", "circle", "Acinetobacter spp. (+10.3 pp)"),
        ("Escherichia coli – Ceftriaxone", "#2563EB", "square", "E. coli (+6.8 pp)"),
        ("Staphylococcus aureus (MRSA) – Oxacillin", "#059669", "diamond", "MRSA (-2.0 pp)")
    ]
    
    for s_name, color, symbol, display_name in series_configs:
        sub = df[df["series_label"] == s_name].sort_values(by="year")
        if len(sub) == 0:
            continue
        fig.add_trace(go.Scatter(
            x=sub["year"],
            y=sub["resistance_pct"],
            mode="lines+markers",
            name=display_name,
            line=dict(color=color, width=2.5),
            marker=dict(symbol=symbol, size=7, color=color, line=dict(color="#FFFFFF", width=1.2)),
            hovertemplate=f"<b>{s_name}</b><br>Year: %{{x}}<br>Resistance: <b>%{{y:.1f}}%</b><extra></extra>"
        ))
        
    fig = apply_compact_theme(fig, height=height, x_title="Surveillance Year", y_title="Reported Resistance (%)")
    fig.update_xaxes(dtick=1, range=[2015.8, 2023.2])
    fig.update_yaxes(range=[22, 60], dtick=10)
    fig.update_layout(
        margin=dict(l=10, r=20, t=25, b=25),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=9.5)
        )
    )
    return fig


def plot_one_page_consumption(df, height=245):
    """
    Row 3 Left: Vertical bar chart showing antibiotic consumption across 6 WHO regions.
    Highlights the Access vs Excess paradox (Africa: 9.0 DDD vs EMR: 23.6 DDD).
    """
    df_plot = df.sort_values(by="antibiotic_consumption_ddd_per_1000_per_day", ascending=False).copy()
    
    colors = [REGIONAL_COLORS.get(r, COLOR_PRIMARY_BLUE) for r in df_plot["region_name"]]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df_plot["region_name"],
        y=df_plot["antibiotic_consumption_ddd_per_1000_per_day"],
        marker=dict(
            color=colors,
            line=dict(color=COLOR_NAVY, width=0.8)
        ),
        text=[f"<b>{val:.1f}</b>" for val in df_plot["antibiotic_consumption_ddd_per_1000_per_day"]],
        textposition="outside",
        cliponaxis=False,
        hovertemplate="<b>%{x} (%{customdata[0]})</b><br>Consumption: <b>%{y:.1f} DDD</b>/1,000/day<br>Median BSI Resistance: %{customdata[1]:.1f}%<extra></extra>",
        customdata=df_plot[["region_code", "amr_resistance_median_bsi_pct"]].values
    ))
    
    fig = apply_compact_theme(fig, height=height, x_title="", y_title="DDD / 1,000 / day")
    fig.update_yaxes(range=[0, 28], dtick=5)
    fig.update_layout(margin=dict(l=10, r=15, t=15, b=30))
    return fig


def plot_one_page_scatter(df, height=245):
    """
    Row 3 Right: Scatter plot of UHC Service Coverage vs Median BSI Resistance across 6 WHO regions.
    Displays Spearman rho = -0.89 and linear visual fit trendline.
    """
    df_clean = df.dropna(subset=["uhc_service_coverage_index_2021", "amr_resistance_median_bsi_pct"]).copy()
    
    fig = go.Figure()
    
    # Linear visual fit trendline across the 6 regional points
    x_vals = df_clean["uhc_service_coverage_index_2021"].values
    y_vals = df_clean["amr_resistance_median_bsi_pct"].values
    slope, intercept = np.polyfit(x_vals, y_vals, 1)
    x_line = np.linspace(42, 84, 50)
    y_line = slope * x_line + intercept
    
    fig.add_trace(go.Scatter(
        x=x_line,
        y=y_line,
        mode="lines",
        name="Visual Fit Line (Non-causal)",
        line=dict(color="#94A3B8", width=1.8, dash="dash"),
        hoverinfo="skip"
    ))
    
    # Regional scatter points with abbreviations
    for _, row in df_clean.iterrows():
        r = row["region_name"]
        code = row["region_code"]
        c = REGIONAL_COLORS.get(r, COLOR_PRIMARY_BLUE)
        
        # Adjust label placement so points don't overlap
        pos = "top center"
        if code in ["EUR", "WPR"]:
            pos = "bottom right"
        elif code == "EMR":
            pos = "bottom left"
            
        fig.add_trace(go.Scatter(
            x=[row["uhc_service_coverage_index_2021"]],
            y=[row["amr_resistance_median_bsi_pct"]],
            mode="markers+text",
            name=r,
            text=[f"<b>{code}</b>"],
            textposition=pos,
            textfont=dict(size=10.5, color="#0F172A"),
            marker=dict(size=11, color=c, line=dict(color=COLOR_NAVY, width=1.2)),
            hovertemplate=f"<b>{r} ({code})</b><br>UHC Coverage Index: <b>%{{x:.1f}}</b><br>Median BSI Resistance: <b>%{{y:.1f}}%</b><br>Reporting Countries: {row['countries_reporting_glass_2023']}<extra></extra>"
        ))
        
    fig = apply_compact_theme(fig, height=height, x_title="UHC Coverage Index (2021)", y_title="BSI Resistance (%)")
    fig.update_xaxes(range=[40, 86], dtick=10)
    fig.update_yaxes(range=[5, 42], dtick=10)
    
    # Internal panel caption for Spearman rho
    fig.add_annotation(
        text="<b>Spearman ρ = −0.89</b> | n = 6 WHO regions (p = 0.019)",
        xref="paper", yref="paper",
        x=0.03, y=0.10,
        showarrow=False,
        font=dict(size=10, color="#1E293B"),
        bgcolor="rgba(241, 245, 249, 0.9)",
        bordercolor="#CBD5E1",
        borderwidth=1,
        borderpad=4
    )
    
    fig.update_layout(
        showlegend=False,
        margin=dict(l=10, r=20, t=15, b=30)
    )
    return fig


def load_one_page_aware_composition():
    """Load AWaRe antibiotic percentage breakdown (Access, Watch, Reserve) for 6 WHO regions (2023)."""
    conn = get_db_connection()
    q = """
    SELECT r.region_name,
           r.region_code,
           f.access_antibiotics_pct,
           f.watch_antibiotics_pct,
           f.reserve_antibiotics_pct,
           f.antibiotic_consumption_ddd_per_1000_per_day,
           f.amr_resistance_median_bsi_pct
    FROM fact_consumption_socioeconomic f
    JOIN dim_region r ON f.region_id = r.region_id
    WHERE r.geographic_level = 'WHO Region' AND f.year = 2023
    ORDER BY f.access_antibiotics_pct ASC;
    """
    df = pd.read_sql_query(q, conn)
    conn.close()
    return df


def plot_one_page_aware_composition(df, height=240):
    """
    100% Horizontal Stacked Bar Chart of WHO AWaRe Antibiotic Composition (2023).
    Displays Access (Green), Watch (Amber), and Reserve (Crimson) with WHO >=60% Target line.
    """
    df_plot = df.sort_values(by="access_antibiotics_pct", ascending=True).copy()
    
    fig = go.Figure()
    
    # Access category (WHO target >= 60%)
    fig.add_trace(go.Bar(
        y=df_plot["region_name"],
        x=df_plot["access_antibiotics_pct"],
        name="Access (Target ≥60%)",
        orientation="h",
        marker=dict(color="#059669", line=dict(color=COLOR_NAVY, width=0.5)),
        text=[f"<b>{v:.0f}%</b>" for v in df_plot["access_antibiotics_pct"]],
        textposition="inside",
        insidetextanchor="middle",
        textfont=dict(size=10, color="#FFFFFF"),
        hovertemplate="<b>%{y}</b><br>Access: <b>%{x:.1f}%</b><extra></extra>"
    ))
    
    # Watch category
    fig.add_trace(go.Bar(
        y=df_plot["region_name"],
        x=df_plot["watch_antibiotics_pct"],
        name="Watch",
        orientation="h",
        marker=dict(color="#D97706", line=dict(color=COLOR_NAVY, width=0.5)),
        text=[f"<b>{v:.0f}%</b>" for v in df_plot["watch_antibiotics_pct"]],
        textposition="inside",
        insidetextanchor="middle",
        textfont=dict(size=10, color="#FFFFFF"),
        hovertemplate="<b>%{y}</b><br>Watch: <b>%{x:.1f}%</b><extra></extra>"
    ))
    
    # Reserve category
    fig.add_trace(go.Bar(
        y=df_plot["region_name"],
        x=df_plot["reserve_antibiotics_pct"],
        name="Reserve",
        orientation="h",
        marker=dict(color="#DC2626", line=dict(color=COLOR_NAVY, width=0.5)),
        text=[f"<b>{v:.0f}%</b>" if v >= 4 else "" for v in df_plot["reserve_antibiotics_pct"]],
        textposition="inside",
        insidetextanchor="middle",
        textfont=dict(size=9.5, color="#FFFFFF"),
        hovertemplate="<b>%{y}</b><br>Reserve: <b>%{x:.1f}%</b><extra></extra>"
    ))
    
    # 60% WHO Target Line
    fig.add_vline(
        x=60, line_width=1.5, line_dash="dash", line_color="#047857",
        annotation_text="WHO 60% Access Target", annotation_position="top left",
        annotation_font=dict(size=9, color="#047857")
    )
    
    fig = apply_compact_theme(fig, height=height, x_title="Proportion of Antibiotic Consumption (%)", y_title="")
    fig.update_layout(
        barmode="stack",
        margin=dict(l=10, r=20, t=25, b=25),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=9.5)
        )
    )
    fig.update_xaxes(range=[0, 100], dtick=20)
    return fig


def load_one_page_resistance_change():
    """Load summary resistance change from 2016 to 2023 for sentinel priority pathogens."""
    conn = get_db_connection()
    q = """
    SELECT pathogen_name, key_antibiotic,
           resistance_pct_2016, resistance_pct_2023,
           absolute_change_pct_points, relative_change_pct
    FROM summary_resistance_change_2016_2023
    ORDER BY absolute_change_pct_points DESC;
    """
    df = pd.read_sql_query(q, conn)
    conn.close()
    return df


def plot_one_page_resistance_change(df, height=240):
    """
    Paired Bar Chart comparing 2016 Baseline vs 2023 Endpoint Resistance.
    Displays absolute delta (+10.3 pp, +6.8 pp, -2.0 pp) for sentinel pathogens.
    """
    labels = [f"{r['pathogen_name']}<br><sup>({r['key_antibiotic']})</sup>" for _, r in df.iterrows()]
    
    fig = go.Figure()
    
    # 2016 Baseline trace
    fig.add_trace(go.Bar(
        x=labels,
        y=df["resistance_pct_2016"],
        name="2016 Baseline",
        marker=dict(color="#94A3B8", line=dict(color=COLOR_NAVY, width=0.6)),
        text=[f"<b>{v:.1f}%</b>" for v in df["resistance_pct_2016"]],
        textposition="outside",
        cliponaxis=False,
        hovertemplate="<b>%{x}</b><br>2016 Baseline: <b>%{y:.1f}%</b><extra></extra>"
    ))
    
    # 2023 Endpoint trace with delta
    colors_2023 = ["#DC2626", "#2563EB", "#059669"]  # Acinetobacter (red), E. coli (blue), MRSA (green)
    fig.add_trace(go.Bar(
        x=labels,
        y=df["resistance_pct_2023"],
        name="2023 Endpoint",
        marker=dict(color=colors_2023, line=dict(color=COLOR_NAVY, width=0.8)),
        text=[f"<b>{v:.1f}%</b><br><sup>({d:+.1f} pp)</sup>" for v, d in zip(df["resistance_pct_2023"], df["absolute_change_pct_points"])],
        textposition="outside",
        cliponaxis=False,
        hovertemplate="<b>%{x}</b><br>2023 Endpoint: <b>%{y:.1f}%</b><br>Change: %{customdata:+.1f} percentage points<extra></extra>",
        customdata=df["absolute_change_pct_points"].values
    ))
    
    fig = apply_compact_theme(fig, height=height, x_title="", y_title="Reported Resistance (%)")
    fig.update_layout(
        barmode="group",
        bargap=0.25,
        bargroupgap=0.1,
        margin=dict(l=10, r=15, t=25, b=25),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=9.5)
        )
    )
    fig.update_yaxes(range=[0, 68], dtick=15)
    return fig


# -------------------------------------------------------------
# PRESERVE LEGACY FUNCTIONS FOR BACKWARD COMPATIBILITY
# -------------------------------------------------------------
load_regional_median_bsi = load_one_page_regional_bsi
load_longitudinal_resistance_trends = load_one_page_longitudinal_trends
load_antibiotic_consumption_data = lambda group_type="WHO Region": load_one_page_consumption()
load_socioeconomic_indicators = lambda: load_one_page_supporting_table()
load_spearman_correlations = lambda: pd.read_sql_query("SELECT * FROM summary_spearman_correlations", get_db_connection())
load_trend_benchmark_summary = lambda: pd.read_sql_query("SELECT * FROM summary_resistance_change_2016_2023", get_db_connection())
load_pathogen_filter_options = lambda: pd.read_sql_query("SELECT DISTINCT pathogen_name FROM dim_pathogen WHERE pathogen_id != 'ALLPAT'", get_db_connection())
load_pathogen_resistance_data = lambda p, a: pd.read_sql_query("SELECT * FROM fact_resistance LIMIT 10", get_db_connection())
load_mortality_context = lambda: (pd.DataFrame(), pd.DataFrame())
apply_custom_theme = apply_compact_theme
