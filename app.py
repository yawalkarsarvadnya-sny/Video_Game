
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# Page Configuration
st.set_page_config(
    page_title="Video Game Sales Dashboard",
    page_icon="🎮",
    layout="wide"
)

# Custom Styling
st.markdown("""
<style>
.main {background-color: #f7f8fc;}
[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #e8eaf0;
    padding: 16px;
    border-radius: 12px;
}
h1, h2, h3 {color: #20243a;}
</style>
""", unsafe_allow_html=True)

st.title("🎮 Video Game Sales Analysis")
st.caption("Interactive Dashboard using Python, Pandas, Plotly and Streamlit")

# Load Dataset
@st.cache_data
def load_data(file):
    return pd.read_csv(file)

uploaded_file = st.sidebar.file_uploader(
    "Upload Video Game Sales CSV",
    type=["csv"]
)

try:
    if uploaded_file is not None:
        df = load_data(uploaded_file)
    else:
        df = load_data("vgsales.csv")

    df = df.copy()

except FileNotFoundError:
    st.warning("Please upload your vgsales.csv file.")
    st.stop()

except Exception as e:
    st.error(f"Error loading dataset: {e}")
    st.stop()

# Required Columns
required_columns = [
    "Name", "Platform", "Year", "Genre", "Publisher",
    "NA_Sales", "EU_Sales", "JP_Sales",
    "Other_Sales", "Global_Sales"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    st.error(f"Missing columns: {missing_columns}")
    st.stop()

# Data Cleaning
df["Year"] = pd.to_numeric(
    df["Year"], errors="coerce"
).fillna(0)

df["Publisher"] = df["Publisher"].fillna("Unknown")
df["Name"] = df["Name"].fillna("Unknown")
df["Platform"] = df["Platform"].fillna("Unknown")
df["Genre"] = df["Genre"].fillna("Unknown")

numeric_columns = [
    "NA_Sales", "EU_Sales", "JP_Sales",
    "Other_Sales", "Global_Sales"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(
        df[col], errors="coerce"
    ).fillna(0)

st.sidebar.caption(f"Rows loaded: {len(df):,}")

# Outlier Removal
remove_outliers = st.sidebar.checkbox(
    "Remove Global Sales Outliers",
    value=False
)

if remove_outliers and not df.empty:
    q1 = df["Global_Sales"].quantile(0.25)
    q3 = df["Global_Sales"].quantile(0.75)
    iqr = q3 - q1

    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    df = df[
        df["Global_Sales"].between(lower, upper)
    ].copy()

# Sidebar Filters
st.sidebar.header("Filters")

platform_options = sorted(df["Platform"].unique())
genre_options = sorted(df["Genre"].unique())
publisher_options = sorted(df["Publisher"].unique())

selected_platforms = st.sidebar.multiselect(
    "Select Platform",
    platform_options,
    default=platform_options
)

selected_genres = st.sidebar.multiselect(
    "Select Genre",
    genre_options,
    default=genre_options
)

selected_publishers = st.sidebar.multiselect(
    "Select Publisher",
    publisher_options,
    default=publisher_options
)

filtered_df = df[
    df["Platform"].isin(selected_platforms)
    & df["Genre"].isin(selected_genres)
    & df["Publisher"].isin(selected_publishers)
].copy()

if filtered_df.empty:
    st.warning("No data found. Change your filters.")
    st.stop()

# Overall Statistics
st.subheader("📊 Overall Statistics")

total_games = filtered_df["Name"].nunique()
total_sales = filtered_df["Global_Sales"].sum()
total_platforms = filtered_df["Platform"].nunique()
total_publishers = filtered_df["Publisher"].nunique()
average_sales = filtered_df["Global_Sales"].mean()

k1, k2, k3, k4, k5 = st.columns(5)

k1.metric("Unique Games", f"{total_games:,}")
k2.metric("Global Sales", f"{total_sales:,.2f} M")
k3.metric("Platforms", total_platforms)
k4.metric("Publishers", total_publishers)
k5.metric("Average Sales", f"{average_sales:.2f} M")

st.divider()

# Dashboard Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Overview",
    "Platform Analysis",
    "Genre Analysis",
    "Publisher Analysis",
    "Regional Analysis"
])

