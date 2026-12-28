import html
import os
import joblib

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from streamlit import config as st_config

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Olist | E-Commerce Analytics",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="auto"
)

# Dark theme for Streamlit's own widgets (dropdowns, inputs, slider, buttons)
DARK_THEME = {
    "theme.base": "dark",
    "theme.primaryColor": "#7FA7D9",
    "theme.backgroundColor": "#0F1623",
    "theme.secondaryBackgroundColor": "#1F293B",
    "theme.textColor": "#E8ECF3",
}

if any(st_config.get_option(k) != v for k, v in DARK_THEME.items()):
    for key, value in DARK_THEME.items():
        st_config.set_option(key, value)
    st.rerun()

# ==========================================
# 2. DESIGN SYSTEM
# ==========================================

INK = "#E8ECF3"
MUTED = "#9AA6B8"
NAVY = "#7FA7D9"    # main accent (soft blue on dark)
SAGE = "#7DB39C"
BRASS = "#D4AF6A"
GRID = "#263246"
SURFACE = "#171F2E"
SANS = "'Segoe UI', Tahoma, Arial, sans-serif"

CSS = """
<style>
:root {
    --ink: #E8ECF3; --muted: #9AA6B8; --navy: #7FA7D9;
    --brass: #D4AF6A; --bg: #0F1623; --surface: #171F2E; --line: #2A3547;
    --serif: 'Segoe UI', Tahoma, Arial, sans-serif;
    --sans: 'Segoe UI', Tahoma, Arial, sans-serif;
}
.stApp { background: var(--bg); color: var(--ink); font-family: var(--sans); }
[data-testid="stHeader"] { background: transparent; }
.block-container,
[data-testid="stMainBlockContainer"] { max-width: 1440px; padding: 2.75rem 2.25rem 2rem; }

/* Sidebar */
[data-testid="stSidebar"] { background: #121A28; border-right: 1px solid var(--line); }
.brand { display: flex; align-items: center; gap: 12px; padding-bottom: 20px;
         border-bottom: 1px solid var(--line); }
.brand-mark { width: 40px; height: 40px; border-radius: 6px; background: var(--navy);
              color: #0F1623; display: flex; align-items: center; justify-content: center;
              font: 700 20px var(--serif); border-bottom: 3px solid var(--brass); }
.brand-name { font: 700 19px var(--serif); color: var(--ink); line-height: 1.2; }
.brand-sub { font-size: 11.5px; color: var(--muted); }
.side-label { font-size: 11px; font-weight: 700; letter-spacing: .09em;
              text-transform: uppercase; color: var(--muted); margin: 18px 0 4px; }

/* Navigation: radio buttons shown as a menu */
[data-testid="stSidebar"] div[role="radiogroup"] { gap: 4px; width: 100%; }
[data-testid="stSidebar"] div[role="radiogroup"] label {
    width: 100%; margin: 0; padding: 10px 14px; border-radius: 6px;
    border-left: 3px solid transparent; cursor: pointer; }
[data-testid="stSidebar"] div[role="radiogroup"] label div:has(+ [data-testid="stMarkdownContainer"]),
[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-of-type:not(:has(p)) { display: none; }
[data-testid="stSidebar"] .stElementContainer:has([role="radiogroup"]),
[data-testid="stSidebar"] .stRadio,
[data-testid="stSidebar"] div[role="radiogroup"] > div { width: 100% !important; }
[data-testid="stSidebar"] div[role="radiogroup"] label p { color: var(--ink); font-size: 14px; font-weight: 500; }
[data-testid="stSidebar"] div[role="radiogroup"] label:hover { background: var(--bg); }
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background: #212D42; border-left-color: var(--brass); }
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p { color: var(--navy); font-weight: 700; }
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:focus-visible) { outline: 2px solid var(--navy); }

.project { border: 1px solid var(--line); border-radius: 8px; padding: 4px 14px; background: var(--surface); }
.project div { display: flex; justify-content: space-between; gap: 10px; padding: 8px 0;
               font-size: 12px; border-bottom: 1px solid var(--line); }
.project div:last-child { border-bottom: 0; }
.project span { color: var(--muted); }
.project b { color: var(--ink); text-align: right; font-weight: 600; }

/* Page header */
.page-header { border-bottom: 1px solid var(--line); padding-bottom: 16px; margin-bottom: 6px; }
.eyebrow { font-size: 11px; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; color: var(--brass); }
.page-title { font: 700 32px/1.2 var(--serif); color: var(--ink); margin: 4px 0; }
.page-subtitle { font-size: 14px; color: var(--muted); }

/* KPI cards */
.kpi-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; margin: 4px 0 10px; }
.kpi-card { container-type: inline-size; background: var(--surface); border: 1px solid var(--line); border-top: 3px solid var(--navy);
            border-radius: 8px; padding: 16px 18px; min-height: 116px;
            box-shadow: 0 1px 2px rgba(0,0,0,.25), 0 6px 18px rgba(0,0,0,.25); }
.kpi-label { font-size: 11.5px; font-weight: 700; letter-spacing: .06em; text-transform: uppercase;
             color: var(--muted); margin-bottom: 12px; }
.kpi-value { font: 700 clamp(18px, 11cqi, 28px)/1.2 var(--serif); white-space: nowrap; color: var(--ink);
             font-variant-numeric: lining-nums tabular-nums; }
.kpi-value.text { font-size: clamp(16px, 9cqi, 21px); white-space: normal; }

/* Chart cards */
[class*="st-key-card_"] { background: var(--surface); border: 1px solid var(--line) !important;
    border-radius: 8px; padding: 18px 20px 26px;
    box-shadow: 0 1px 2px rgba(0,0,0,.25), 0 6px 18px rgba(0,0,0,.25); }
.card-title { font: 700 18px/1.3 var(--serif); color: var(--ink); }
.card-caption { font-size: 12.5px; color: var(--muted); margin-top: 3px; }
.note { font-size: 12px; color: var(--muted); border-top: 1px solid var(--line); padding-top: 10px; }

/* Prediction form */
[data-testid="stForm"] { background: var(--surface); border-color: var(--line); border-radius: 8px; }

/* Placeholder and footer */
.placeholder { background: var(--surface); border: 1px solid var(--line); border-radius: 8px;
               padding: 64px 24px; text-align: center; }
.badge { display: inline-block; font-size: 11px; font-weight: 700; letter-spacing: .1em;
         text-transform: uppercase; color: var(--brass); background: #2C2718;
         border: 1px solid #54472A; border-radius: 4px; padding: 5px 10px; }
.placeholder-title { font: 700 24px var(--serif); color: var(--ink); margin: 18px 0 8px; }
.placeholder p { color: var(--muted); max-width: 540px; margin: 0 auto; }
.footer { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 6px;
          border-top: 1px solid var(--line); padding-top: 14px; margin-top: 8px;
          font-size: 12px; color: var(--muted); }

/* Tablet and mobile */
@media (max-width: 1200px) {
    .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
    [data-testid="stMain"] [data-testid="stColumn"] { min-width: 100%; }
}
@media (max-width: 640px) {
    .block-container,
    [data-testid="stMainBlockContainer"] { padding: 3.5rem 1rem 1.5rem; }
    .page-title { font-size: 26px; }
    .kpi-grid { grid-template-columns: 1fr; }
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)


# ==========================================
# UI HELPERS (presentation only)
# ==========================================

def page_header(title, subtitle):
    st.markdown(
        '<div class="page-header">'
        '<div class="eyebrow">Olist E-Commerce Analytics</div>'
        f'<div class="page-title">{title}</div>'
        f'<div class="page-subtitle">{subtitle}</div>'
        '</div>',
        unsafe_allow_html=True
    )


def kpi_row(items):
    cards = ""
    for label, value in items:
        value = str(value)
        size = " text" if len(value) > 18 else ""
        cards += (
            '<div class="kpi-card">'
            f'<div class="kpi-label">{html.escape(label)}</div>'
            f'<div class="kpi-value{size}">{html.escape(value)}</div>'
            '</div>'
        )
    st.markdown(f'<div class="kpi-grid">{cards}</div>', unsafe_allow_html=True)


def card_header(title, caption):
    st.markdown(
        f'<div class="card-title">{title}</div>'
        f'<div class="card-caption">{caption}</div>',
        unsafe_allow_html=True
    )


def note(text):
    st.markdown(f'<div class="note">{text}</div>', unsafe_allow_html=True)


def footer():
    st.markdown(
        '<div class="footer">'
        '<span>Olist E-Commerce Analytics</span>'
        '<span>CCS4600 Data Mining Mini Project | GP12</span>'
        '</div>',
        unsafe_allow_html=True
    )


def style_figure(fig, height, **layout):
    """Apply the shared chart look. Does not touch any data."""
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        font=dict(family=SANS, color=MUTED, size=12),
        hoverlabel=dict(bgcolor="#1F293B", bordercolor="#3A475E",
                        font=dict(family=SANS, color=INK)),
        **layout
    )
    fig.update_xaxes(automargin=True, zeroline=False, linecolor="#3A475E")
    fig.update_yaxes(automargin=True, zeroline=False)


def show_chart(fig):
    st.plotly_chart(
        fig,
        theme=None,
        config={"displaylogo": False}
    )


# ==========================================
# 3. PROJECT DATASET LOCATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

CLEANED_PATH = os.path.join(
    DATA_DIR, "olist_order_level_dataset.csv"
)

monthly_path = os.path.join(
    DATA_DIR, "olist_monthly_revenue_dataset.csv"
)

historical_path = os.path.join(
    DATA_DIR, "historical_revenue.csv"
)

forecast_path = os.path.join(
    DATA_DIR, "forecast_results.csv"
)

metrics_path = os.path.join(
    DATA_DIR, "forecast_metrics.csv"
)

# Prediction model files
prepared_path = DATA_DIR

prediction_model_path = os.path.join(
    prepared_path, "final_delivery_model.pkl"
)

prediction_data_path = os.path.join(
    prepared_path, "olist_prediction_dataset.csv"
)

prediction_metrics_path = os.path.join(
    prepared_path, "final_model_metrics.csv"
)

feature_importance_path = os.path.join(
    prepared_path, "feature_importance_results.csv"
)

threshold_path = os.path.join(
    prepared_path, "delivery_threshold.pkl"
)


# 4. LOAD DATASETS
# ==========================================

order_df = pd.read_csv(CLEANED_PATH)
monthly_df = pd.read_csv(monthly_path)

historical_df = pd.read_csv(historical_path)
forecast_df = pd.read_csv(forecast_path)
metrics_df = pd.read_csv(metrics_path)

# Load delivery prediction files
delivery_model = joblib.load(prediction_model_path)
prediction_df = pd.read_csv(prediction_data_path)
prediction_metrics_df = pd.read_csv(prediction_metrics_path)
feature_importance_df = pd.read_csv(feature_importance_path)
delivery_threshold = float(joblib.load(threshold_path))


# ==========================================
# 5. KPI CALCULATIONS
# ==========================================

delivered_df = order_df[
    order_df["order_status"] == "delivered"
].copy()

delivered_df["order_delivered_customer_date"] = pd.to_datetime(
    delivered_df["order_delivered_customer_date"],
    errors="coerce"
)

delivered_df["order_estimated_delivery_date"] = pd.to_datetime(
    delivered_df["order_estimated_delivery_date"],
    errors="coerce"
)

eligible_df = delivered_df.dropna(
    subset=[
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]
)

on_time_rate = (
    eligible_df["order_delivered_customer_date"]
    <= eligible_df["order_estimated_delivery_date"]
).mean() * 100

total_orders = order_df["order_id"].nunique()

delivered_revenue = delivered_df["total_price"].sum()

average_review = delivered_df[
    "average_review_score"
].mean()


# ==========================================
# 6. SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown(
        '<div class="brand"><div class="brand-mark">O</div><div>'
        '<div class="brand-name">Olist Analytics</div>'
        '<div class="brand-sub">E-Commerce Intelligence Dashboard</div>'
        '</div></div>'
        '<div class="side-label">Dashboard</div>',
        unsafe_allow_html=True
    )

    selected_page = st.radio(
        "Select Dashboard",
        [
            "Business Overview",
            "Delivery Prediction",
            "Revenue Projection"
        ],
        index=0,
        label_visibility="collapsed"
    )



# ==========================================
# 7. BUSINESS OVERVIEW
# ==========================================

if selected_page == "Business Overview":

    page_header(
        "Business Overview",
        "Business performance and customer insights | "
        "Brazilian E-Commerce Dataset"
    )

    # ---------- Purchase month filter ----------

    overview_df = order_df.copy()

    overview_df["order_purchase_timestamp"] = pd.to_datetime(
        overview_df["order_purchase_timestamp"],
        errors="coerce"
    )

    overview_df["purchase_month"] = (
        overview_df["order_purchase_timestamp"]
        .dt.to_period("M")
        .astype(str)
    )

    available_months = sorted(
        overview_df["purchase_month"].dropna().unique()
    )

    # ---------- Horizontal filter bar (Power BI-style slicers) ----------

    available_states = sorted(
        overview_df["customer_state"].dropna().unique().tolist()
    )

    available_statuses = sorted(
        overview_df["order_status"].dropna().unique().tolist()
    )

    filter_col1, filter_col2, filter_col3 = st.columns(
        [1.4, 1, 1],
        gap="medium"
    )

    with filter_col1:
        selected_months = st.select_slider(
            "Purchase Period",
            options=available_months,
            value=(available_months[0], available_months[-1]),
            key="overview_month_filter"
        )

    with filter_col2:
        selected_states = st.multiselect(
            "Customer State",
            options=available_states,
            default=available_states,
            key="overview_state_multiselect",
            placeholder="Select states"
        )

    with filter_col3:
        selected_statuses = st.multiselect(
            "Order Status",
            options=available_statuses,
            default=available_statuses,
            key="overview_status_multiselect",
            placeholder="Select statuses"
        )

    start_month, end_month = selected_months

    filtered_df = overview_df[
        overview_df["purchase_month"].between(
            start_month,
            end_month
        )
    ].copy()

    # Apply selected filters.
    # If nothing is selected, all values are included.

    if selected_states:
        filtered_df = filtered_df[
            filtered_df["customer_state"].isin(selected_states)
        ]

    if selected_statuses:
        filtered_df = filtered_df[
            filtered_df["order_status"].isin(selected_statuses)
        ]

    st.caption(
        f"Showing purchase period: {start_month} to {end_month} | "
        f"{len(selected_states)} states selected | "
        f"{len(selected_statuses)} statuses selected"
    )

    if filtered_df.empty:
        st.info("No orders match the selected filters.")

    # ---------- Recalculate filtered KPIs ----------

    filtered_delivered_df = filtered_df[
        filtered_df["order_status"] == "delivered"
    ].copy()

    filtered_delivered_df[
        "order_delivered_customer_date"
    ] = pd.to_datetime(
        filtered_delivered_df["order_delivered_customer_date"],
        errors="coerce"
    )

    filtered_delivered_df[
        "order_estimated_delivery_date"
    ] = pd.to_datetime(
        filtered_delivered_df["order_estimated_delivery_date"],
        errors="coerce"
    )

    filtered_eligible_df = filtered_delivered_df.dropna(
        subset=[
            "order_delivered_customer_date",
            "order_estimated_delivery_date"
        ]
    )

    filtered_on_time_rate = (
        (
            filtered_eligible_df["order_delivered_customer_date"]
            <= filtered_eligible_df["order_estimated_delivery_date"]
        ).mean() * 100
        if not filtered_eligible_df.empty else 0
    )

    filtered_total_orders = filtered_df["order_id"].nunique()

    filtered_delivered_revenue = (
        filtered_delivered_df["total_price"].sum()
    )

    filtered_average_review = (
        filtered_delivered_df["average_review_score"].mean()
    )

    if pd.isna(filtered_average_review):
        filtered_average_review = 0

    kpi_row([
        ("Total Orders", f"{filtered_total_orders:,}"),
        ("Delivered Revenue", f"R${filtered_delivered_revenue:,.2f}"),
        ("On-time Delivery Rate", f"{filtered_on_time_rate:.2f}%"),
        ("Average Review Score", f"{filtered_average_review:.2f}/5")
    ])

    # ---------- Monthly revenue trend ----------

    # Calculate monthly revenue from filtered delivered orders
    monthly_df = (
        filtered_delivered_df.groupby("purchase_month")
        .agg(
            total_revenue=("total_price", "sum"),
            total_orders=("order_id", "nunique")
        )
        .reset_index()
        .sort_values("purchase_month")
    )

    # Determine selected observation period
    period_start = start_month
    period_end = end_month

    with st.container(border=True, key="card_revenue"):

        card_header(
            "Monthly Delivered Revenue",
            f"Monthly revenue from {period_start} to {period_end}"
        )

        revenue_fig = px.area(
            monthly_df,
            x="purchase_month",
            y="total_revenue",
            markers=True
        )

        revenue_fig.update_traces(
            line=dict(color=NAVY, width=2.5),
            fillcolor="rgba(127, 167, 217, 0.14)",
            marker=dict(size=6, color=SURFACE, line=dict(color=NAVY, width=2)),
            hovertemplate=(
                "<b>Purchase Month: %{x}</b><br>"
                "Delivered Revenue: R$%{y:,.2f}<br>"
                "Delivered Orders: %{customdata[0]:,}"
                "<extra></extra>"
            ),
            customdata=monthly_df[["total_orders"]].to_numpy()
        )

        style_figure(
            revenue_fig, 340,
            hovermode="x unified",
            margin=dict(l=10, r=10, t=15, b=10),
            xaxis=dict(
                title="Purchase Month (YYYY-MM)",
                showgrid=False,
                type="category"
            ),
            yaxis=dict(
                title="Delivered Revenue (BRL)",
                gridcolor=GRID,
                tickprefix="R$",
                tickformat=",.0f"
            )
        )

        show_chart(revenue_fig)

        note(
            "Revenue represents delivered orders only, based on item "
            "prices excluding freight. Grouped by purchase month."
        )

    # ---------- Order and customer insights ----------

    # Calculate order status counts
    status_df = (
        filtered_df["order_status"]
        .value_counts()
        .reset_index()
    )

    status_df.columns = [
        "order_status",
        "total_orders"
    ]

    # Calculate percentages
    status_df["percentage"] = (
        status_df["total_orders"] /
        status_df["total_orders"].sum() * 100
    )

    # Create legend labels containing status and percentage
    status_df["legend_label"] = status_df.apply(
        lambda row: (
            f"{row['order_status']} ({row['percentage']:.1f}%)"
        ),
        axis=1
    )

    state_df = (
        filtered_df.groupby("customer_state")["order_id"]
        .nunique()
        .reset_index()
    )

    state_df.columns = [
        "customer_state",
        "total_orders"
    ]

    top_states = state_df.nlargest(
        10,
        "total_orders"
    )

    top_states = top_states.sort_values(
        "total_orders"
    )

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        with st.container(border=True, key="card_status"):

            card_header(
                "Order Status Distribution",
                "Distribution of orders within the selected purchase-month range"
            )

            status_fig = px.pie(
                status_df,
                names="legend_label",
                values="total_orders",
                hole=0.68,
                color="order_status",
                color_discrete_map={
                    "delivered": "#7FA7D9",
                    "shipped": "#7DB39C",
                    "canceled": "#E08A80",
                    "unavailable": "#D4AF6A",
                    "invoiced": "#8E9AB0",
                    "processing": "#B29BD1",
                    "created": "#D9A5B3",
                    "approved": "#C9D1CC"
                }
            )

            status_fig.update_traces(
                textinfo="none",
                domain=dict(x=[0, 1], y=[0.30, 1]),
                marker=dict(line=dict(color=SURFACE, width=2)),
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Orders: %{value:,}<br>"
                    "Share: %{percent:.2%}"
                    "<extra></extra>"
                )
            )

            style_figure(
                status_fig, 400,
                margin=dict(l=5, r=5, t=10, b=5),
                showlegend=True,
                legend=dict(
                    orientation="h",
                    yanchor="top",
                    y=0.24,
                    xanchor="center",
                    x=0.5,
                    font=dict(size=11),
                    title_text=""
                )
            )

            # Existing Total Orders KPI shown in the donut centre
            status_fig.add_annotation(
                x=0.5, y=0.65, xref="paper", yref="paper",
                showarrow=False,
                text=(
                    f"<b>{filtered_total_orders:,}</b><br>"
                    "<span style='font-size:11px'>Total Orders</span>"
                ),
                font=dict(size=20, color=INK)
            )

            show_chart(status_fig)

            note("Hover over a segment to see its order count and share.")

    with col2:
        with st.container(border=True, key="card_states"):

            card_header(
                "Top 10 Customer States",
                "Number of orders by customer state"
            )

            state_fig = px.bar(
                top_states,
                x="total_orders",
                y="customer_state",
                orientation="h",
                text="total_orders",
                labels={
                    "customer_state": "Customer State",
                    "total_orders": "Number of Orders"
                },
                custom_data=["customer_state"]
            )

            state_fig.update_traces(
                marker_color=SAGE,
                textposition="outside",
                texttemplate="%{text:,}",
                hovertemplate=(
                    "<b>State: %{customdata[0]}</b><br>"
                    "Total Orders: %{x:,}"
                    "<extra></extra>"
                ),
                cliponaxis=False
            )

            style_figure(
                state_fig, 400,
                margin=dict(l=5, r=55, t=10, b=5),
                showlegend=False,
                bargap=0.35,
                xaxis=dict(
                    title="Number of Orders",
                    gridcolor=GRID,
                    rangemode="tozero"
                ),
                yaxis=dict(title="Customer State", showgrid=False)
            )

            show_chart(state_fig)

            note("Only the 10 states with the highest order counts are displayed.")

    footer()



# ==========================================
# 8. DELIVERY PREDICTION
# ==========================================

elif selected_page == "Delivery Prediction":

    page_header(
        "Delivery Prediction",
        "Predicting whether an e-commerce order is likely to arrive late or on time."
    )

    st.markdown(
        "Enter the order details below to generate a delivery performance "
        "prediction using the trained Random Forest classification model."
    )

    # ------------------------------------------
    # 8.1 ORDER INPUT FORM
    # ------------------------------------------

    st.markdown("### Order Information")

    state_options = sorted(
        prediction_df["customer_state"].dropna().unique().tolist()
    )

    weekday_options = {
        "Monday": 0,
        "Tuesday": 1,
        "Wednesday": 2,
        "Thursday": 3,
        "Friday": 4,
        "Saturday": 5,
        "Sunday": 6
    }

    month_options = {
        "January": 1,
        "February": 2,
        "March": 3,
        "April": 4,
        "May": 5,
        "June": 6,
        "July": 7,
        "August": 8,
        "September": 9,
        "October": 10,
        "November": 11,
        "December": 12
    }

    with st.form("delivery_prediction_form"):

        col1, col2 = st.columns(2)

        with col1:
            default_state_index = (
                state_options.index("SP")
                if "SP" in state_options else 0
            )

            customer_state = st.selectbox(
                "Customer State",
                options=state_options,
                index=default_state_index
            )

            customer_city = st.text_input(
                "Customer City",
                value="sao paulo"
            )

            total_items = st.number_input(
                "Total Items",
                min_value=1,
                value=1,
                step=1
            )

            total_price = st.number_input(
                "Total Price (R$)",
                min_value=0.01,
                value=86.50,
                step=1.0
            )

            total_freight = st.number_input(
                "Total Freight (R$)",
                min_value=0.0,
                value=17.17,
                step=1.0
            )

        with col2:
            estimated_delivery_days = st.number_input(
                "Estimated Delivery Days",
                min_value=0.1,
                value=23.23,
                step=0.5
            )

            purchase_day = st.selectbox(
                "Purchase Day",
                options=list(weekday_options.keys())
            )

            purchase_month = st.selectbox(
                "Purchase Month",
                options=list(month_options.keys())
            )

            purchase_hour = st.selectbox(
                "Purchase Hour (24-hour format)",
                options=list(range(24)),
                index=12
            )

        submitted = st.form_submit_button(
            "Predict Delivery Status",
            use_container_width=True
        )

    # ------------------------------------------
    # 8.2 PREDICTION RESULT
    # ------------------------------------------

    if submitted:

        if not customer_city.strip():
            st.error("Please enter a customer city.")

        else:
            input_data = pd.DataFrame([{
                "customer_state": customer_state,
                "customer_city": customer_city.strip(),
                "total_items": total_items,
                "total_price": total_price,
                "total_freight": total_freight,
                "purchase_day_of_week": weekday_options[purchase_day],
                "purchase_month": month_options[purchase_month],
                "purchase_hour": purchase_hour,
                "estimated_delivery_days": estimated_delivery_days
            }])

            probabilities = delivery_model.predict_proba(input_data)[0]

            classes = list(delivery_model.classes_)
            late_index = classes.index("Late")
            on_time_index = classes.index("On Time")

            late_probability = float(probabilities[late_index])
            on_time_probability = float(probabilities[on_time_index])

            if late_probability >= delivery_threshold:
                predicted_status = "Late"
            else:
                predicted_status = "On Time"

            st.markdown("---")

            st.markdown("### Prediction Result")

            with st.container(border=False):

                if predicted_status == "Late":
                    st.warning("Predicted Delivery Status: LATE")
                else:
                    st.success("Predicted Delivery Status: ON TIME")

                result_col1, result_col2 = st.columns(2)

                with result_col1:
                    st.markdown(
                        f"""
                        <div style="
                            background-color: #2E1E22;
                            border: 1px solid #53323A;
                            border-left: 4px solid #E08A80;
                            border-radius: 8px;
                            padding: 18px 16px;
                            min-height: 105px;
                        ">
                            <div style="
                                color: #D9B4B0;
                                font-size: 13px;
                                font-weight: 600;
                                margin-bottom: 12px;
                            ">Estimated Probability of Late Delivery</div>
                            <div style="
                                color: #F09C92;
                                font-size: 28px;
                                font-weight: 700;
                            ">{late_probability:.2%}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                with result_col2:
                    st.markdown(
                        f"""
                        <div style="
                            background-color: #172A25;
                            border: 1px solid #2C4A40;
                            border-left: 4px solid #7DB39C;
                            border-radius: 8px;
                            padding: 18px 16px;
                            min-height: 105px;
                        ">
                            <div style="
                                color: #B3D3C5;
                                font-size: 13px;
                                font-weight: 600;
                                margin-bottom: 12px;
                            ">Estimated Probability of On-Time Delivery</div>
                            <div style="
                                color: #93D0B5;
                                font-size: 28px;
                                font-weight: 700;
                            ">{on_time_probability:.2%}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                st.caption(
                    f"Classification threshold for Late delivery: "
                    f"{delivery_threshold:.2f}. "
                    "These are model-estimated probabilities, not guaranteed outcomes."
                )

            st.markdown("</div>", unsafe_allow_html=True)

    # ------------------------------------------
    # 8.3 MODEL EVALUATION

    st.markdown("---")
    st.markdown("### Model Evaluation")

    if not prediction_metrics_df.empty:

        final_metrics = prediction_metrics_df.iloc[0]

        kpi_row([
            ("Accuracy", f"{final_metrics['Accuracy']:.2%}"),
            ("Late Precision", f"{final_metrics['Precision_Late']:.2%}"),
            ("Late Recall", f"{final_metrics['Recall_Late']:.2%}"),
            ("Late F1-Score", f"{final_metrics['F1_Late']:.2%}")
        ])

        st.caption(
            "Performance metrics are based on the final test results "
            "provided in the model evaluation file."
        )

    # 8.4 FEATURE IMPORTANCE
    # ------------------------------------------

    st.markdown("---")
    card_header(
        "Feature Importance",
        "Relative importance of the input features used by the Random Forest model in predicting delivery performance."
    )

    importance_display = feature_importance_df.copy()

    def get_original_feature(feature_name):

        if feature_name.startswith("num__"):
            return (
                feature_name.replace("num__", "")
                .replace("_", " ")
                .title()
            )

        if feature_name.startswith("cat__customer_state_"):
            return "Customer State"

        if feature_name.startswith("cat__customer_city_"):
            return "Customer City"

        return feature_name.replace("_", " ").title()

    importance_display["Original Feature"] = (
        importance_display["Feature"].apply(get_original_feature)
    )

    importance_display = (
        importance_display
        .groupby("Original Feature", as_index=False)["Importance"]
        .sum()
        .sort_values("Importance", ascending=True)
    )

    importance_fig = px.bar(
        importance_display,
        x="Importance",
        y="Original Feature",
        orientation="h",
        labels={
            "Importance": "Total Importance",
            "Original Feature": "Input Feature"
        }
    )

    importance_fig.update_traces(marker_color=NAVY)

    style_figure(
        importance_fig, 400,
        margin=dict(l=15, r=20, t=15, b=15),
        showlegend=False,
        xaxis=dict(gridcolor=GRID),
        yaxis=dict(showgrid=False)
    )

    show_chart(importance_fig)

    st.caption(
        "Feature importance indicates the relative contribution of each "
        "input feature to the Random Forest model. Categorical feature "
        "importance is combined by its original input variable."
    )

    footer()



# ==========================================
# 9. REVENUE PROJECTION
# ==========================================

else:

    page_header(
        "Revenue Projection",
        "Historical revenue analysis and six-month revenue forecast"
    )

    # Prepare dates
    historical_df["purchase_month"] = pd.to_datetime(
        historical_df["purchase_month"]
    )

    forecast_df["month"] = pd.to_datetime(
        forecast_df["month"]
    )

    # Selected model and validation metrics
    selected_method = forecast_df["method"].iloc[0]

    selected_metrics = metrics_df[
        metrics_df["method"] == selected_method
    ].iloc[0]

    average_forecast = forecast_df["forecast"].mean()
    average_scenario = forecast_df["scenario_plus_10"].mean()

    kpi_row([
        ("Selected Model", selected_method),
        ("Validation MAPE", f"{selected_metrics['MAPE_%']:.2f}%"),
        ("Validation MAE", f"R$ {selected_metrics['MAE']:,.2f}"),
        ("Monthly Baseline Forecast", f"R$ {average_forecast:,.0f}")
    ])

    # ---------- Six-month forecast summary ----------

    six_month_baseline = forecast_df["forecast"].sum()

    highest_forecast = forecast_df.loc[
        forecast_df["forecast"].idxmax()
    ]

    lowest_forecast = forecast_df.loc[
        forecast_df["forecast"].idxmin()
    ]

    highest_month = pd.to_datetime(
        highest_forecast["month"]
    ).strftime("%b %Y")

    lowest_month = pd.to_datetime(
        lowest_forecast["month"]
    ).strftime("%b %Y")

    scenario_uplift = (
        forecast_df["scenario_plus_10"].sum()
        - six_month_baseline
    )

    kpi_row([
        ("6-Month Baseline Forecast", f"R$ {six_month_baseline:,.2f}"),
        ("Highest Forecast Month",
         f"{highest_month} | R$ {highest_forecast['forecast']:,.0f}"),
        ("Lowest Forecast Month",
         f"{lowest_month} | R$ {lowest_forecast['forecast']:,.0f}"),
        ("Scenario Uplift (+10%)", f"R$ {scenario_uplift:,.2f}")
    ])

    # ---------- Historical vs forecast ----------

    with st.container(border=True, key="card_forecast"):

        card_header(
            "Historical vs Forecast Revenue",
            "Historical monthly revenue is shown alongside the "
            "September 2018 to February 2019 forecast."
        )

        revenue_fig = go.Figure()

        # Historical revenue
        revenue_fig.add_trace(
            go.Scatter(
                x=historical_df["purchase_month"],
                y=historical_df["total_revenue"],
                mode="lines+markers",
                name="Historical Revenue",
                line=dict(
                    color="#7FA7D9",
                    width=2.5
                ),
                marker=dict(size=6),
                hovertemplate=(
                    "%{x|%b %Y}<br>"
                    "Revenue: R$ %{y:,.2f}"
                    "<extra></extra>"
                )
            )
        )

        # Lower uncertainty estimate
        revenue_fig.add_trace(
            go.Scatter(
                x=forecast_df["month"],
                y=forecast_df["lower"],
                mode="lines",
                line=dict(width=0),
                showlegend=False,
                hoverinfo="skip"
            )
        )

        # Upper uncertainty estimate and shaded area
        revenue_fig.add_trace(
            go.Scatter(
                x=forecast_df["month"],
                y=forecast_df["upper"],
                mode="lines",
                line=dict(width=0),
                fill="tonexty",
                fillcolor="rgba(212,175,106,0.18)",
                name="Approx. Uncertainty Range",
                hoverinfo="skip"
            )
        )

        # Baseline forecast
        revenue_fig.add_trace(
            go.Scatter(
                x=forecast_df["month"],
                y=forecast_df["forecast"],
                mode="lines+markers",
                name="Baseline Forecast",
                line=dict(
                    color="#D4AF6A",
                    width=2.5,
                    dash="dash"
                ),
                marker=dict(size=8),
                hovertemplate=(
                    "%{x|%b %Y}<br>"
                    "Forecast: R$ %{y:,.2f}"
                    "<extra></extra>"
                )
            )
        )

        style_figure(
            revenue_fig, 420,
            hovermode="x unified",
            margin=dict(l=10, r=10, t=45, b=10),
            legend=dict(orientation="h", yanchor="bottom", y=1.02,
                        xanchor="left", x=0),
            xaxis=dict(title="Month", showgrid=False, tickformat="%b %Y"),
            yaxis=dict(title="Revenue (BRL)", gridcolor=GRID,
                       tickprefix="R$ ", tickformat=",.0f")
        )

        show_chart(revenue_fig)

        note(
            "The shaded area represents approximate uncertainty "
            "estimates based on validation error, not formal "
            "statistical confidence intervals."
        )

    scenario_col, model_col = st.columns(2, gap="medium")

    # ---------- Scenario analysis ----------

    with scenario_col:
        with st.container(border=True, key="card_scenario"):

            card_header(
                "Revenue Scenario Analysis",
                "Select a forecast scenario to view its projected "
                "monthly revenue."
            )

            scenario_choice = st.segmented_control(
                "Forecast Scenario",
                options=[
                    "Baseline Forecast",
                    "+10% Scenario"
                ],
                default="Baseline Forecast",
                key="revenue_scenario_selector"
            )

            if scenario_choice == "+10% Scenario":
                scenario_column = "scenario_plus_10"
                scenario_color = SAGE
                scenario_description = (
                    "Showing the hypothetical forecast with revenue "
                    "10% higher than the baseline."
                )
                scenario_dash = "dash"
            else:
                scenario_column = "forecast"
                scenario_color = BRASS
                scenario_description = (
                    "Showing the original baseline revenue forecast."
                )
                scenario_dash = "solid"

            st.caption(scenario_description)

            scenario_fig = go.Figure()

            scenario_fig.add_trace(
                go.Scatter(
                    x=forecast_df["month"],
                    y=forecast_df[scenario_column],
                    mode="lines+markers",
                    name=scenario_choice,
                    line=dict(
                        color=scenario_color,
                        width=2.5,
                        dash=scenario_dash
                    )
                )
            )

            style_figure(
                scenario_fig, 340,
                hovermode="x unified",
                margin=dict(l=10, r=10, t=15, b=10),
                xaxis=dict(title="Forecast Month", tickformat="%b %Y",
                           showgrid=False),
                yaxis=dict(title="Revenue (BRL)", tickprefix="R$ ",
                           tickformat=",.0f", gridcolor=GRID),
                showlegend=False
            )

            show_chart(scenario_fig)

    # ---------- Model performance ----------

    with model_col:
        with st.container(border=True, key="card_models"):

            card_header(
                "Forecast Model Performance",
                "Comparison of the three forecasting methods using "
                "Mean Absolute Percentage Error (MAPE). Lower values "
                "indicate better validation performance."
            )

            model_fig = px.bar(
                metrics_df.sort_values("MAPE_%", ascending=True),
                x="MAPE_%",
                y="method",
                orientation="h",
                text="MAPE_%",
                color_discrete_sequence=[NAVY],
                labels={
                    "MAPE_%": "MAPE (%)",
                    "method": "Forecasting Method"
                }
            )

            model_fig.update_traces(
                texttemplate="%{x:.2f}%",
                textposition="outside",
                cliponaxis=False
            )

            style_figure(
                model_fig, 340,
                margin=dict(l=10, r=65, t=15, b=10),
                showlegend=False,
                bargap=0.45,
                xaxis=dict(title="MAPE (%)", gridcolor=GRID,
                           rangemode="tozero"),
                yaxis=dict(title=None, showgrid=False)
            )

            show_chart(model_fig)

    # ---------- Methodology ----------

    with st.container(border=True, key="card_method"):
        card_header("Methodology and Source", "")
        st.caption(
            "Forecast method: Simple Exponential Smoothing. "
            "The model estimates a stable revenue level, so its "
            "baseline monthly forecasts are constant. "
            "The +10% scenario is hypothetical, not a separate "
            "model prediction."
        )
        st.caption(
            "Source: GP12 prepared historical revenue, forecast "
            "results and forecast evaluation datasets."
        )

    footer()
