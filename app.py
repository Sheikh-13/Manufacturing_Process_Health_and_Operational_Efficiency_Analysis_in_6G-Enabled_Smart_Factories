from datetime import datetime, time, timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="6G Smart Factory - Process Health & Efficiency",
    layout="wide",
)

DATA_FILE = "Thales_Group_Manufacturing.csv"

# column name -> label shown in the dashboard
METRICS = {
    "Temperature_C": "Temperature (°C)",
    "Vibration_Hz": "Vibration (Hz)",
    "Power_Consumption_kW": "Power (kW)",
    "Network_Latency_ms": "Network Latency (ms)",
    "Packet_Loss_%": "Packet Loss (%)",
    "Quality_Control_Defect_Rate_%": "Defect Rate (%)",
    "Production_Speed_units_per_hr": "Production Speed (units/hr)",
    "Predictive_Maintenance_Score": "Maintenance Score",
    "Error_Rate_%": "Error Rate (%)",
}
DEFAULT_ON = [
    "Temperature_C",
    "Vibration_Hz",
    "Power_Consumption_kW",
    "Network_Latency_ms",
    "Packet_Loss_%",
]
HEALTH_COLS = ["Temperature_C", "Vibration_Hz", "Power_Consumption_kW"]

STATUS_ORDER = ["High", "Medium", "Low"]
STATUS_COLORS = {"High": "#2E9E5B", "Medium": "#F2B134", "Low": "#D64545"}
BEST_COLOR = "#2a78d6"
WORST_COLOR = "#eb6834"


# ---------------------------------------------------------------------------
# Data loading and preparation
# ---------------------------------------------------------------------------
@st.cache_data
def load_data(path):
    df = pd.read_csv(path)

    # Standardise identifiers and categorical labels
    df["Machine_ID"] = df["Machine_ID"].astype(int)
    df["Operation_Mode"] = df["Operation_Mode"].astype(str).str.strip().str.title()
    df["Efficiency_Status"] = df["Efficiency_Status"].astype(str).str.strip().str.title()

    # Combine the separate Date and Timestamp columns into one datetime, then sort
    df["Datetime"] = pd.to_datetime(
        df["Date"].astype(str).str.strip() + " " + df["Timestamp"].astype(str).str.strip(),
        format="%d-%m-%Y %H:%M:%S",
    )
    df = df.sort_values("Datetime").reset_index(drop=True)

    # Machine Health Index per row: scale temperature, vibration and power to 0-1
    # using the min and max of the full dataset (higher = worse), weight equally,
    # then report 100 x (1 - average)
    scaled = pd.concat(
        [(df[c] - df[c].min()) / (df[c].max() - df[c].min()) for c in HEALTH_COLS],
        axis=1,
    )
    df["Health_Index"] = 100 * (1 - scaled.mean(axis=1))
    return df


def machine_summary(data):
    summary = data.groupby("Machine_ID").agg(
        Records=("Machine_ID", "size"),
        Health_Index=("Health_Index", "mean"),
        Avg_Temperature=("Temperature_C", "mean"),
        Avg_Vibration=("Vibration_Hz", "mean"),
        Avg_Power=("Power_Consumption_kW", "mean"),
        Avg_Speed=("Production_Speed_units_per_hr", "mean"),
        Avg_Defect=("Quality_Control_Defect_Rate_%", "mean"),
        Error_Frequency_Index=("Error_Rate_%", "mean"),
    )
    summary["Defect_Density_Score"] = summary["Avg_Defect"] / summary["Avg_Speed"] * 1000
    return summary.reset_index()


def status_share(data, by):
    counts = (
        pd.crosstab(data[by], data["Efficiency_Status"])
        .reindex(columns=STATUS_ORDER, fill_value=0)
    )
    return counts.div(counts.sum(axis=1), axis=0) * 100


def style_axis_as_category(fig, order):
    fig.update_xaxes(type="category", categoryorder="array", categoryarray=[str(o) for o in order])
    return fig