# TAB 1: Overview
with tab1:

    st.subheader("Global Sales Distribution")

    left, right = st.columns(2)

    with left:
        fig = px.histogram(
            filtered_df,
            x="Global_Sales",
            nbins=40,
            title="Global Sales Distribution",
            color_discrete_sequence=["#6474d9"]
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        fig = px.box(
            filtered_df,
            y="Global_Sales",
            title="Global Sales Box Plot",
            color_discrete_sequence=["#ed9b40"]
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top 10 Selling Games")

    top_games = (
        filtered_df.groupby("Name", as_index=False)
        ["Global_Sales"].sum()
        .nlargest(10, "Global_Sales")
        .sort_values("Global_Sales", ascending=True)
    )

    fig = px.bar(
        top_games,
        x="Global_Sales",
        y="Name",
        orientation="h",
        title="Top 10 Games by Global Sales",
        text_auto=".2f",
        color="Global_Sales",
        color_continuous_scale="Blues"
    )

    st.plotly_chart(fig, use_container_width=True)

    with st.expander("Descriptive Statistics"):
        st.dataframe(
            filtered_df.describe(include="all"),
            use_container_width=True
        )

# TAB 2: Platform Analysis
with tab2:

    st.subheader("Platform Performance Analysis")

    platform_sales = (
        filtered_df.groupby("Platform", as_index=False)
        .agg(
            Total_Sales=("Global_Sales", "sum"),
            Average_Sales=("Global_Sales", "mean")
        )
        .sort_values("Total_Sales", ascending=False)
    )

    fig = px.bar(
        platform_sales,
        x="Platform",
        y="Total_Sales",
        title="Platform vs Global Sales",
        color="Total_Sales",
        color_continuous_scale="Blues"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Platform Sales Summary")
    st.dataframe(platform_sales, use_container_width=True)

    yearly_platform = (
        filtered_df[filtered_df["Year"] > 0]
        .groupby(["Year", "Platform"], as_index=False)
        ["Global_Sales"].sum()
    )

    if not yearly_platform.empty:

        fig = px.line(
            yearly_platform,
            x="Year",
            y="Global_Sales",
            color="Platform",
            title="Year-wise Sales by Platform"
        )

        st.plotly_chart(fig, use_container_width=True)

# TAB 3: Genre Analysis
with tab3:

    st.subheader("Genre Performance Analysis")

    genre_sales = (
        filtered_df.groupby("Genre", as_index=False)
        .agg(
            Total_Sales=("Global_Sales", "sum"),
            Average_Sales=("Global_Sales", "mean")
        )
        .sort_values("Total_Sales", ascending=False)
    )

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            genre_sales,
            x="Genre",
            y="Total_Sales",
            title="Genre vs Global Sales",
            color="Total_Sales",
            color_continuous_scale="Purples"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        fig = px.pie(
            genre_sales,
            names="Genre",
            values="Total_Sales",
            title="Global Sales Share by Genre",
            hole=0.35
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Sales Trends by Year and Genre")

    trends = (
        filtered_df[filtered_df["Year"] > 0]
        .groupby(["Year", "Genre"], as_index=False)
        ["Global_Sales"].sum()
    )

    if not trends.empty:

        fig = px.line(
            trends,
            x="Year",
            y="Global_Sales",
            color="Genre",
            title="Sales Data by Year and Genre"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(genre_sales, use_container_width=True)

# TAB 4: Publisher Analysis
with tab4:

    st.subheader("Publisher Performance Analysis")

    publisher_sales = (
        filtered_df.groupby("Publisher", as_index=False)
        ["Global_Sales"].sum()
        .sort_values("Global_Sales", ascending=False)
    )

    top_publishers = (
        publisher_sales.head(10)
        .sort_values("Global_Sales", ascending=True)
    )

    fig = px.bar(
        top_publishers,
        x="Global_Sales",
        y="Publisher",
        orientation="h",
        title="Top 10 Publishers by Global Sales",
        color="Global_Sales",
        color_continuous_scale="Teal"
    )

    st.plotly_chart(fig, use_container_width=True)

    regional_columns = [
        "NA_Sales", "EU_Sales",
        "JP_Sales", "Other_Sales"
    ]

    publisher_region = (
        filtered_df.groupby("Publisher")[regional_columns]
        .sum()
        .sort_values("NA_Sales", ascending=False)
        .head(10)
        .reset_index()
    )

    st.subheader("Publisher Regional Sales")

    publisher_region_long = publisher_region.melt(
        id_vars="Publisher",
        value_vars=regional_columns,
        var_name="Region",
        value_name="Sales"
    )

    fig = px.bar(
        publisher_region_long,
        x="Publisher",
        y="Sales",
        color="Region",
        barmode="group",
        title="Regional Sales of Top Publishers"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        publisher_sales.head(10),
        use_container_width=True
    )

# TAB 5: Regional Analysis
with tab5:

    st.subheader("Regional Sales Analysis")

    region_columns = [
        "NA_Sales", "EU_Sales",
        "JP_Sales", "Other_Sales"
    ]

    region_sales = (
        filtered_df[region_columns]
        .sum()
        .rename_axis("Region")
        .reset_index(name="Sales")
    )

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            region_sales,
            x="Region",
            y="Sales",
            title="Total Sales by Region",
            color="Region"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        fig = px.pie(
            region_sales,
            names="Region",
            values="Sales",
            title="Regional Sales Distribution",
            hole=0.35
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top 10 Games in Each Region")

    region_labels = {
        "NA_Sales": "North America",
        "EU_Sales": "Europe",
        "JP_Sales": "Japan",
        "Other_Sales": "Other Regions"
    }

    selected_region = st.selectbox(
        "Choose a Region",
        region_columns,
        format_func=lambda x: region_labels[x]
    )

    top_region_games = (
        filtered_df.groupby("Name", as_index=False)
        [selected_region].sum()
        .nlargest(10, selected_region)
        .sort_values(selected_region, ascending=True)
    )

    fig = px.bar(
        top_region_games,
        x=selected_region,
        y="Name",
        orientation="h",
        title=f"Top 10 Games - {region_labels[selected_region]}",
        color=selected_region,
        color_continuous_scale="Oranges"
    )

    st.plotly_chart(fig, use_container_width=True)

# Dataset Display
st.divider()

st.subheader("📁 Filtered Dataset")

st.dataframe(filtered_df, use_container_width=True)

# Download CSV
csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Data as CSV",
    data=csv_data,
    file_name="filtered_video_game_sales.csv",
    mime="text/csv"
)

st.caption("Video Game Sales Analysis | Created using Streamlit")

