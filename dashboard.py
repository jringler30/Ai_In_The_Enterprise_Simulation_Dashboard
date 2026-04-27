import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
from groq import Groq

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
groq_client = Groq(api_key=GROQ_API_KEY)

st.set_page_config(
    page_title="Muesli Market Analytics Dashboard",
    page_icon="🥣",
    layout="wide",
)

BASE = os.path.dirname(os.path.abspath(__file__))

@st.cache_data
def load_data():
    sales = pd.read_csv(os.path.join(BASE, "data_sales.csv"))
    market = pd.read_csv(os.path.join(BASE, "data_market.csv"))
    inventory = pd.read_csv(os.path.join(BASE, "data_inventory.csv"))
    sales["PROFIT"] = sales["NET_VALUE"] - sales["COST"]
    sales["MARGIN_PCT"] = (sales["PROFIT"] / sales["NET_VALUE"] * 100).round(1)
    return sales, market, inventory

df_sales, df_market, df_inv = load_data()

# ── Sidebar filters ──────────────────────────────────────────────────────────
st.sidebar.title("Filters")

all_rounds = sorted(df_sales["SIM_ROUND"].unique())
st.sidebar.markdown("**Simulation Round**")
col_a, col_b = st.sidebar.columns(2)
if col_a.button("All", key="rounds_all"):
    for r in all_rounds:
        st.session_state[f"round_{r}"] = True
if col_b.button("None", key="rounds_none"):
    for r in all_rounds:
        st.session_state[f"round_{r}"] = False
selected_rounds = [
    r for r in all_rounds
    if st.sidebar.checkbox(f"Round {r}", value=True, key=f"round_{r}")
]

st.sidebar.divider()

all_products = sorted(df_sales["MATERIAL_DESCRIPTION"].unique())
st.sidebar.markdown("**Product**")
col_c, col_d = st.sidebar.columns(2)
if col_c.button("All", key="products_all"):
    for p in all_products:
        st.session_state[f"product_{p}"] = True
if col_d.button("None", key="products_none"):
    for p in all_products:
        st.session_state[f"product_{p}"] = False
selected_products = [
    p for p in all_products
    if st.sidebar.checkbox(p, value=True, key=f"product_{p}")
]

st.sidebar.divider()

all_regions = sorted(df_sales["AREA"].unique())
st.sidebar.markdown("**Region**")
col_e, col_f = st.sidebar.columns(2)
if col_e.button("All", key="regions_all"):
    for r in all_regions:
        st.session_state[f"region_{r}"] = True
if col_f.button("None", key="regions_none"):
    for r in all_regions:
        st.session_state[f"region_{r}"] = False
selected_regions = [
    r for r in all_regions
    if st.sidebar.checkbox(r, value=True, key=f"region_{r}")
]

if not selected_rounds or not selected_products or not selected_regions:
    st.warning("Please select at least one Round, Product, and Region.")
    st.stop()

# Apply filters
sales = df_sales[
    df_sales["SIM_ROUND"].isin(selected_rounds) &
    df_sales["MATERIAL_DESCRIPTION"].isin(selected_products) &
    df_sales["AREA"].isin(selected_regions)
]
market = df_market[
    df_market["SIM_ROUND"].isin(selected_rounds) &
    df_market["MATERIAL_DESCRIPTION"].isin(selected_products) &
    df_market["AREA"].isin(selected_regions)
]
inv = df_inv[
    df_inv["SIM_ROUND"].isin(selected_rounds) &
    df_inv["MATERIAL_DESCRIPTION"].isin(selected_products)
]

# ── Header ───────────────────────────────────────────────────────────────────
st.title("🥣 Muesli Market — Analytics Dashboard")
st.caption("AI in the Enterprise · Team A_4 · SAP Simulation Rounds 1–10")

# ── KPI Row ──────────────────────────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Revenue", f"€{sales['NET_VALUE'].sum():,.0f}")
k2.metric("Total Cost", f"€{sales['COST'].sum():,.0f}")
k3.metric("Total Profit", f"€{sales['PROFIT'].sum():,.0f}")
k4.metric("Avg Margin", f"{sales['MARGIN_PCT'].mean():.1f}%")
k5.metric("Units Sold", f"{sales['QUANTITY'].sum():,.0f}")

st.divider()