def best_worst_bar(data, value_col, higher_is_better, axis_title, title):
    ranked = data.sort_values(value_col, ascending=not higher_is_better)
    if len(ranked) > 20:
        shown = pd.concat([ranked.head(10), ranked.tail(10)])
        groups = ["Best 10"] * 10 + ["Worst 10"] * 10
    else:
        shown = ranked
        groups = ["All machines"] * len(ranked)
    shown = shown.assign(
        Group=groups,
        Machine="Machine " + shown["Machine_ID"].astype(str),
    )
    fig = px.bar(
        shown,
        x=value_col,
        y="Machine",
        orientation="h",
        color="Group",
        color_discrete_map={
            "Best 10": BEST_COLOR,
            "Worst 10": WORST_COLOR,
            "All machines": BEST_COLOR,
        },
        text=shown[value_col].map(lambda v: f"{v:.2f}"),
        labels={value_col: axis_title},
        title=title,
    )
    fig.update_yaxes(
        categoryorder="array",
        categoryarray=list(shown["Machine"]),
        autorange="reversed",
        title_text="",
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(legend_title_text="", height=max(300, 28 * len(shown) + 110))
    return fig


try:
    df = load_data(DATA_FILE)
except FileNotFoundError:
    st.error(f"Could not find {DATA_FILE}. Place it in the same folder as app.py.")
    st.stop()

# ---------------------------------------------------------------------------
# Sidebar: user capabilities
# ---------------------------------------------------------------------------
st.sidebar.header("Filters")

machine_ids = sorted(df["Machine_ID"].unique())
sel_machines = st.sidebar.multiselect("Machine selector (empty = all)", machine_ids)

modes = sorted(df["Operation_Mode"].unique())
sel_modes = st.sidebar.multiselect("Operation mode filter (empty = all)", modes)

min_dt, max_dt = df["Datetime"].min(), df["Datetime"].max()
date_range = st.sidebar.date_input(
    "Date range",
    value=(min_dt.date(), max_dt.date()),
    min_value=min_dt.date(),
    max_value=max_dt.date(),
)
t_from = st.sidebar.time_input("Start time (on first date)", value=time(0, 0))
t_to = st.sidebar.time_input("End time (on last date)", value=time(23, 59))

st.sidebar.subheader("Metric comparison toggles")
selected_metrics = [
    col
    for col, label in METRICS.items()
    if st.sidebar.checkbox(label, value=col in DEFAULT_ON, key=f"toggle_{col}")
]

if len(date_range) < 2:
    st.info("Select both a start date and an end date in the sidebar.")
    st.stop()

start = datetime.combine(date_range[0], t_from)
end = datetime.combine(date_range[1], t_to) + timedelta(seconds=59)
if start > end:
    st.warning("The start of the date and time range is after its end.")
    st.stop()

mask = df["Datetime"].between(start, end)
if sel_machines:
    mask &= df["Machine_ID"].isin(sel_machines)
if sel_modes:
    mask &= df["Operation_Mode"].isin(sel_modes)
fdf = df[mask]

if fdf.empty:
    st.warning("No records match the current filters.")
    st.stop()

# ---------------------------------------------------------------------------
# Header and modules
# ---------------------------------------------------------------------------
st.title("Manufacturing Process Health and Operational Efficiency Analysis in 6G-Enabled Smart Factories")

tab_overview, tab_health, tab_prod, tab_eff = st.tabs(
    [
        "Factory Health Overview",
        "Machine Health Dashboard",
        "Production & Quality Panel",
        "Efficiency Diagnostics View",
    ]
)

# ---------------------------------------------------------------------------
# Module 1: Factory Health Overview
# ---------------------------------------------------------------------------
with tab_overview:
    st.subheader("Factory Health Overview")

    factory_speed = fdf["Production_Speed_units_per_hr"].mean()
    factory_defect = fdf["Quality_Control_Defect_Rate_%"].mean()

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Records", f"{len(fdf):,}")
    k2.metric("Machine Health Index", f"{fdf['Health_Index'].mean():.1f}")
    k3.metric("Average Production Speed", f"{factory_speed:.1f} units/hr")
    k4.metric("Defect Density Score", f"{factory_defect / factory_speed * 1000:.2f}")
    k5.metric("Error Frequency Index", f"{fdf['Error_Rate_%'].mean():.2f}")
    st.caption(
        "Machine Health Index = 100 x (1 - average of min-max scaled temperature, vibration and power; higher readings are worse). "
        "Defect Density Score = mean defect rate % / mean production speed x 1,000. "
        "Error Frequency Index = mean error rate %."
    )

    st.markdown("#### Overall efficiency distribution")
    counts = fdf["Efficiency_Status"].value_counts().reindex(STATUS_ORDER, fill_value=0)
    dist = pd.DataFrame(
        {
            "Efficiency_Status": counts.index,
            "Records": counts.values,
            "Share (%)": (counts.values / counts.sum() * 100).round(2),
        }
    )
    c_left, c_right = st.columns([2, 1])
    fig = px.pie(
        dist,
        names="Efficiency_Status",
        values="Records",
        hole=0.45,
        color="Efficiency_Status",
        color_discrete_map=STATUS_COLORS,
        category_orders={"Efficiency_Status": STATUS_ORDER},
    )
    c_left.plotly_chart(fig, width="stretch")
    c_right.dataframe(dist, hide_index=True, width="stretch")

    st.markdown("#### Average sensor metrics")
    if not selected_metrics:
        st.info("Switch on at least one metric in the sidebar toggles.")
    else:
        for i in range(0, len(selected_metrics), 5):
            row = selected_metrics[i : i + 5]
            cols = st.columns(5)
            for col_box, col in zip(cols, row):
                col_box.metric(METRICS[col], f"{fdf[col].mean():.2f}")

# ---------------------------------------------------------------------------
# Module 2: Machine Health Dashboard
# ---------------------------------------------------------------------------
with tab_health:
    st.subheader("Machine Health Dashboard")

    st.markdown("#### Machine-wise sensor trends (daily average)")
    if not selected_metrics:
        st.info("Switch on at least one metric in the sidebar toggles.")
    else:
        daily = (
            fdf.assign(Day=fdf["Datetime"].dt.floor("D"))
            .groupby(["Day", "Machine_ID"])[selected_metrics]
            .mean()
            .reset_index()
        )
        daily["Machine_ID"] = daily["Machine_ID"].astype(str)
        n_machines = fdf["Machine_ID"].nunique()
        for col in selected_metrics:
            fig = px.line(
                daily,
                x="Day",
                y=col,
                color="Machine_ID",
                title=METRICS[col],
                labels={col: METRICS[col], "Machine_ID": "Machine"},
            )
            fig.update_layout(showlegend=n_machines <= 10)
            st.plotly_chart(fig, width="stretch")

    st.markdown("#### Health scorecards")
    summary = machine_summary(fdf)
    ranked = summary.sort_values("Health_Index", ascending=False)

    fig = best_worst_bar(
        summary,
        "Health_Index",
        True,
        "Machine Health Index",
        "Machine Health Index: best 10 and worst 10 machines (higher is better)",
    )
    st.plotly_chart(fig, width="stretch")

    st.dataframe(
        ranked[
            [
                "Machine_ID",
                "Health_Index",
                "Avg_Temperature",
                "Avg_Vibration",
                "Avg_Power",
                "Records",
            ]
        ],
        hide_index=True,
        width="stretch",
        column_config={
            "Machine_ID": "Machine",
            "Health_Index": st.column_config.ProgressColumn(
                "Health Index", min_value=0, max_value=100, format="%.1f"
            ),
            "Avg_Temperature": st.column_config.NumberColumn("Avg Temperature (°C)", format="%.2f"),
            "Avg_Vibration": st.column_config.NumberColumn("Avg Vibration (Hz)", format="%.3f"),
            "Avg_Power": st.column_config.NumberColumn("Avg Power (kW)", format="%.2f"),
            "Records": st.column_config.NumberColumn("Records"),
        },
    )

# ---------------------------------------------------------------------------
# Module 3: Production & Quality Panel
# ---------------------------------------------------------------------------
with tab_prod:
    st.subheader("Production & Quality Panel")
    summary = machine_summary(fdf)

    st.markdown("#### Production speed vs defect rate (machine averages)")
    fig = px.scatter(
        summary,
        x="Avg_Speed",
        y="Avg_Defect",
        hover_name="Machine_ID",
        hover_data={"Defect_Density_Score": ":.2f", "Avg_Speed": ":.1f", "Avg_Defect": ":.2f"},
        labels={
            "Avg_Speed": "Average Production Speed (units/hr)",
            "Avg_Defect": "Average Defect Rate (%)",
        },
    )
    st.plotly_chart(fig, width="stretch")

    st.markdown("#### Defect Density Score by machine")
    fig = best_worst_bar(
        summary,
        "Defect_Density_Score",
        False,
        "Defect Density Score",
        "Defect Density Score: best 10 and worst 10 machines (lower is better)",
    )
    st.plotly_chart(fig, width="stretch")

    st.markdown("#### Error frequency")
    fig = best_worst_bar(
        summary,
        "Error_Frequency_Index",
        False,
        "Error Frequency Index (mean error rate %)",
        "Error Frequency Index: best 10 and worst 10 machines (lower is better)",
    )
    st.plotly_chart(fig, width="stretch")

    daily_err = (
        fdf.assign(Day=fdf["Datetime"].dt.floor("D"))
        .groupby("Day")["Error_Rate_%"]
        .mean()
        .reset_index()
    )
    fig = px.line(
        daily_err,
        x="Day",
        y="Error_Rate_%",
        labels={"Error_Rate_%": "Mean error rate (%)"},
        title="Daily mean error rate",
    )
    st.plotly_chart(fig, width="stretch")

# ---------------------------------------------------------------------------
# Module 4: Efficiency Diagnostics View
# ---------------------------------------------------------------------------
with tab_eff:
    st.subheader("Efficiency Diagnostics View")

    st.markdown("#### Efficiency_Status breakdown")
    breakdown = dist.copy()
    fig = px.bar(
        breakdown,
        x="Efficiency_Status",
        y="Records",
        color="Efficiency_Status",
        color_discrete_map=STATUS_COLORS,
        category_orders={"Efficiency_Status": STATUS_ORDER},
        text=breakdown["Share (%)"].map(lambda v: f"{v:.1f}%"),
    )
    st.plotly_chart(fig, width="stretch")

    def comparison_block(by, title, id_label):
        share = status_share(fdf, by)
        share_long = share.reset_index().melt(
            id_vars=by, var_name="Efficiency_Status", value_name="Share (%)"
        )
        share_long[by] = share_long[by].astype(str)
        fig = px.bar(
            share_long,
            x=by,
            y="Share (%)",
            color="Efficiency_Status",
            color_discrete_map=STATUS_COLORS,
            category_orders={"Efficiency_Status": STATUS_ORDER},
            labels={by: id_label},
            title=title,
        )
        style_axis_as_category(fig, share.index)
        st.plotly_chart(fig, width="stretch")

        table = share.rename(columns={s: f"{s} (%)" for s in STATUS_ORDER})
        if selected_metrics:
            means = fdf.groupby(by)[selected_metrics].mean().rename(columns=METRICS)
            table = table.join(means)
        st.dataframe(table.reset_index().rename(columns={by: id_label}), hide_index=True, width="stretch")

    st.markdown("#### Machine comparison")
    comparison_block("Machine_ID", "Efficiency_Status share by machine", "Machine")

    st.markdown("#### Operation mode comparison")
    comparison_block("Operation_Mode", "Efficiency_Status share by operation mode", "Operation mode")

    if selected_metrics:
        mode_means = fdf.groupby("Operation_Mode")[selected_metrics].mean()
        overall = fdf[selected_metrics].mean().replace(0, float("nan"))
        pct_diff = (mode_means / overall - 1) * 100
        limit = max(float(pct_diff.abs().max().max()), 0.01)
        cell_text = [
            [f"{mode_means.loc[m, c]:.2f}<br>{pct_diff.loc[m, c]:+.2f}%" for c in selected_metrics]
            for m in mode_means.index
        ]
        fig = px.imshow(
            pct_diff.rename(columns=METRICS),
            color_continuous_scale=[[0, "#eb6834"], [0.5, "#e8e6df"], [1, "#2a78d6"]],
            zmin=-limit,
            zmax=limit,
            aspect="auto",
            labels={"x": "Metric", "y": "Operation mode", "color": "% vs overall"},
            title="Average of selected metrics by operation mode (% difference from the overall average)",
        )
        fig.update_traces(text=cell_text, texttemplate="%{text}")
        fig.update_xaxes(side="top")
        st.plotly_chart(fig, width="stretch")
        st.caption(
            "Blue = above and orange = below the overall average of the filtered data. "
            "Each cell shows the mode's average and its percentage difference."
        )
    else:
        st.info("Switch on at least one metric in the sidebar toggles to compare metrics by mode.")