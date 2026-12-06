"""
test_integration.py  (Minhazul: Integration tests)

Checks that the modules work together and give the expected results on
orders.csv, including the recommendation rules.
Run with:  python test_integration.py   (or: pytest)
"""

import analytics
from data_loader import load_orders
from main import CSV_FILE, build_orders, run_analysis
from models import Order


def load():
    records, categories, skipped = load_orders(CSV_FILE)
    return build_orders(records), categories, skipped


def test_loader_and_objects():
    orders, categories, skipped = load()
    assert len(orders) == 20
    assert skipped == 7
    assert categories == {"Mains", "Starters", "Sides", "Desserts", "Drinks"}
    assert all(isinstance(order, Order) for order in orders)


def test_order_methods():
    order = Order.from_dict({
        "order_id": "99", "item_name": "Test Dish", "category": "Mains",
        "quantity": 4, "unit_price": 20.0, "prep_time_min": 18, "rating": 3,
    })
    assert order.revenue == 80.0
    assert order.kitchen_minutes == 72
    assert order.is_slow_to_prepare()
    assert order.is_low_rated()
    assert order.classify(5.25, 14.25) == "Low Demand"


def test_thresholds_and_classes():
    orders, _, _ = load()
    results = run_analysis(orders)
    assert (results["q1"], results["q3"]) == (5.25, 14.25)
    assert results["class_counts"] == {"High Demand": 5, "Medium Demand": 10,
                                       "Low Demand": 5}
    assert all(order.demand_level is not None for order in orders)


def test_category_summary():
    orders, _, _ = load()
    summary = analytics.category_summary(orders)
    assert summary["Drinks"]["count"] == 3
    assert summary["Drinks"]["revenue"] == 266.0
    assert summary["Drinks"]["avg_quantity"] == 21.67


def test_recommendations():
    orders, _, _ = load()
    results = run_analysis(orders)
    by_name = {order.item_name: order for order in orders}

    # Low demand and slow to prepare: discount rule and kitchen rule
    risotto = by_name["Mushroom Risotto"].recommendations
    assert len(risotto) == 2
    assert "discounts" in risotto[0] and "preparation" in risotto[1]

    # Medium demand, 14-minute prep, 4 stars: no rule applies
    assert by_name["Beef Burger"].recommendations == []

    # Boundary: exactly 15 minutes is not slow
    order = Order.from_dict({
        "order_id": "98", "item_name": "Boundary Dish", "category": "Mains",
        "quantity": 8, "unit_price": 15.0, "prep_time_min": 15, "rating": 4,
    })
    order.classify(results["q1"], results["q3"])
    assert order.recommend(results["summary"]) == []

    assert sum(len(order.recommendations) for order in orders) == 18
    assert len(results["category_recs"]) == 3
    assert results["category_recs"][0].startswith("Mains")


if __name__ == "__main__":
    tests = [test_loader_and_objects, test_order_methods,
             test_thresholds_and_classes, test_category_summary,
             test_recommendations]
    for test in tests:
        test()
        print(f"PASS  {test.__name__}")
    print(f"\nAll {len(tests)} integration tests passed.")
