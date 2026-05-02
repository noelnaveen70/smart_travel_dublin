# Smart Travel Insights for Dublin — Streamlit Dashboard
# Run with: streamlit run dashboard.py
import streamlit as st
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import stats as scipy_stats
import warnings
warnings.filterwarnings("ignore")

# PAGE CONFIG
st.set_page_config(
    page_title  = "Smart Travel Insights — Dublin",
    page_icon   = "🚌",
    layout      = "wide",
    initial_sidebar_state = "collapsed",
)

# CUSTOM CSS
st.markdown("""
<style>
    .stApp { background-color: #0f172a; color: #e2e8f0; }
    section[data-testid="stSidebar"] { background-color: #1e293b; }
    section[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
    [data-testid="metric-container"] {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 12px 16px;
    }
    [data-testid="metric-container"] label {
        color: #94a3b8 !important;
        font-size: 0.75rem !important;
    }
    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        color: #38bdf8 !important;
        font-size: 1.8rem !important;
        font-weight: 700 !important;
    }
    h1, h2, h3 { color: #e2e8f0 !important; }
    .stTabs [data-baseweb="tab-list"] {
        background-color: #1e293b;
        border-radius: 8px;
        padding: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        color: #94a3b8;
        background-color: transparent;
        border-radius: 6px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #0f172a !important;
        color: #38bdf8 !important;
        border-top: 2px solid #38bdf8;
    }
    .js-plotly-plot { border-radius: 10px; }
    hr { border-color: #334155; }
</style>
""", unsafe_allow_html=True)


# DATABASE CONNECTION
@st.cache_resource
def get_engine():
    return create_engine(
        "postgresql+psycopg2://postgres:postgres@localhost:5432/dublin_transit"
    )

@st.cache_data(ttl=3600)
def load(sql):
    engine = get_engine()
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn)


# LOAD ALL DATA (cached)
@st.cache_data(ttl=3600)
def load_all():
    ctx        = load("SELECT * FROM daily_context ORDER BY date")
    trip_sum   = load("SELECT * FROM trip_summary")
    stop_act   = load("SELECT * FROM stop_activity WHERE stop_lat IS NOT NULL")
    bike_stat  = load("SELECT * FROM bike_station_status WHERE lat IS NOT NULL")
    bike_links = load("SELECT * FROM bike_transit_links")
    holidays   = load("SELECT * FROM holidays_clean ORDER BY date")

    ctx["date"]      = pd.to_datetime(ctx["date"])
    holidays["date"] = pd.to_datetime(holidays["date"])

    def mm_rating(row):
        d = row.get("distance_to_stop_km", 99)
        t = row.get("total_trips", 0) or 0
        if d < 0.1 and t > 1000: return "Excellent"
        if d < 0.2 and t > 500:  return "Good"
        if d < 0.3:               return "Moderate"
        return "Limited"
    bike_links["multimodal_rating"] = bike_links.apply(mm_rating, axis=1)

    return ctx, trip_sum, stop_act, bike_stat, bike_links, holidays

ctx, trip_sum, stop_act, bike_stat, bike_links, holidays = load_all()


# COLOUR PALETTES
SEASON_PAL  = {"Winter":"#1d4e89","Spring":"#2a9d8f","Summer":"#f4a261","Autumn":"#d62839"}
TIER_PAL    = {"High":"#1d4e89","Medium":"#f4a261","Low":"#adb5bd"}
WEATHER_PAL = {
    "Clear":"#f4a261","Partly Cloudy":"#adb5bd","Overcast":"#6c757d",
    "Light Rain":"#1d4e89","Heavy Rain":"#d62839","Cold/Frost":"#a8dadc"
}
MM_PAL      = {"Excellent":"#1d4e89","Good":"#2a9d8f","Moderate":"#f4a261","Limited":"#adb5bd"}
PLOTLY_THEME = dict(
    paper_bgcolor = "rgba(0,0,0,0)",
    plot_bgcolor  = "rgba(30,41,59,0.5)",
    font          = dict(color="#e2e8f0"),
    xaxis         = dict(gridcolor="#334155", zerolinecolor="#334155"),
    yaxis         = dict(gridcolor="#334155", zerolinecolor="#334155"),
)

