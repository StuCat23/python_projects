import csv
from datetime import date
from pathlib import Path

# Keep the CSV next to this script, no matter where you run it from
DATA_FILE = Path(__file__).parent / "expenses.csv"
FIELDS = ["date", "amount", "category", "description"]
CATEGORIES = ["Food", "Transport", "Housing", "Bills", "Fun", "Other"]

def ensure_file():
    '''Create the CSV with a header row if it does not exist yet'''
    if not DATA_FILE.exists():
        with DATA_FILE.open("w", newline="") as f:
            csv.writer(f).writerow(FIELDS)


# Input helpers

def ask_amount():
    while True:
        raw = input("Amount: $").strip().replace(",", "")
        try:
            amount = float(raw)
        except ValueError:
            print(" Please enter a number, like 12.50")
            continue
        if amount <=0:
            print(" Amount must be greater that 0.")
            continue
        return round(amount, 2)


def ask_category():
    for i, name in enumerate(CATEGORIES, start=1):
        print(f"    {i}. {name}")
    while True:
        choice = input("Category number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(CATEGORIES):
            return CATEGORIES[int(choice) - 1]
        print(f"    Pick a number from 1 to {len(CATEGORIES)}.")


# Reading and writing
def add_expense():
    amount = ask_amount()
    category = ask_category()
    description = input("Description (optional): ").strip()

    with DATA_FILE.open("a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writerow({
            "date": date.today().isoformat(),
            "amount": amount,
            "category": category,
            "description": description,
        })
    print(f"Saved: ${amount:.2f} for {category}")


def load_expenses():
    with DATA_FILE.open(newline="") as f:
        return list(csv.DictReader(f))


# Reports
def show_summary():
    expenses = load_expenses()
    if not expenses:
        print("No expenses yet.")
        return

    totals = {}
    for row in expenses:
        cat = row["category"]
        totals[cat] = totals.get(cat, 0) + float(row["amount"])

    grand_total = sum(totals.values())
    print("\nSpending by category")
    print("-" * 34)
    for cat, total in sorted(totals.items(), key=lambda x: x[1], reverse=True):
        pct = total / grand_total * 100
        print(f"{cat:<12} ${total:>10.2f} ({pct:4.1f}%)")
    print("-" * 34)
    print(f"{'TOTAL':<12} ${grand_total:>10.2f}")


def show_recent(n=5):
    expenses = load_expenses()
    if not expenses:
        print("No expenses yet.")
        return
    print(f"\nLast {min(n, len(expenses))} expenses")
    for row in expenses[-n:]:
        print(f"{row['date']}  ${float(row['amount']):>8.2f}  "
              f"{row['category']:<10} {row['description']}")


# Main menu
def main():
    ensure_file()
    while True:
        print("\n1) Add expense   2) Summary   3) Recent   4) Quit")
        choice = input("> ").strip()
        if choice == "1":
            add_expense()
        elif choice == "2":
            show_summary()
        elif choice == "3":
            show_recent()
        elif choice == "4":
            print("Bye!")
            break
        else:
            print("Please choose 1, 2, 3 or 4.")


if __name__ =="__main__":
    main()