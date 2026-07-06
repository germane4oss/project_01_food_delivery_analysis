# Reusable analysis module for the Food Delivery project.
# A junior-level walkthrough: load, clean, add helper columns, and answer
# the four business questions with simple pandas operations.

import pandas as pd
import numpy as np
from pathlib import Path

DATA_FILE = Path(__file__).parents[1] / "data" / "food_delivery_orders.csv"

# Columns that hold numbers we might want to plot or average.
NUMERIC_COLS = [
    "delivery_distance_km", "delivery_time_minutes", "num_items",
    "order_value_usd", "customer_rating",
]


def load_data(path=DATA_FILE):
    """Read the orders table and parse the date/time columns properly."""
    df = pd.read_csv(path)
    # Turn text into real dates so we can extract weekday, hour, etc.
    df["order_date"] = pd.to_datetime(df["order_date"])
    return df


def clean_data(df):
    """Fix small data problems before analysis."""
    # Remove exact duplicate orders if any slipped into the data.
    df = df.drop_duplicates(subset="order_id")

    # Rows with a missing rating are still valid orders; we keep them but
    # remember which ones have no rating so averages ignore them.
    df["has_rating"] = df["customer_rating"].notna()

    # Cancelled orders should not be used when we average delivery times,
    # because their delivery time is recorded as 0.
    return df


def add_derived_columns(df):
    """Create extra columns that make the questions easier to answer."""
    # The hour the order was placed, taken from the order_time text.
    df["order_hour"] = df["order_time"].str.slice(0, 2).astype(int)

    # Weekends usually behave differently from weekdays.
    df["is_weekend"] = df["order_date"].dt.dayofweek >= 5

    # A delivery counts as 'on time' when it took 45 minutes or less.
    delivered = df["order_status"].isin(["Delivered", "Late"])
    df["on_time"] = delivered & (df["delivery_time_minutes"] <= 45)

    # Peak = lunch (12-14) or dinner (18-21) hours.
    df["is_peak_hour"] = df["order_hour"].between(12, 14) | df["order_hour"].between(18, 21)
    return df


def business_kpis(df):
    """Headline numbers a manager would ask for first."""
    active = df[df["order_status"] != "Cancelled"]
    kpis = {
        "total_orders": len(df),
        "cancelled_orders": int((df["order_status"] == "Cancelled").sum()),
        "cancellation_rate_pct": round(100 * (df["order_status"] == "Cancelled").mean(), 1),
        "total_revenue_usd": round(active["order_value_usd"].sum(), 2),
        "avg_order_value_usd": round(active["order_value_usd"].mean(), 2),
        "avg_delivery_minutes": round(active["delivery_time_minutes"].mean(), 1),
        "on_time_pct": round(100 * active["on_time"].mean(), 1),
        "avg_rating": round(df["customer_rating"].mean(), 2),
        "unique_customers": df["customer_id"].nunique(),
        "repeat_customer_pct": round(
            100 * (df["customer_id"].value_counts() > 1).mean(), 1),
    }
    return kpis


def customer_behavior(df):
    """How often do customers order, and what do they order?"""
    per_customer = (
        df.groupby("customer_id")
        .agg(orders=("order_id", "count"), spend_usd=("order_value_usd", "sum"))
        .sort_values("orders", ascending=False)
    )
    busiest_hour = int(df["order_hour"].mode()[0])
    top_cuisine = df["cuisine_type"].value_counts().idxmax()
    return per_customer, busiest_hour, top_cuisine


def restaurant_demand(df):
    """Which restaurants and cuisines are in demand?"""
    demand = (
        df[df["order_status"] != "Cancelled"]
        .groupby(["restaurant_name", "cuisine_type"])
        .agg(orders=("order_id", "count"), revenue_usd=("order_value_usd", "sum"),
             avg_rating=("customer_rating", "mean"))
        .sort_values("orders", ascending=False)
    )
    return demand.round(2)


