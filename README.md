# Project 01 - Food Delivery Data Analysis

Analyze food delivery order data using Python, EDA, and visualization to
generate business insights about customer behavior, restaurant demand,
delivery performance, and customer ratings.

This mirrors the Week 2 project of the MIT Professional Education
"Applied AI and Data Science Program".

## What this project answers

1. When do customers order, and who are the repeat customers?
2. Which restaurants and cuisines are in demand?
3. How fast are deliveries, and where do late deliveries happen?
4. What goes together with happy (high-rating) customers?

## Assumptions

- No real order data was available, so `data/food_delivery_orders.csv` was
  generated as **synthetic demo data** (1,500 orders, March 2024, fixed seed 42).
- A real project would use the platform's own order tables (orders, deliveries,
  ratings), exported from its database.
- A delivery is counted as "on time" when it takes 45 minutes or less.

## Folder structure

```
project_01_food_delivery_analysis/
├── README.md
├── requirements.txt
├── src/
│   ├── main.py              # runs the full analysis + saves charts
│   ├── generate_data.py     # recreates the synthetic datasource
│   └── food_delivery_analysis.py
├── data/
│   ├── food_delivery_orders.csv
│   └── DATA_DOCUMENTATION.md
├── notebook/
│   └── food_delivery_analysis.ipynb   # copy of the notebook
└── outputs/                 # charts created by main.py
```

## Install prerequisites

From this folder:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run the Python program

```bash
python src/main.py
```

Console output shows the KPIs and "Observation:" notes for every step, and
four charts are saved into `outputs/`.

## Run the notebook

```bash
jupyter notebook notebook/food_delivery_analysis.ipynb
```

Run the cells top to bottom. The notebook follows the same steps as
`main.py` with extra explanations after each step.

## Optional: recreate the data

```bash
python src/generate_data.py
```

## Key observations (what the output means)

- Ratings are clearly higher for on-time deliveries; speed drives satisfaction.
- Long-distance trips and a couple of slower restaurants cause most late orders.
- Lunch and dinner peaks dominate ordering; many customers order more than once.
- Because the data is synthetic, treat exact numbers as demo values - the
  workflow and the type of reasoning are the real deliverable.

## Improvements / next steps

- Replace the synthetic CSV with a real order export and re-run unchanged.
- Add cohort analysis (customer tenure) and delivery-partner performance.
- Move from summary statistics to a predictive model for late deliveries.
