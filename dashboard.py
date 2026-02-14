import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import plotly.express as px

# -----------------------------
# DATABASE CONNECTION
# -----------------------------
engine = create_engine("sqlite:///gold.db")

@st.cache_data
def load_data():
    query = "SELECT * FROM dataset_gold"
    df = pd.read_sql(query, engine)
    df["Timestamp"] = pd.to_datetime(df["Timestamp"])
    return df


df = load_data()

st.title("🚖 Ride Booking Analytics Dashboard")

# -----------------------------
# FILTERS
# -----------------------------
st.sidebar.header("Filters")

min_date = df["Timestamp"].min()
max_date = df["Timestamp"].max()

date_range = st.sidebar.date_input(
    "Select Date Range",
    [min_date, max_date]
)

vehicle_types = st.sidebar.multiselect(
    "Vehicle Type",
    options=df["Vehicle_Type"].dropna().unique(),
    default=df["Vehicle_Type"].dropna().unique()
)

# Apply filters
filtered_df = df.copy()

if len(date_range) == 2:
    start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    filtered_df = filtered_df[
        (filtered_df["Timestamp"] >= start) &
        (filtered_df["Timestamp"] <= end)
    ]

filtered_df = filtered_df[
    filtered_df["Vehicle_Type"].isin(vehicle_types)
]

# -----------------------------
# KPI SECTION
# -----------------------------
st.header("📊 Key Performance Indicators")

total_bookings = len(filtered_df)
successful_bookings = len(filtered_df[filtered_df["Booking_Status"] == "Completed"])
total_revenue = filtered_df["Booking_Value"].sum()
success_rate = (successful_bookings / total_bookings * 100) if total_bookings else 0

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Bookings", total_bookings)
col2.metric("Successful Bookings", successful_bookings)
col3.metric("Total Revenue", f"{total_revenue:,.0f}")
col4.metric("Success Rate %", f"{success_rate:.2f}")

# -----------------------------
# PIE CHARTS
# -----------------------------
st.header("🥧 Distribution Analysis")

col1, col2 = st.columns(2)

# Cancellation Reasons
cancel_df = filtered_df[
    filtered_df["Unified_Cancellation_Reason"].notna()
]

fig_cancel = px.pie(
    cancel_df,
    names="Unified_Cancellation_Reason",
    title="Cancellation Reasons Distribution"
)

col1.plotly_chart(fig_cancel, use_container_width=True)

# Payment Methods
fig_payment = px.pie(
    filtered_df,
    names="Payment_Method",
    title="Payment Methods Distribution"
)

col2.plotly_chart(fig_payment, use_container_width=True)

# -----------------------------
# BAR CHARTS
# -----------------------------
st.header("📊 Vehicle Analysis")

col1, col2 = st.columns(2)

# Trips per vehicle
vehicle_counts = filtered_df.groupby("Vehicle_Type").size().reset_index(name="Trips")

fig_vehicle = px.bar(
    vehicle_counts,
    x="Vehicle_Type",
    y="Trips",
    title="Trips per Vehicle Type"
)

col1.plotly_chart(fig_vehicle, use_container_width=True)

# Average rating per vehicle
rating_df = filtered_df.groupby("Vehicle_Type")["Customer_Rating"].mean().reset_index()

fig_rating = px.bar(
    rating_df,
    x="Vehicle_Type",
    y="Customer_Rating",
    title="Average Customer Rating per Vehicle"
)

col2.plotly_chart(fig_rating, use_container_width=True)

# -----------------------------
# LINE CHARTS
# -----------------------------
st.header("📈 Traffic Analysis")

col1, col2 = st.columns(2)

# Hourly traffic
hour_df = filtered_df.groupby("Hour").size().reset_index(name="Trips")

fig_hour = px.line(
    hour_df,
    x="Hour",
    y="Trips",
    markers=True,
    title="Trips by Hour"
)

col1.plotly_chart(fig_hour, use_container_width=True)

# Day of week traffic
day_df = filtered_df.groupby("Day_of_Week").size().reset_index(name="Trips")

fig_day = px.line(
    day_df,
    x="Day_of_Week",
    y="Trips",
    markers=True,
    title="Trips by Day of Week"
)

col2.plotly_chart(fig_day, use_container_width=True)

st.success("Dashboard Loaded Successfully ✅")