def delivery_performance(df):
    """How good is the delivery operation?"""
    active = df[df["order_status"] != "Cancelled"].copy()
    # Split orders into short / medium / long trips.
    active["distance_band"] = pd.cut(
        active["delivery_distance_km"], bins=[0, 3, 6, 9],
        labels=["short (<=3km)", "medium (3-6km)", "long (6-8.5km)"]
    )
    by_band = active.groupby("distance_band", observed=True).agg(
        orders=("order_id", "count"),
        avg_minutes=("delivery_time_minutes", "mean"),
        on_time_pct=("on_time", lambda s: 100 * s.mean()),
    ).round(1)
    by_restaurant = active.groupby("restaurant_name").agg(
        avg_minutes=("delivery_time_minutes", "mean"),
        late_pct=("order_status", lambda s: 100 * (s == "Late").mean()),
    ).round(1).sort_values("late_pct", ascending=False)
    return by_band, by_restaurant


def rating_drivers(df):
    """What goes together with happy (high-rating) customers?"""
    rated = df[df["customer_rating"].notna() & (df["order_status"] != "Cancelled")]
    avg_by_on_time = rated.groupby("on_time")["customer_rating"].mean().round(2)
    corr_time = round(rated["delivery_time_minutes"].corr(rated["customer_rating"]), 2)
    corr_value = round(rated["order_value_usd"].corr(rated["customer_rating"]), 2)
    return avg_by_on_time, corr_time, corr_value


def run_analysis():
    """Run the whole analysis and print what each step means."""
    print("=" * 70)
    print("FOOD DELIVERY ANALYSIS - loading data")
    print("=" * 70)
    df = clean_data(load_data())
    df = add_derived_columns(df)
    print(f"Loaded {len(df)} orders, {df['customer_id'].nunique()} customers, "
          f"{df['restaurant_name'].nunique()} restaurants.")
    print("Observation: cancelled orders are kept for cancellation KPIs but "
          "excluded from delivery-time averages.\n")

    kpis = business_kpis(df)
    print("=" * 70)
    print("BUSINESS KPIs")
    print("=" * 70)
    for key, value in kpis.items():
        print(f"  {key}: {value}")
    print("Observation: most orders arrive on time and the average rating is "
          "healthy, but cancellations and late deliveries point at operational "
          "issues worth investigating.\n")

    per_customer, busiest_hour, top_cuisine = customer_behavior(df)
    print("=" * 70)
    print("CUSTOMER BEHAVIOR")
    print("=" * 70)
    print("Top 5 customers by number of orders:")
    print(per_customer.head())
    print(f"Busiest ordering hour: {busiest_hour}:00")
    print(f"Most ordered cuisine: {top_cuisine}")
    print("Observation: a group of repeat customers drives the busiest hours; "
          "loyalty offers aimed at them could protect a large share of sales.\n")

    demand = restaurant_demand(df)
    print("=" * 70)
    print("RESTAURANT DEMAND")
    print("=" * 70)
    print(demand.head(10))
    print("Observation: demand is concentrated in a few popular restaurants - "
          "capacity and marketing decisions should focus there first.\n")

    by_band, by_restaurant = delivery_performance(df)
    print("=" * 70)
    print("DELIVERY PERFORMANCE")
    print("=" * 70)
    print("Delivery time by distance band:")
    print(by_band)
    print("Late-delivery share by restaurant:")
    print(by_restaurant)
    print("Observation: long-distance trips are the slowest and one or two "
          "restaurants show a higher late share - the platform should review "
          "kitchen speed and courier coverage for those restaurants.\n")

    avg_by_on_time, corr_time, corr_value = rating_drivers(df)
    print("=" * 70)
    print("WHAT DRIVES CUSTOMER RATINGS")
    print("=" * 70)
    print("Average rating - on time vs late deliveries:")
    print(avg_by_on_time)
    print(f"Correlation rating vs delivery time: {corr_time}")
    print(f"Correlation rating vs order value: {corr_value}")
    print("Observation: on-time deliveries get clearly better ratings, so "
          "speed matters more for satisfaction than order size.\n")

    print("=" * 70)
    print("CONCLUSIONS")
    print("=" * 70)
    print("1. Speed is the strongest lever for customer satisfaction.")
    print("2. Long-distance and a few slow restaurants hurt the experience.")
    print("3. Repeat customers are valuable and should be protected.")
    print("4. Data is synthetic demo data - conclusions show the method, not "
          "a real business truth.")
    return df, kpis


if __name__ == "__main__":
    run_analysis()