# ── Tab layout ───────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📈 Sales Performance",
    "💰 Pricing & Market",
    "📢 Marketing",
    "📦 Inventory",
    "🏆 Profitability",
    "🤖 AI Assistant",
])

# ════════════════════════════════════════════════════════════════════════════
# TAB 1 — Sales Performance
# ════════════════════════════════════════════════════════════════════════════
with tab1:
    st.subheader("Sales Performance Over Time")

    rev_by_round = (
        sales.groupby("SIM_ROUND")[["NET_VALUE", "PROFIT"]]
        .sum()
        .reset_index()
        .rename(columns={"NET_VALUE": "Revenue", "PROFIT": "Profit"})
    )
    fig = px.bar(
        rev_by_round, x="SIM_ROUND", y=["Revenue", "Profit"],
        barmode="group",
        labels={"SIM_ROUND": "Round", "value": "EUR", "variable": "Metric"},
        title="Revenue vs. Profit by Round",
        color_discrete_map={"Revenue": "#4C9BE8", "Profit": "#2ECC71"},
    )
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        qty_by_product = (
            sales.groupby("MATERIAL_DESCRIPTION")["QUANTITY"]
            .sum()
            .sort_values(ascending=True)
            .reset_index()
        )
        fig2 = px.bar(
            qty_by_product, x="QUANTITY", y="MATERIAL_DESCRIPTION",
            orientation="h",
            title="Total Units Sold by Product",
            labels={"QUANTITY": "Units Sold", "MATERIAL_DESCRIPTION": ""},
            color="QUANTITY", color_continuous_scale="Blues",
        )
        fig2.update_coloraxes(showscale=False)
        st.plotly_chart(fig2, use_container_width=True)

    with col2:
        qty_by_region = (
            sales.groupby(["AREA", "SIM_ROUND"])["NET_VALUE"]
            .sum()
            .reset_index()
        )
        fig3 = px.line(
            qty_by_region, x="SIM_ROUND", y="NET_VALUE", color="AREA",
            markers=True,
            title="Revenue by Region Over Rounds",
            labels={"SIM_ROUND": "Round", "NET_VALUE": "Revenue (EUR)", "AREA": "Region"},
        )
        st.plotly_chart(fig3, use_container_width=True)

