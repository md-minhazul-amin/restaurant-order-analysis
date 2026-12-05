"""
recommender.py  (Student 4: Rule-based recommendations)

PLACEHOLDER written by Student 2 so the full program can run while the
modules are being joined together. Student 4 replaces the body of the two
functions below with the real recommendation rules.

Please keep the function names, parameters and return types the same,
because models.py and main.py call them. This file must not import
models.py (models.py imports this file).
"""


def recommend_for_order(order, category_summary):
    """
    Return a list of recommendation strings for one order.

    What the rules can use:
      order.demand_level        "High Demand", "Medium Demand" or "Low Demand"
      order.quantity, order.unit_price, order.prep_time_min, order.rating
      order.revenue             quantity x unit price
      order.kitchen_minutes     quantity x prep time
      order.is_slow_to_prepare()   prep time above Order.SLOW_PREP_MIN
      order.is_low_rated()         rating at or below Order.LOW_RATING
      order.compare_to_category(category_summary)
                                difference from the category averages
      category_summary[order.category]
                                count, avg_quantity, avg_unit_price,
                                avg_prep_time_min, avg_rating, revenue

    Return an empty list if no rule applies.
    """
    return []  # Student 4: replace with the real rules


def recommend_for_categories(category_summary):
    """
    Return a list of recommendation strings for whole menu categories,
    using the dictionary from analytics.category_summary().
    """
    return []  # Student 4: replace with the real rules