def dark(fig, height=380):
    fig.update_layout(**PLOTLY_THEME, height=height, margin=dict(t=40,b=20,l=10,r=10))
    return fig


# SIDEBAR — Info only (no filters)
with st.sidebar:
    st.markdown("### About This Dashboard")
    st.markdown("""
    **Project:** Smart Travel Insights for Dublin

    **Datasets:**
    - GTFS Transit (TFI)
    - Open-Meteo Weather API
    - Dublin Bikes GBFS API
    - Nager Public Holidays API

    ---

    **Research Questions:**
    - **RQ1** Network & Bike-Share
    - **RQ2** Weather Impact
    - **RQ3** Holiday Effects
    - **RQ4** Multimodal Coverage

    ---
    **NCI MSc Data Analytics**
    Semester 1, 2026/27
    """)


# HEADER
st.markdown("""
<h1 style='color:#e2e8f0; font-size:1.8rem; font-weight:800; margin-bottom:0;'>
    🚌 Smart Travel Insights for Dublin
</h1>
<p style='color:#94a3b8; font-size:0.85rem; margin-top:4px;'>
    Transport · Weather · Bike-Share · Holidays &nbsp;|&nbsp; NCI MSc Data Analytics
</p>
<hr>
""", unsafe_allow_html=True)


# KPI ROW
k1,k2,k3,k4,k5,k6,k7,k8 = st.columns(8)
k1.metric("Routes",           f"{trip_sum['route_short_name'].nunique():,}")
k2.metric("Scheduled Trips",  f"{len(trip_sum):,}")
k3.metric("Transit Stops",    f"{len(stop_act):,}")
k4.metric("Bike Stations",    f"{len(bike_stat)}")
k5.metric("Bike Capacity",    f"{int(bike_stat['capacity'].sum()):,}")
k6.metric("Public Holidays",  f"{int(ctx['is_holiday'].sum())}")
k7.metric("Rainy Days",       f"{int((ctx['total_precip_mm']>2).sum())}")
best_month = ctx.groupby("month")["cycling_score"].mean().idxmax()
k8.metric("Best Cycling Month", best_month[:3])

st.markdown("<hr>", unsafe_allow_html=True)


# TABS
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "RQ1 — Network & Bikes",
    "RQ2 — Weather Impact",
    "RQ3 — Holidays",
    "RQ4 — Coverage",
    "Maps",
])


