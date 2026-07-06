# Generates the sample datasource for this project.
# The data is SYNTHETIC / DEMO data, created with a fixed random seed so the
# project is fully reproducible. See data/DATA_DOCUMENTATION.md for details.

import numpy as np
import pandas as pd
from pathlib import Path

SEED = 42
OUT_FILE = Path(__file__).parents[1] / "data" / "food_delivery_orders.csv"

# Small set of restaurants with their cuisine type.
RESTAURANTS = {
    "Bella Napoli": "Italian",
    "Curry House": "Indian",
    "Golden Wok": "Chinese",
    "Taco Loco": "Mexican",
    "Burger Barn": "American",
    "Bangkok Street": "Thai",
    "Pasta Fresca": "Italian",
    "Spice Route": "Indian",
}


def make_dataset(n_orders=1500):
    rng = np.random.default_rng(SEED)
    restaurant_names = list(RESTAURANTS.keys())
    # Popular restaurants get more orders than quieter ones.
    popularity = [0.18, 0.15, 0.14, 0.12, 0.12, 0.11, 0.10, 0.08]

    # Days of March 2024, with weekends weighted higher (more orders on
    # Saturday and Sunday, as is typical for food delivery).
    days = list(range(1, 31))
    day_weights = [1.4 if pd.Timestamp(2024, 3, d).dayofweek >= 5 else 1.0
                   for d in days]

    rows = []
    for order_id in range(1, n_orders + 1):
        # Order dates spread over two months (March 2024).
        day = rng.choice(days, p=np.array(day_weights) / sum(day_weights))
        date = pd.Timestamp(year=2024, month=3, day=int(day))

        # Most orders happen at lunch (12-14) or dinner (18-21) peaks.
        peak_choice = rng.random()
        if peak_choice < 0.45:
            hour = rng.integers(18, 22)      # dinner peak
        elif peak_choice < 0.75:
            hour = rng.integers(12, 15)      # lunch peak
        else:
            hour = rng.integers(9, 23)       # other hours
        minute = rng.integers(0, 60)
        order_time = f"{hour:02d}:{minute:02d}"

        restaurant = restaurant_names[rng.choice(len(restaurant_names), p=popularity)]
        customer_id = int(rng.integers(1001, 1351))  # ~350 customers, many repeat

        distance = round(float(rng.uniform(0.8, 8.5)), 2)
        # Delivery time grows with distance, plus some random traffic noise.
        base_time = 15 + distance * 5
        delivery_minutes = int(base_time + rng.normal(0, 6))
        delivery_minutes = max(18, delivery_minutes)

        # Some orders run late or get cancelled.
        status_roll = rng.random()
        if status_roll < 0.06:
            status = "Cancelled"
            delivery_minutes = 0
        elif status_roll < 0.16:
            status = "Late"
            delivery_minutes = delivery_minutes + int(rng.integers(15, 35))
        else:
            status = "Delivered"

        num_items = int(rng.integers(1, 7))
        order_value = round(num_items * float(rng.uniform(8, 16)), 2)

        # Rating: customers are happier when the food arrived quickly.
        if status == "Cancelled":
            rating = np.nan
        else:
            quality = 5.2 - delivery_minutes / 22 + rng.normal(0, 0.6)
            rating = int(np.clip(round(quality), 1, 5))
            # A few customers never leave a rating.
            if rng.random() < 0.08:
                rating = np.nan

        rows.append({
            "order_id": order_id,
            "customer_id": customer_id,
            "order_date": date.strftime("%Y-%m-%d"),
            "order_time": order_time,
            "restaurant_name": restaurant,
            "cuisine_type": RESTAURANTS[restaurant],
            "delivery_distance_km": distance,
            "delivery_time_minutes": delivery_minutes,
            "num_items": num_items,
            "order_value_usd": order_value,
            "order_status": status,
            "customer_rating": rating,
        })

    df = pd.DataFrame(rows)
    return df


if __name__ == "__main__":
    df = make_dataset()
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_FILE, index=False)
    print(f"Created {OUT_FILE} with {len(df)} rows and {df.shape[1]} columns.")