# ════════════════════════════════════════════════════════════════════════════
# TAB 2 — Pricing & Market Intelligence
# ════════════════════════════════════════════════════════════════════════════
with tab2:
    st.subheader("Price vs. Market Intelligence")

    # Our avg price vs market avg price by product
    our_price = (
        sales.groupby("MATERIAL_DESCRIPTION")["NET_PRICE"]
        .mean()
        .reset_index()
        .rename(columns={"NET_PRICE": "Our Price"})
    )
    mkt_price = (
        market.groupby("MATERIAL_DESCRIPTION")["AVERAGE_PRICE"]
        .mean()
        .reset_index()
        .rename(columns={"AVERAGE_PRICE": "Market Avg Price"})
    )
    price_comp = our_price.merge(mkt_price, on="MATERIAL_DESCRIPTION", how="inner")
    price_comp["Price Gap (%)"] = (
        (price_comp["Our Price"] - price_comp["Market Avg Price"])
        / price_comp["Market Avg Price"] * 100
    ).round(2)

    fig4 = go.Figure()
    fig4.add_trace(go.Bar(
        x=price_comp["MATERIAL_DESCRIPTION"], y=price_comp["Our Price"],
        name="Our Price", marker_color="#4C9BE8"
    ))
    fig4.add_trace(go.Bar(
        x=price_comp["MATERIAL_DESCRIPTION"], y=price_comp["Market Avg Price"],
        name="Market Avg", marker_color="#F39C12"
    ))
    fig4.update_layout(
        barmode="group", title="Our Price vs. Market Average Price by Product",
        xaxis_tickangle=-30, yaxis_title="Price (EUR)", legend_title="",
    )
    st.plotly_chart(fig4, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Price Gap vs. Market (%)**")
        price_comp_sorted = price_comp.sort_values("Price Gap (%)")
        fig5 = px.bar(
            price_comp_sorted, x="Price Gap (%)", y="MATERIAL_DESCRIPTION",
            orientation="h",
            color="Price Gap (%)",
            color_continuous_scale=["#E74C3C", "#F5F5F5", "#2ECC71"],
            color_continuous_midpoint=0,
            labels={"MATERIAL_DESCRIPTION": ""},
            title="How Our Price Compares to Market (+ = above market)",
        )
        fig5.update_coloraxes(showscale=False)
        st.plotly_chart(fig5, use_container_width=True)

    with col2:
        st.markdown("**Price Sensitivity — Demand vs. Our Price**")
        price_demand = (
            sales.groupby(["MATERIAL_DESCRIPTION", "NET_PRICE"])["QUANTITY"]
            .sum()
            .reset_index()
        )
        fig6 = px.scatter(
            price_demand, x="NET_PRICE", y="QUANTITY",
            color="MATERIAL_DESCRIPTION",
            title="Price vs. Quantity Sold",
            labels={"NET_PRICE": "Net Price (EUR)", "QUANTITY": "Units Sold", "MATERIAL_DESCRIPTION": "Product"},
        )
        st.plotly_chart(fig6, use_container_width=True)

    # Price trend over rounds
    price_trend = (
        sales.groupby(["SIM_ROUND", "MATERIAL_DESCRIPTION"])["NET_PRICE"]
        .mean()
        .reset_index()
    )
    fig7 = px.line(
        price_trend, x="SIM_ROUND", y="NET_PRICE",
        color="MATERIAL_DESCRIPTION", markers=True,
        title="Price Trend by Product Over Rounds",
        labels={"SIM_ROUND": "Round", "NET_PRICE": "Avg Net Price (EUR)", "MATERIAL_DESCRIPTION": "Product"},
    )
    st.plotly_chart(fig7, use_container_width=True)

# ════════════════════════════════════════════════════════════════════════════
# TAB 3 — Marketing
# ════════════════════════════════════════════════════════════════════════════
with tab3:
    st.subheader("Marketing Spend & Effectiveness")

    mkt_spend = (
        market.groupby(["SIM_ROUND", "MATERIAL_DESCRIPTION"])[["NET_VALUE", "QUANTITY"]]
        .sum()
        .reset_index()
        .rename(columns={"NET_VALUE": "Market Net Value", "QUANTITY": "Market Quantity"})
    )
    sales_agg = (
        sales.groupby(["SIM_ROUND", "MATERIAL_DESCRIPTION"])["QUANTITY"]
        .sum()
        .reset_index()
        .rename(columns={"QUANTITY": "Our Sales Qty"})
    )
    mkt_merged = mkt_spend.merge(sales_agg, on=["SIM_ROUND", "MATERIAL_DESCRIPTION"], how="inner")
    mkt_merged["Market Share (%)"] = (
        mkt_merged["Our Sales Qty"] / mkt_merged["Market Quantity"] * 100
    ).round(1)

    col1, col2 = st.columns(2)

    with col1:
        mkt_by_product = (
            market.groupby("MATERIAL_DESCRIPTION")["NET_VALUE"]
            .sum()
            .sort_values(ascending=True)
            .reset_index()
        )
        fig8 = px.bar(
            mkt_by_product, x="NET_VALUE", y="MATERIAL_DESCRIPTION",
            orientation="h",
            title="Total Market Value by Product",
            labels={"NET_VALUE": "Market Net Value (EUR)", "MATERIAL_DESCRIPTION": ""},
            color="NET_VALUE", color_continuous_scale="Oranges",
        )
        fig8.update_coloraxes(showscale=False)
        st.plotly_chart(fig8, use_container_width=True)

    with col2:
        share_by_round = (
            mkt_merged.groupby("SIM_ROUND")["Market Share (%)"]
            .mean()
            .reset_index()
        )
        fig9 = px.line(
            share_by_round, x="SIM_ROUND", y="Market Share (%)",
            markers=True,
            title="Average Market Share Over Rounds",
            labels={"SIM_ROUND": "Round"},
        )
        fig9.add_hline(y=50, line_dash="dash", line_color="red", annotation_text="50% target")
        st.plotly_chart(fig9, use_container_width=True)

    # Market share by product heatmap
    share_pivot = mkt_merged.pivot_table(
        index="MATERIAL_DESCRIPTION", columns="SIM_ROUND",
        values="Market Share (%)", aggfunc="mean"
    ).round(1)

    fig10 = px.imshow(
        share_pivot,
        text_auto=True,
        color_continuous_scale="RdYlGn",
        title="Market Share (%) by Product and Round",
        labels={"x": "Round", "y": "Product", "color": "Market Share %"},
        aspect="auto",
    )
    st.plotly_chart(fig10, use_container_width=True)

# ════════════════════════════════════════════════════════════════════════════
# TAB 4 — Inventory
# ════════════════════════════════════════════════════════════════════════════
with tab4:
    st.subheader("Inventory Levels & Stockout Risk")

    inv_trend = (
        inv.groupby(["SIM_ROUND", "SIM_PERIOD", "MATERIAL_DESCRIPTION"])["INVENTORY_OPENING_BALANCE"]
        .mean()
        .reset_index()
    )
    inv_trend["ELAPSED"] = (inv_trend["SIM_ROUND"] - 1) * 20 + inv_trend["SIM_PERIOD"]

    fig11 = px.line(
        inv_trend, x="ELAPSED", y="INVENTORY_OPENING_BALANCE",
        color="MATERIAL_DESCRIPTION",
        title="Inventory Levels Over Entire Simulation",
        labels={
            "ELAPSED": "Simulation Day (across all rounds)",
            "INVENTORY_OPENING_BALANCE": "Opening Balance (units)",
            "MATERIAL_DESCRIPTION": "Product",
        },
    )
    fig11.add_hline(y=0, line_dash="dash", line_color="red", annotation_text="Stockout")
    st.plotly_chart(fig11, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        # Stockout events
        stockouts = (
            inv[inv["INVENTORY_OPENING_BALANCE"] <= 0]
            .groupby("MATERIAL_DESCRIPTION")
            .size()
            .reset_index(name="Stockout Days")
            .sort_values("Stockout Days", ascending=False)
        )
        if stockouts.empty:
            st.info("No stockout events detected in selected filters.")
        else:
            fig12 = px.bar(
                stockouts, x="Stockout Days", y="MATERIAL_DESCRIPTION",
                orientation="h",
                title="Stockout Days by Product",
                color="Stockout Days", color_continuous_scale="Reds",
                labels={"MATERIAL_DESCRIPTION": ""},
            )
            fig12.update_coloraxes(showscale=False)
            st.plotly_chart(fig12, use_container_width=True)

    with col2:
        inv_by_round = (
            inv.groupby(["SIM_ROUND", "MATERIAL_DESCRIPTION"])["INVENTORY_OPENING_BALANCE"]
            .mean()
            .reset_index()
        )
        fig13 = px.box(
            inv_by_round, x="SIM_ROUND", y="INVENTORY_OPENING_BALANCE",
            title="Inventory Distribution by Round",
            labels={"SIM_ROUND": "Round", "INVENTORY_OPENING_BALANCE": "Avg Opening Balance"},
        )
        st.plotly_chart(fig13, use_container_width=True)

    # Latest round inventory snapshot
    latest_round = inv["SIM_ROUND"].max()
    inv_latest = (
        inv[inv["SIM_ROUND"] == latest_round]
        .groupby("MATERIAL_DESCRIPTION")["INVENTORY_OPENING_BALANCE"]
        .mean()
        .reset_index()
        .sort_values("INVENTORY_OPENING_BALANCE")
    )
    fig14 = px.bar(
        inv_latest, x="INVENTORY_OPENING_BALANCE", y="MATERIAL_DESCRIPTION",
        orientation="h",
        title=f"Current Inventory Snapshot (Round {latest_round})",
        color="INVENTORY_OPENING_BALANCE",
        color_continuous_scale="RdYlGn",
        labels={"INVENTORY_OPENING_BALANCE": "Avg Balance (units)", "MATERIAL_DESCRIPTION": ""},
    )
    fig14.update_coloraxes(showscale=False)
    st.plotly_chart(fig14, use_container_width=True)

# ════════════════════════════════════════════════════════════════════════════
# TAB 5 — Profitability
# ════════════════════════════════════════════════════════════════════════════
with tab5:
    st.subheader("Profitability Analysis")

    col1, col2 = st.columns(2)

    with col1:
        profit_product = (
            sales.groupby("MATERIAL_DESCRIPTION")[["NET_VALUE", "COST", "PROFIT"]]
            .sum()
            .reset_index()
            .sort_values("PROFIT", ascending=True)
        )
        fig15 = px.bar(
            profit_product, x="PROFIT", y="MATERIAL_DESCRIPTION",
            orientation="h",
            title="Total Profit by Product",
            color="PROFIT", color_continuous_scale="Greens",
            labels={"PROFIT": "Total Profit (EUR)", "MATERIAL_DESCRIPTION": ""},
        )
        fig15.update_coloraxes(showscale=False)
        st.plotly_chart(fig15, use_container_width=True)

    with col2:
        profit_region = (
            sales.groupby("AREA")[["NET_VALUE", "COST", "PROFIT"]]
            .sum()
            .reset_index()
        )
        fig16 = px.pie(
            profit_region, names="AREA", values="PROFIT",
            title="Profit Share by Region",
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        st.plotly_chart(fig16, use_container_width=True)

    # Margin over rounds
    margin_trend = (
        sales.groupby(["SIM_ROUND", "MATERIAL_DESCRIPTION"])
        .apply(lambda x: (x["PROFIT"].sum() / x["NET_VALUE"].sum() * 100), include_groups=False)
        .reset_index(name="Margin (%)")
    )
    fig17 = px.line(
        margin_trend, x="SIM_ROUND", y="Margin (%)",
        color="MATERIAL_DESCRIPTION", markers=True,
        title="Profit Margin (%) by Product Over Rounds",
        labels={"SIM_ROUND": "Round", "MATERIAL_DESCRIPTION": "Product"},
    )
    fig17.add_hline(y=0, line_dash="dash", line_color="red")
    st.plotly_chart(fig17, use_container_width=True)

    # Product × Region heatmap
    profit_heatmap = sales.pivot_table(
        index="MATERIAL_DESCRIPTION", columns="AREA",
        values="PROFIT", aggfunc="sum"
    ).round(0)

    fig18 = px.imshow(
        profit_heatmap,
        text_auto=True,
        color_continuous_scale="Greens",
        title="Profit by Product × Region (EUR)",
        labels={"x": "Region", "y": "Product", "color": "Profit (EUR)"},
        aspect="auto",
    )
    st.plotly_chart(fig18, use_container_width=True)

# ════════════════════════════════════════════════════════════════════════════
# TAB 6 — AI Assistant
# ════════════════════════════════════════════════════════════════════════════
with tab6:
    st.subheader("AI Business Assistant")
    st.caption("Powered by Llama 3.3 70B via Groq · Ask anything about your Muesli Market data")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Build a concise data snapshot for the system prompt
    top_product = (
        sales.groupby("MATERIAL_DESCRIPTION")["PROFIT"].sum().idxmax()
        if not sales.empty else "N/A"
    )
    total_revenue = sales["NET_VALUE"].sum()
    total_profit = sales["PROFIT"].sum()
    avg_margin = sales["MARGIN_PCT"].mean()
    units_sold = sales["QUANTITY"].sum()
    rounds_shown = sorted(sales["SIM_ROUND"].unique().tolist())
    regions_shown = sorted(sales["AREA"].unique().tolist())

    system_prompt = f"""You are a helpful business analyst assistant for the Muesli Market SAP simulation project.
You have access to the following current dashboard snapshot (filtered view):

- Simulation rounds shown: {rounds_shown}
- Regions shown: {regions_shown}
- Total Revenue: €{total_revenue:,.0f}
- Total Profit: €{total_profit:,.0f}
- Average Margin: {avg_margin:.1f}%
- Units Sold: {units_sold:,.0f}
- Top profitable product: {top_product}

Products in simulation: 500g Nut Muesli, 500g Blueberry Muesli, 500g Raisin Muesli, 500g Strawberry Muesli,
1kg Nut Muesli, 1kg Blueberry Muesli, 1kg Raisin Muesli, 1kg Strawberry Muesli.

Answer questions about business performance, pricing strategy, inventory, marketing, and profitability.
Keep answers concise and business-focused. When relevant, reference the data snapshot above."""

    # Render chat history
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_input = st.chat_input("Ask about sales, pricing, inventory, profitability...")

    if user_input:
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                messages = [{"role": "system", "content": system_prompt}] + st.session_state.chat_history
                response = groq_client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=messages,
                    temperature=0.7,
                    max_tokens=1024,
                )
                reply = response.choices[0].message.content
            st.markdown(reply)

        st.session_state.chat_history.append({"role": "assistant", "content": reply})

    if st.session_state.chat_history:
        if st.button("Clear chat", key="clear_chat"):
            st.session_state.chat_history = []
            st.rerun()