# TAB 1 — RQ1: Network & Bike-Share
with tab1:
    st.subheader("RQ1 — How does bike-share relate to transit stop activity?")

    col1, col2 = st.columns([1, 1.8])

    with col1:
        rt = trip_sum["route_type_label"].value_counts().reset_index()
        rt.columns = ["type","trips"]
        fig = px.pie(rt, values="trips", names="type", hole=0.42,
                     title="Trips by Route Type",
                     color_discrete_sequence=px.colors.qualitative.Set2)
        st.plotly_chart(dark(fig, 340), use_container_width=True)

    with col2:
        top15 = stop_act.sort_values("total_trips", ascending=False).head(15)
        fig = px.bar(top15[::-1], x="total_trips", y="stop_name",
                     orientation="h", title="Top 15 Busiest Transit Stops",
                     color="activity_tier", color_discrete_map=TIER_PAL,
                     labels={"total_trips":"Trips","stop_name":""})
        st.plotly_chart(dark(fig, 420), use_container_width=True)

    hourly = (
        trip_sum[trip_sum["start_hour"].notna() & trip_sum["route_type_label"].notna()]
        .groupby(["start_hour","route_type_label"]).size().reset_index(name="trips")
    )
    fig = px.bar(hourly, x="start_hour", y="trips", color="route_type_label",
                 barmode="stack", title="Scheduled Trips by Hour of Day",
                 labels={"start_hour":"Hour","trips":"Trips","route_type_label":"Type"},
                 color_discrete_sequence=px.colors.qualitative.Set2)
    fig.add_vrect(x0=6,  x1=9,  fillcolor="orange", opacity=0.1,
                  annotation_text="AM Peak", annotation_position="top left")
    fig.add_vrect(x0=15, x1=18, fillcolor="green",  opacity=0.1,
                  annotation_text="PM Peak", annotation_position="top left")
    st.plotly_chart(dark(fig, 340), use_container_width=True)

    st.markdown("---")
    col3, col4 = st.columns(2)

    with col3:
        top_cap = bike_stat.sort_values("capacity", ascending=False).head(15)
        fig = px.bar(top_cap[::-1], x="capacity", y="name",
                     orientation="h",
                     color="station_size",
                     color_discrete_map={"Large":"#1d4e89","Medium":"#f4a261","Small":"#adb5bd"},
                     title="Top 15 Bike Stations by Capacity",
                     labels={"capacity":"Capacity","name":""})
        st.plotly_chart(dark(fig, 420), use_container_width=True)

    with col4:
        totals = bike_stat[["mechanical_bikes","electric_bikes"]].sum()
        fig = px.pie(
            values=[totals["mechanical_bikes"], totals["electric_bikes"]],
            names=["Mechanical","Electric"],
            title="Fleet: Mechanical vs Electric Bikes",
            color_discrete_sequence=["#1d4e89","#2a9d8f"],
            hole=0.35
        )
        st.plotly_chart(dark(fig, 300), use_container_width=True)

        fig = px.scatter(
            bike_links.dropna(subset=["total_trips"]),
            x="distance_to_stop_km", y="total_trips",
            color="activity_tier", color_discrete_map=TIER_PAL,
            size="bike_capacity", size_max=14,
            hover_name="bike_station_name",
            title="Bike Station Distance to Transit vs Stop Activity",
            labels={"distance_to_stop_km":"Distance (km)","total_trips":"Transit Trips"}
        )
        st.plotly_chart(dark(fig, 300), use_container_width=True)


