
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# -----------------------------------------
# 1. PAGE CONFIGURATION
# -----------------------------------------

st.set_page_config(
    page_title="ASEAN CO2 Intelligence",
    page_icon="🌏",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------
# 2. LOAD DATA
# -----------------------------------------

@st.cache_data
def load_data():
    file_path = "ASEAN_CO2_Dashboard_Cleaned.csv"
    data = pd.read_csv(file_path)

    data["year"] = pd.to_numeric(
        data["year"], errors="coerce"
    )

    numeric_columns = [
        "co2_pc", "gdp_pc", "renew_pct",
        "industry_pct", "urban_pct",
        "fdi_pct", "pop_density", "trade_pct",
        "energy_pc", "fossil_pct"
    ]

    for col in numeric_columns:
        if col in data.columns:
            data[col] = pd.to_numeric(
                data[col], errors="coerce"
            )

    return data

df = load_data()

# -----------------------------------------
# 3. NEON GLASS CSS
# -----------------------------------------

st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(
            circle at 15% 10%,
            rgba(0, 229, 255, 0.09),
            transparent 30%
        ),
        radial-gradient(
            circle at 85% 20%,
            rgba(139, 92, 246, 0.12),
            transparent 32%
        ),
        #080D1B;
    color: #F4F7FF;
}

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #101A30,
        #080D1B
    );
    border-right: 1px solid rgba(0,229,255,0.22);
}

h1, h2, h3 {
    color: #F4F7FF !important;
}

p, label, span {
    color: #D4DCEF;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

div[data-testid="stMetric"] {
    background: rgba(18, 30, 54, 0.75);
    border: 1px solid rgba(0, 229, 255, 0.28);
    border-radius: 16px;
    padding: 18px;
    box-shadow: 0 0 18px rgba(0,229,255,0.08);
}

div[data-testid="stMetricLabel"] {
    color: #A9B8D3;
}

div[data-testid="stMetricValue"] {
    color: #00E5FF;
}

.stSelectbox div[data-baseweb="select"] {
    background-color: #101C31;
}

hr {
    border-color: rgba(0,229,255,0.2);
}

</style>
""", unsafe_allow_html=True)

# -----------------------------------------
# 4. SIDEBAR NAVIGATION
# -----------------------------------------

st.sidebar.markdown(
    "# 🌏 ASEAN",
)

st.sidebar.markdown(
    "### CO2 INTELLIGENCE"
)

st.sidebar.caption(
    "Interactive Environmental Analytics"
)

st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "ASEAN Overview",
        "CO2 Trends",
        "Factors Analysis",
        "Correlation Analysis",
        "Country Comparison",
        "EKC & Robustness",
        "Functional Model Analyzer"
    ]
)

st.sidebar.divider()

st.sidebar.caption(
    "Data period: 1990–2020"
)

st.sidebar.caption(
    "Developed with Streamlit & Plotly"
)

# -----------------------------------------
# 5. OVERVIEW PAGE
# -----------------------------------------

if page == "ASEAN Overview":

    st.markdown(
        "<h1>ASEAN Environmental Intelligence</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "Explore CO₂ emissions patterns and their "
        "relationship with economic and environmental factors "
        "across ASEAN countries."
    )

    st.divider()

    # Calculate KPIs from available data
    total_countries = df["country"].nunique()
    total_observations = len(df)

    average_co2 = df["co2_pc"].mean()

    latest_year = int(df["year"].max())

    latest_data = df[
        (df["year"] == latest_year)
        & (df["co2_pc"].notna())
    ]

    latest_average = latest_data["co2_pc"].mean()

    # KPI cards
    st.markdown("### Overview at a glance")

    k1, k2, k3, k4 = st.columns(4)

    with k1:
        st.metric(
            "ASEAN Countries",
            f"{total_countries}"
        )

    with k2:
        st.metric(
            "Total Observations",
            f"{total_observations}"
        )

    with k3:
        st.metric(
            "Average CO₂ per Capita",
            f"{average_co2:.2f}"
            if pd.notna(average_co2) else "N/A"
        )

    with k4:
        st.metric(
            f"Latest Average ({latest_year})",
            f"{latest_average:.2f}"
            if pd.notna(latest_average) else "N/A"
        )

    st.divider()

    # Prepare latest available observation per country
    map_data = (
        df.dropna(subset=["co2_pc", "iso"])
        .sort_values("year")
        .groupby("country")
        .tail(1)
        .copy()
    )

    # Map and ranking
    left, right = st.columns(
        [1.6, 1],
        gap="large"
    )

    with left:

        st.markdown("### 🌏 ASEAN CO₂ Emissions Map")

        fig_map = px.choropleth(
            map_data,
            locations="iso",
            locationmode="ISO-3",
            color="co2_pc",
            hover_name="country",
            hover_data={
                "year": True,
                "co2_pc": ":.3f",
                "iso": False
            },
            color_continuous_scale=[
                "#101C31",
                "#00E5FF",
                "#8B5CF6"
            ],
            labels={
                "co2_pc": "CO₂ per capita",
                "year": "Latest available year"
            }
        )

        fig_map.update_geos(
            scope="asia",
            showland=True,
            landcolor="#101C31",
            showocean=True,
            oceancolor="#080D1B",
            showcountries=True,
            countrycolor="#53627C",
            fitbounds="locations"
        )

        fig_map.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=10, b=0),
            height=430
        )

        st.plotly_chart(
            fig_map,
            use_container_width=True
        )

        st.caption(
            "Each country displays its latest available CO₂ observation. "
            "The observation year appears on hover."
        )

    with right:

        st.markdown("### 🏆 Country Ranking")

        ranking = (
            df.groupby("country")["co2_pc"]
            .mean()
            .sort_values(ascending=True)
            .reset_index()
        )

        ranking.columns = [
            "Country",
            "Average CO₂"
        ]

        fig_rank = px.bar(
            ranking,
            x="Average CO₂",
            y="Country",
            orientation="h",
            color="Average CO₂",
            color_continuous_scale=[
                "#00E5FF",
                "#8B5CF6"
            ]
        )

        fig_rank.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            coloraxis_showscale=False,
            margin=dict(l=0, r=0, t=10, b=0),
            height=430
        )

        st.plotly_chart(
            fig_rank,
            use_container_width=True
        )

    st.divider()

    # Overall CO2 trend
    st.markdown("### 📈 ASEAN CO₂ Emissions Trend")

    yearly = (
        df.groupby("year", as_index=False)["co2_pc"]
        .mean()
    )

    fig_trend = px.line(
        yearly,
        x="year",
        y="co2_pc",
        markers=True
    )

    fig_trend.update_traces(
        line=dict(
            color="#00E5FF",
            width=3
        ),
        marker=dict(size=5)
    )

    fig_trend.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=350,
        xaxis_title="Year",
        yaxis_title="Average CO₂ per capita"
    )

    st.plotly_chart(
        fig_trend,
        use_container_width=True
    )

# -----------------------------------------
# 6. OTHER PAGE PLACEHOLDERS
# -----------------------------------------

else:

    st.title(page)

    st.info(
        "This dashboard section will be developed "
        "in the next stages."
    )

    st.write(
        "Your dataset is connected. The charts and "
        "interactive features for this page will be added next."
    )
