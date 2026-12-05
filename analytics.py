"""
analytics.py  (Student 3: Descriptive analytics and classification)

INTEGRATED VERSION (prepared by Student 2 for Student 3 to review).
compute_stats() and classify_demand() are Student 3's original functions,
unchanged. The grouping, category summary and quartile calculations that
used to run inside main() are now separate functions that return their
results, so main.py can call them. The numbers produced are the same.

Rule: this file must never import models.py at the top, because models.py
imports this file. (main() below imports it inside the function instead.)
"""

import statistics
from collections import Counter

NUMERIC_FIELDS = ("quantity", "unit_price", "prep_time_min", "rating")


def compute_stats(values):
    """Return count, min, max, mean, median, standard deviation and range."""
    return {
        "count": len(values),
        "minimum": min(values),
        "maximum": max(values),
        "mean": round(statistics.mean(values), 2),
        "median": statistics.median(values),
        "std_dev": round(statistics.stdev(values), 2) if len(values) > 1 else 0,
        "range": max(values) - min(values),
    }


def classify_demand(quantity, q1, q3):
    """Rule-based demand class using the quartiles of quantity."""
    if quantity >= q3:
        return "High Demand"
    elif quantity <= q1:
        return "Low Demand"
    else:
        return "Medium Demand"


def field_values(orders, field):
    """Return a list of one numeric field from every order."""
    return [getattr(order, field) for order in orders]


def all_field_stats(orders):
    """Return compute_stats() for each numeric field, in a dictionary."""
    return {field: compute_stats(field_values(orders, field))
            for field in NUMERIC_FIELDS}


def group_by_category(orders):
    """Return a dictionary: category name -> list of orders in it."""
    groups = {}
    for order in orders:
        if order.category not in groups:
            groups[order.category] = []
        groups[order.category].append(order)
    return groups


def category_summary(orders):
    """
    Return a dictionary: category -> count, averages and total revenue.
    Keys in each row: count, avg_quantity, avg_unit_price,
    avg_prep_time_min, avg_rating, revenue.
    """
    summary = {}
    for category, items in group_by_category(orders).items():
        row = {"count": len(items)}
        for field in NUMERIC_FIELDS:
            row["avg_" + field] = round(statistics.mean(field_values(items, field)), 2)
        row["revenue"] = round(sum(item.revenue for item in items), 2)
        summary[category] = row
    return summary


def get_quartile_thresholds(orders):
    """
    Return (Q1, Q3) of order quantity, used as the classification cut-offs.
    The 'exclusive' method is Python's default and is named here so the
    choice is visible.
    """
    q1, _median, q3 = statistics.quantiles(
        field_values(orders, "quantity"), n=4, method="exclusive")
    return q1, q3


def count_classes(labels):
    """Count how many orders are in each demand class."""
    return Counter(labels)


def main():
    """Run this file on its own to check the analytics results."""
    from data_loader import load_orders
    from models import Order  # imported here to avoid a circular import

    records, _categories, _skipped = load_orders("orders.csv")
    orders = [Order.from_dict(row) for row in records]

    for field, stats in all_field_stats(orders).items():
        print(f"\n--- {field.upper()} STATISTICS ---")
        for name, value in stats.items():
            print(f"{name}: {value}")

    print("\n--- CATEGORY SUMMARY ---")
    for category, row in category_summary(orders).items():
        print(category, row)

    q1, q3 = get_quartile_thresholds(orders)
    print(f"\nQ1 = {q1}, Q3 = {q3}")
    labels = [classify_demand(order.quantity, q1, q3) for order in orders]
    print(dict(count_classes(labels)))


if __name__ == "__main__":
    main()