# TAB 2 — RQ2: Weather Impact
with tab2:
    st.subheader("RQ2 — Does weather impact multimodal travel behaviour?")

    # Weather timeline — full year, no filter
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Scatter(x=ctx["date"], y=ctx["avg_temp_c"],
                   name="Avg Temp (°C)", line=dict(color="#d62839", width=2),
                   fill="tozeroy", fillcolor="rgba(214,40,57,0.07)"),
        secondary_y=False
    )
    fig.add_trace(
        go.Bar(x=ctx["date"], y=ctx["total_precip_mm"],
               name="Precipitation (mm)", marker_color="#1d4e89", opacity=0.6),
        secondary_y=True
    )
    for _, hr in ctx[ctx["is_holiday"]==1].iterrows():
        fig.add_vline(x=str(hr["date"])[:10], line_width=1.5,
                      line_dash="dot", line_color="#a855f7")
    fig.update_layout(
        **PLOTLY_THEME, height=320, margin=dict(t=50,b=30),
        title="Temperature & Precipitation — Purple lines = Public Holidays",
        legend=dict(orientation="h", y=-0.25)
    )
    fig.update_yaxes(title_text="Temperature (°C)",  secondary_y=False,
                     gridcolor="#334155", color="#e2e8f0")
    fig.update_yaxes(title_text="Precipitation (mm)", secondary_y=True,
                     gridcolor="#334155", color="#e2e8f0")
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        monthly = (
            ctx.assign(month_num=ctx["date"].dt.month)
            .groupby(["month","month_num","season"])
            .agg(avg_score=("cycling_score","mean"),
                 avg_trips =("total_bike_trips","mean"))
            .reset_index().sort_values("month_num")
        )
        fig = px.bar(monthly, x="month", y="avg_score",
                     color="season", color_discrete_map=SEASON_PAL,
                     title="Avg Cycling Suitability Score by Month (0-10)",
                     labels={"avg_score":"Score","month":""})
        fig.add_hline(y=7, line_dash="dash", line_color="#2a9d8f",
                      annotation_text="Good threshold (7)",
                      annotation_font_color="#2a9d8f")
        st.plotly_chart(dark(fig, 320), use_container_width=True)

    with col2:
        mask = ctx["avg_temp_c"].notna() & ctx["total_bike_trips"].notna()
        slope, intercept, r, p, _ = scipy_stats.linregress(
            ctx.loc[mask,"avg_temp_c"], ctx.loc[mask,"total_bike_trips"]
        )
        fig = px.scatter(ctx, x="avg_temp_c", y="total_bike_trips",
                         color="season", color_discrete_map=SEASON_PAL,
                         trendline="ols",
                         title=f"Temperature vs Daily Bike Trips  (r={r:.2f}, p={p:.3f})",
                         labels={"avg_temp_c":"Avg Temp (°C)",
                                 "total_bike_trips":"Bike Trips"})
        st.plotly_chart(dark(fig, 320), use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        fig = px.box(ctx, x="weather_condition", y="total_bike_trips",
                     color="weather_condition", color_discrete_map=WEATHER_PAL,
                     title="Bike Trip Distribution by Weather Condition",
                     labels={"weather_condition":"Condition",
                             "total_bike_trips":"Bike Trips"})
        fig.update_layout(showlegend=False)
        st.plotly_chart(dark(fig, 340), use_container_width=True)

    with col4:
        seasonal = (
            ctx.groupby("season")
            .agg(avg_trips=("total_bike_trips","mean"),
                 avg_temp  =("avg_temp_c","mean"),
                 avg_score =("cycling_score","mean"))
            .reset_index()
        )
        fig = px.bar(seasonal, x="season", y="avg_trips",
                     color="season", color_discrete_map=SEASON_PAL,
                     title="Avg Daily Bike Trips by Season",
                     labels={"avg_trips":"Avg Trips","season":""})
        st.plotly_chart(dark(fig, 340), use_container_width=True)

    st.markdown("#### Demand Pressure Calendar")
    pmap = {"Normal":1,"Medium":2,"High":3,"Very High":4}
    ctx_hp = ctx.copy()
    ctx_hp["pn"] = ctx_hp["demand_pressure"].map(pmap)
    day_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    hm = ctx_hp.pivot_table(index="week_number", columns="day_of_week",
                              values="pn", aggfunc="first")
    hm = hm.reindex(columns=[d for d in day_order if d in hm.columns])
    fig = px.imshow(hm,
                    color_continuous_scale=["#e9ecef","#f4a261","#d62839","#6a040f"],
                    title="Travel Demand Pressure (1=Normal → 4=Very High)",
                    labels={"x":"Day","y":"Week","color":"Level"})
    fig.update_layout(**PLOTLY_THEME, height=500, margin=dict(t=50,b=10),
                       coloraxis_colorbar=dict(
                           title="Level",
                           tickvals=[1,2,3,4],
                           ticktext=["Normal","Medium","High","Very High"]
                       ))
    st.plotly_chart(fig, use_container_width=True)


# TAB 3 — RQ3: Holidays
with tab3:
    st.subheader("RQ3 — How do public holidays affect service availability?")

    col1, col2 = st.columns([1, 1.5])

    with col1:
        hol_comp = ctx.groupby("is_holiday").agg(
            avg_bike_trips = ("total_bike_trips","mean"),
            avg_temp       = ("avg_temp_c","mean"),
            days           = ("date","count"),
        ).reset_index()
        hol_comp["label"] = hol_comp["is_holiday"].map(
            {0:"Non-Holiday", 1:"Public Holiday"}
        )
        fig = px.bar(hol_comp, x="label", y="avg_bike_trips",
                     color="label",
                     color_discrete_map={"Non-Holiday":"#1d4e89","Public Holiday":"#d62839"},
                     title="Avg Daily Bike Trips: Holiday vs Non-Holiday",
                     text=hol_comp["avg_bike_trips"].round(0).astype(int),
                     labels={"avg_bike_trips":"Avg Trips","label":""})
        fig.update_traces(textposition="outside")
        fig.update_layout(showlegend=False)
        st.plotly_chart(dark(fig, 300), use_container_width=True)

        day_type_data = load("""
            SELECT c.day_type,
                   COUNT(DISTINCT t.trip_id)  AS total_trips,
                   COUNT(DISTINCT t.route_id) AS active_routes
            FROM trips_clean t
            JOIN calendar_clean c ON t.service_id = c.service_id
            GROUP BY c.day_type ORDER BY total_trips DESC
        """)
        fig = px.bar(day_type_data, x="day_type", y="total_trips",
                     color="day_type",
                     color_discrete_sequence=["#1d4e89","#2a9d8f","#f4a261","#adb5bd"],
                     title="Scheduled Trips by Service Day Type",
                     labels={"total_trips":"Trips","day_type":""})
        fig.update_layout(showlegend=False)
        st.plotly_chart(dark(fig, 300), use_container_width=True)

    with col2:
        hol_ctx = holidays.merge(
            ctx[["date","avg_temp_c","total_precip_mm","weather_condition",
                  "total_bike_trips","cycling_score","demand_pressure"]],
            on="date", how="left"
        )
        hol_ctx["date_str"]         = hol_ctx["date"].dt.strftime("%Y-%m-%d")
        hol_ctx["avg_temp_c"]       = hol_ctx["avg_temp_c"].round(1)
        hol_ctx["cycling_score"]    = hol_ctx["cycling_score"].round(1)
        hol_ctx["total_bike_trips"] = hol_ctx["total_bike_trips"].fillna(0).astype(int)

        st.markdown("**All Irish Public Holidays**")
        st.dataframe(
            hol_ctx[["date_str","name","weather_condition","avg_temp_c",
                      "total_bike_trips","cycling_score","demand_pressure"]]
            .rename(columns={
                "date_str"         : "Date",
                "name"             : "Holiday",
                "weather_condition": "Weather",
                "avg_temp_c"       : "Temp (°C)",
                "total_bike_trips" : "Bike Trips",
                "cycling_score"    : "Cycling Score",
                "demand_pressure"  : "Demand",
            }),
            use_container_width=True,
            hide_index=True,
        )

        fig = px.bar(hol_ctx.sort_values("total_bike_trips"),
                     x="total_bike_trips", y="name",
                     orientation="h",
                     color="cycling_score",
                     color_continuous_scale=["#d62839","#f4a261","#2a9d8f"],
                     title="Bike Trips on Each Public Holiday",
                     labels={"total_bike_trips":"Bike Trips","name":""})
        st.plotly_chart(dark(fig, 320), use_container_width=True)


# TAB 4 — RQ4: Multimodal Coverage
with tab4:
    st.subheader("RQ4 — Which areas have the best multimodal transport coverage?")

    col1, col2 = st.columns(2)

    with col1:
        rating_counts = bike_links["multimodal_rating"].value_counts().reset_index()
        rating_counts.columns = ["rating","count"]
        fig = px.pie(rating_counts, values="count", names="rating",
                     color="rating", color_discrete_map=MM_PAL,
                     hole=0.4, title="Multimodal Coverage Rating Distribution")
        st.plotly_chart(dark(fig, 320), use_container_width=True)

        durations = load("""
            SELECT route_type_label, trip_duration_mins
            FROM trip_summary
            WHERE trip_duration_mins BETWEEN 2 AND 150
              AND route_type_label IS NOT NULL
        """)
        fig = px.violin(durations, x="route_type_label", y="trip_duration_mins",
                        color="route_type_label",
                        color_discrete_sequence=px.colors.qualitative.Set2,
                        box=True, title="Trip Duration Distribution by Route Type",
                        labels={"trip_duration_mins":"Duration (min)",
                                "route_type_label":""})
        fig.update_layout(showlegend=False)
        st.plotly_chart(dark(fig, 360), use_container_width=True)

    with col2:
        top_mm = bike_links.dropna(subset=["total_trips"]).nlargest(15,"total_trips")
        fig = px.bar(top_mm[::-1], x="total_trips", y="bike_station_name",
                     orientation="h",
                     color="multimodal_rating", color_discrete_map=MM_PAL,
                     title="Top 15 Bike Stations by Nearby Transit Activity",
                     labels={"total_trips":"Transit Trips at Nearest Stop",
                             "bike_station_name":""})
        st.plotly_chart(dark(fig, 460), use_container_width=True)

        fig = px.histogram(bike_links, x="distance_to_stop_km",
                           nbins=30, color_discrete_sequence=["#1d4e89"],
                           title="Distribution of Bike → Transit Stop Distances",
                           labels={"distance_to_stop_km":"Distance (km)"})
        mean_dist = bike_links["distance_to_stop_km"].mean()
        fig.add_vline(x=mean_dist, line_dash="dash", line_color="#f4a261",
                      annotation_text=f"Mean: {mean_dist:.2f} km",
                      annotation_font_color="#f4a261")
        st.plotly_chart(dark(fig, 280), use_container_width=True)

    st.markdown("#### Full Correlation Matrix")
    corr_cols = ["avg_temp_c","total_precip_mm","avg_wind_kmh","avg_cloud_pct",
                 "cycling_score","total_bike_trips","is_holiday","is_weekend"]
    corr_df = ctx[corr_cols].copy()
    corr_df.columns = ["Avg Temp","Precip","Wind","Cloud",
                        "Cycling Score","Bike Trips","Is Holiday","Is Weekend"]
    corr_mat = corr_df.corr().round(3)
    fig = px.imshow(corr_mat, text_auto=True, color_continuous_scale="RdBu_r",
                    zmin=-1, zmax=1, aspect="auto",
                    title="Pearson Correlation Matrix — All Variables")
    fig.update_layout(**PLOTLY_THEME, height=420, margin=dict(t=50,b=10))
    st.plotly_chart(fig, use_container_width=True)


# TAB 5 — Maps
with tab5:
    st.subheader("Interactive Maps")

    map_choice = st.radio(
        "Select Map",
        ["Bike Stations", "Transit Stops", "Both"],
        horizontal=True
    )

    if map_choice in ["Bike Stations", "Both"]:
        st.markdown("#### Dublin Bike Stations")
        fig_bike_map = px.scatter_mapbox(
            bike_stat, lat="lat", lon="lon",
            hover_name="name",
            hover_data={"capacity":True,"num_bikes_available":True,
                        "electric_pct":True,"lat":False,"lon":False},
            color="station_size",
            color_discrete_map={"Large":"#d62839","Medium":"#f4a261","Small":"#adb5bd"},
            size="capacity", size_max=18,
            zoom=12, mapbox_style="carto-positron",
            title="Dublin Bike Stations — Size = Capacity"
        )
        fig_bike_map.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor ="rgba(0,0,0,0)",
            font=dict(color="#e2e8f0"),
            height=500, margin=dict(t=40,b=0,l=0,r=0)
        )
        st.plotly_chart(fig_bike_map, use_container_width=True)

    if map_choice in ["Transit Stops","Both"]:
        st.markdown("#### Dublin Transit Stops")
        fig_stop_map = px.scatter_mapbox(
            stop_act, lat="stop_lat", lon="stop_lon",
            hover_name="stop_name",
            hover_data={"total_trips":True,"activity_tier":True,
                        "stop_lat":False,"stop_lon":False},
            color="activity_tier", color_discrete_map=TIER_PAL,
            size="total_trips", size_max=14,
            zoom=12, mapbox_style="carto-positron",
            title="Dublin Transit Stops — Size = Trip Volume"
        )
        fig_stop_map.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor ="rgba(0,0,0,0)",
            font=dict(color="#e2e8f0"),
            height=500, margin=dict(t=40,b=0,l=0,r=0)
        )
        st.plotly_chart(fig_stop_map, use_container_width=True)


# FOOTER
st.markdown("<hr>", unsafe_allow_html=True)
st.markdown("""
<p style='color:#475569; font-size:0.75rem; text-align:center;'>
Smart Travel Insights for Dublin — NCI MSc Data Analytics, Semester 1 2026/27
&nbsp;|&nbsp;
Data sources: TFI GTFS · Open-Meteo ERA5 · Dublin Bikes GBFS · Nager.Date
</p>
""", unsafe_allow_html=True)