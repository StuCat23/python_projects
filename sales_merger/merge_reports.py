from pathlib import Path

import pandas as pd

BASE = Path(__file__).parent
INPUT_DIR = BASE / "monthly_reports"
OUTPUT_FILE = BASE / "sales_summary_2026.xlsx"


# Every messy header we might see -> the one clean name we want
STANDARD_COLUMNS = {
    "date": "Date",
    "region": "Region",
    "sales rep": "Sales Rep",
    "product": "Product",
    "units": "Units",
    "unit price": "Unit Price",
    "price": "Unit Price"
}
REQUIRED = set(STANDARD_COLUMNS.values())


def load_month(path):
    '''Read one monthly file and standardize its column name'''
    df = pd.read_excel(path)
    df.columns = [STANDARD_COLUMNS.get(str(c).strip().lower(), c) for c in df.columns]

    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"{path.name} is missing columns: {missing}")

    df["Source File"] = path.name # so every row can be traced back to its file
    return df


def main():
    files = sorted(INPUT_DIR.glob("*.xlsx"))
    if not files:
        print(f"No .xlsx files found in {INPUT_DIR}")
        return

    frames = []
    for f in files:
        df = load_month(f)
        print(f"Loaded {f.name}: {len(df)} rows")
        frames.append(df)

    sales = pd.concat(frames, ignore_index=True)


    # Clean
    missing_units = sales["Units"].isna().sum()
    if missing_units:
        print(f"Warning: dropping {missing_units} row(s) with no Units value")
        sales = sales.dropna(subset=["Units"])

    sales["Date"] = pd.to_datetime(sales["Date"])
    sales["Units"] = sales["Units"].astype(int)
    sales["Revenue"] = sales["Units"] * sales["Unit Price"]
    sales["Month"] = sales["Date"].dt.strftime("%Y-%m")

    # Summarize
    by_month = sales.groupby("Month", as_index=False)["Revenue"].sum()

    by_region = sales.pivot_table(
        index="Month", columns="Region", values="Revenue", aggfunc="sum", fill_value=0
    )

    by_rep = (
        sales.groupby("Sales Rep")
        .agg(Units=("Units", "sum"), Revenue=("Revenue", "sum"), Orders=("Revenue", "count"))
        .sort_values("Revenue", ascending=False)
    )

    by_product = (
        sales.groupby("Product")
        .agg(Units=("Units", "sum"), Revenue=("Revenue", "sum"))
        .sort_values("Revenue", ascending=False)
    )

    # Write one workbook with several sheets
    with pd.ExcelWriter(OUTPUT_FILE) as writer:
        by_month.to_excel(writer, sheet_name="By Month", index=False)
        by_region.to_excel(writer, sheet_name="By Region")
        by_rep.to_excel(writer, sheet_name="By Rep")
        by_product.to_excel(writer, sheet_name="By Product")
        sales.to_excel(writer, sheet_name="All Sales", index=False)

    print(f"\nTotal revenue: ${sales['Revenue'].sum():,.2f}")
    print(f"Top rep: {by_rep.index[0]} (${by_rep['Revenue'].iloc[0]:,.2f})")
    print(f"Top product: {by_product.index[0]}")
    print(f"Summary saved to {OUTPUT_FILE.name}")


if __name__ == "__main__":
    main()
        