"""
main.py  (Minhazul: System integration)

Restaurant Order Analysis and Decision Support System.

Runs the full pipeline:
    load and validate -> build Order objects -> descriptive statistics
    -> classify demand -> generate recommendations -> display results

Usage:
    python main.py            interactive menu
    python main.py --report   print the full report once (no menu)
"""

import sys
import textwrap
from pathlib import Path

import analytics
import recommender
from data_loader import load_orders
from models import Order

# orders.csv is looked for next to this file, so the program works
# no matter which folder it is started from.
CSV_FILE = Path(__file__).parent / "orders.csv"
WIDTH = 78


# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------

def build_orders(records):
    """Turn the validated dictionaries from load_orders() into Order objects."""
    return [Order.from_dict(row) for row in records]


def run_analysis(orders):
    """
    Run the analysis steps once and return every result in one dictionary,
    so the menu options only display results and never recalculate them.
    """
    field_stats = analytics.all_field_stats(orders)
    summary = analytics.category_summary(orders)
    q1, q3 = analytics.get_quartile_thresholds(orders)

    for order in orders:
        order.classify(q1, q3)      # must run before recommend()
        order.recommend(summary)

    class_counts = analytics.count_classes(order.demand_level for order in orders)
    category_recs = recommender.recommend_for_categories(summary)

    return {
        "field_stats": field_stats,
        "summary": summary,
        "q1": q1,
        "q3": q3,
        "class_counts": class_counts,
        "category_recs": category_recs,
    }


# ---------------------------------------------------------------------------
# Display (each function only prints; none of them calculates)
# ---------------------------------------------------------------------------

def print_heading(title):
    print("\n" + "=" * WIDTH)
    print(title)
    print("=" * WIDTH)


def show_data_summary(orders, categories, skipped):
    print_heading("1. DATA LOADING SUMMARY")
    total = len(orders) + skipped
    print(f"Rows read from file  : {total}")
    print(f"Valid records        : {len(orders)}")
    print(f"Invalid rows skipped : {skipped}")
    print(f"Validity rate        : {len(orders) / total:.1%}")
    print(f"Categories           : {', '.join(sorted(categories))}")


def show_statistics(results):
    print_heading("2. DESCRIPTIVE STATISTICS")
    print(f"{'Field':<15}{'Count':>6}{'Min':>8}{'Max':>8}{'Mean':>8}"
          f"{'Median':>8}{'Std Dev':>9}{'Range':>8}")
    print("-" * WIDTH)
    for field, s in results["field_stats"].items():
        print(f"{field:<15}{s['count']:>6}{s['minimum']:>8g}{s['maximum']:>8g}"
              f"{s['mean']:>8g}{s['median']:>8g}{s['std_dev']:>9g}{s['range']:>8g}")


def show_category_summary(results):
    print_heading("3. SUMMARY BY CATEGORY")
    print(f"{'Category':<10}{'Items':>6}{'Avg Qty':>9}{'Avg Price':>11}"
          f"{'Avg Prep':>10}{'Avg Rating':>12}{'Revenue':>12}")
    print("-" * WIDTH)
    summary = results["summary"]
    for category in sorted(summary, key=lambda c: summary[c]["revenue"], reverse=True):
        row = summary[category]
        print(f"{category:<10}{row['count']:>6}{row['avg_quantity']:>9.2f}"
              f"{row['avg_unit_price']:>11.2f}{row['avg_prep_time_min']:>10.2f}"
              f"{row['avg_rating']:>12.2f}{row['revenue']:>12.2f}")
    total = sum(row["revenue"] for row in summary.values())
    print("-" * WIDTH)
    print(f"{'Total revenue':<58}{total:>12.2f}")


def show_classification(orders, results):
    print_heading("4. DEMAND CLASSIFICATION")
    print(f"Thresholds: Low Demand if quantity <= Q1 ({results['q1']})")
    print(f"            High Demand if quantity >= Q3 ({results['q3']})\n")
    print(f"{'ID':>3}  {'Item':<20}{'Category':<10}{'Qty':>5}  {'Classification'}")
    print("-" * WIDTH)
    for order in sorted(orders, key=lambda o: int(o.order_id)):
        print(f"{order.order_id:>3}  {order.item_name:<20}{order.category:<10}"
              f"{order.quantity:>5}  {order.demand_level}")
    print("\nRecords in each class:")
    for label in ("High Demand", "Medium Demand", "Low Demand"):
        print(f"  {label:<14}: {results['class_counts'].get(label, 0)}")


def show_recommendations(orders, results):
    print_heading("5. RECOMMENDATIONS")
    with_recs = [order for order in sorted(orders, key=lambda o: int(o.order_id))
                 if order.recommendations]

    print("Order recommendations:")
    if not with_recs:
        print("  None.")
    for order in with_recs:
        print(f"\n  {order.order_id:>2}. {order.item_name} "
              f"({order.category}, {order.demand_level})")
        for text in order.recommendations:
            print(textwrap.fill(text, width=WIDTH, initial_indent="      - ",
                                subsequent_indent="        "))

    print("\nCategory recommendations:")
    if not results["category_recs"]:
        print("  None.")
    for text in results["category_recs"]:
        print(textwrap.fill(text, width=WIDTH, initial_indent="  - ",
                            subsequent_indent="    "))

    total = sum(len(order.recommendations) for order in orders)
    print(f"\n{total} recommendations for {len(with_recs)} of {len(orders)} orders, "
          f"plus {len(results['category_recs'])} for categories.")


def show_full_report(orders, categories, skipped, results):
    show_data_summary(orders, categories, skipped)
    show_statistics(results)
    show_category_summary(results)
    show_classification(orders, results)
    show_recommendations(orders, results)


# ---------------------------------------------------------------------------
# Menu
# ---------------------------------------------------------------------------

MENU = """
------------------------------ MAIN MENU ------------------------------
 1. Data loading summary        4. Demand classification
 2. Descriptive statistics      5. Recommendations
 3. Summary by category         6. Full report
 0. Exit"""


def run_menu(orders, categories, skipped, results):
    actions = {
        "1": lambda: show_data_summary(orders, categories, skipped),
        "2": lambda: show_statistics(results),
        "3": lambda: show_category_summary(results),
        "4": lambda: show_classification(orders, results),
        "5": lambda: show_recommendations(orders, results),
        "6": lambda: show_full_report(orders, categories, skipped, results),
    }
    while True:
        print(MENU)
        try:
            choice = input("Choose an option (0-6): ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            choice = "0"
        if choice == "0":
            print("Goodbye.")
            return
        if choice in actions:
            actions[choice]()
        else:
            print(f"'{choice}' is not a valid option. Please enter a number from 0 to 6.")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    print("RESTAURANT ORDER ANALYSIS AND DECISION SUPPORT SYSTEM")
    print(f"Loading data from {CSV_FILE.name} ...\n")

    try:
        records, categories, skipped = load_orders(CSV_FILE)
    except FileNotFoundError:
        print(f"ERROR: the data file was not found: {CSV_FILE}")
        return 1

    # Standard deviation and quartiles need at least two values.
    if len(records) < 2:
        print("ERROR: fewer than two valid records, so the analysis cannot run.")
        return 1

    orders = build_orders(records)
    results = run_analysis(orders)

    if "--report" in argv:
        show_full_report(orders, categories, skipped, results)
    else:
        run_menu(orders, categories, skipped, results)
    return 0


if __name__ == "__main__":
    sys.exit(main())
