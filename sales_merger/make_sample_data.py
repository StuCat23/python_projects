import random
from datetime import date
from pathlib import Path

import pandas as pd

random.seed(42) # Same "random" data every time you run it

OUT = Path(__file__).parent / "montly_reports"
OUT.mkdir(exist_ok=True)

REGIONS = ["North", "South", "East", "West"]
PRODUCTS = {"Laptop": 899.0, "Monitor": 229.0, "Keyboard": 49.0, "Mouse": 25.0, "Headset": 79.0}
REPS = ["Ana", "Ben", "Chloe", "Dev", "Eli", "Fatima"]

for month in range(1, 13):
    rows = []
    for _ in range(random.randint(40, 70)):
        product = random.choice(list(PRODUCTS))
        rows.append({
            "Date": date(2026, month, random.randint(1, 28)),
            "Region": random.choice(REGIONS),
            "Sales Rep": random.choice(REPS),
            "Product": product,
            "Units": random.randint(1, 10),
            "Unit Price": PRODUCTS[product],
        })
    df = pd.DataFrame(rows).sort_values("Date")


    # Real world mess, on purpose:
    if month in (4, 9):   # someone else exported these months with different headers
        df = df.rename(columns={"Sales Rep": "sales rep ", "Unit Price": "Price"})
    if month == 7:        # a few rows are missing the Units value
        df.loc[df.sample(3, random_state=1).index, "Units"] = None

    df.to_excel(OUT / f"sales_2026_{month:02d}.xlsx", index=False)

print(f"Created 12 files in {OUT}")