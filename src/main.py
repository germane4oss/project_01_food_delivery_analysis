# Entry point for the Food Delivery project.
# Runs the full analysis (from src/food_delivery_analysis.py) and saves
# the visual dashboards to the outputs/ folder.
#
# Run from the project folder with:  python main.py

from pathlib import Path
import matplotlib
matplotlib.use("Agg")  # save plots to files instead of opening windows
import matplotlib.pyplot as plt

from food_delivery_analysis import (
    load_data, clean_data, add_derived_columns, business_kpis,
    customer_behavior, restaurant_demand, delivery_performance, rating_drivers, run_analysis
)

OUTPUTS = Path(__file__).parent / "outputs"


def make_plots(df):
    """Save the four key dashboards used in the notebook."""
    OUTPUTS.mkdir(exist_ok=True)

    # 1) Orders by hour of the day - shows the lunch and dinner peaks.
    orders_by_hour = df.groupby("order_hour")["order_id"].count()
    plt.figure(figsize=(10, 5))
    plt.bar(orders_by_hour.index, orders_by_hour.values, color="steelblue")
    plt.xlabel("Hour of day")
    plt.ylabel("Number of orders")
    plt.title("Orders by hour of day")
    plt.tight_layout()
    plt.savefig(OUTPUTS / "orders_by_hour.png")
    plt.close()

    # 2) Delivery time vs distance - shows the long trips that run slow.
    active = df[df["order_status"] != "Cancelled"]
    plt.figure(figsize=(8, 6))
    plt.scatter(active["delivery_distance_km"], active["delivery_time_minutes"],
                alpha=0.5, color="darkorange")
    plt.xlabel("Delivery distance (km)")
    plt.ylabel("Delivery time (minutes)")
    plt.title("Delivery time vs distance")
    plt.tight_layout()
    plt.savefig(OUTPUTS / "delivery_time_vs_distance.png")
    plt.close()

    # 3) Orders and average rating by restaurant.
    demand = restaurant_demand(df)
    names = demand.index.get_level_values(0)  # restaurant names only
    plt.figure(figsize=(10, 6))
    plt.barh(names[::-1], demand["orders"][::-1], color="seagreen")
    plt.xlabel("Number of orders")
    plt.title("Orders by restaurant")
    plt.tight_layout()
    plt.savefig(OUTPUTS / "orders_by_restaurant.png")
    plt.close()

    # 4) Rating distribution.
    plt.figure(figsize=(8, 5))
    plt.hist(df["customer_rating"].dropna(), bins=[0.5, 1.5, 2.5, 3.5, 4.5, 5.5],
             color="mediumpurple", edgecolor="black")
    plt.xlabel("Customer rating")
    plt.ylabel("Number of rated orders")
    plt.title("Customer rating distribution")
    plt.tight_layout()
    plt.savefig(OUTPUTS / "rating_distribution.png")
    plt.close()

    print(f"Saved 4 charts to {OUTPUTS}/")


if __name__ == "__main__":
    # run_analysis() prints every section of the analysis with observations.
    
    df, kpis = run_analysis()
    make_plots(df)
