"""
recommender.py  (Rezwan: Rule-based recommendations)

Rule-based recommendation engine for the Restaurant Order Analysis and
Decision Support System. recommend_for_order() checks one classified order
and recommend_for_categories() checks the category summary. Both return a
list of recommendation strings.

This file must not import models.py (models.py imports this file).
"""


def recommend_for_order(order, category_summary):
    """Generate recommendations for an individual order."""

    recommendations = []
    averages = category_summary[order.category]

    # Rule 1: High demand
    if order.demand_level == "High Demand":
        if order.quantity > averages["avg_quantity"]:
            recommendations.append(
                "Increase ingredient availability because demand "
                "is higher than the category average."
            )

    # Rule 2: Low demand
    elif order.demand_level == "Low Demand":
        if order.quantity < averages["avg_quantity"]:
            recommendations.append(
                "Consider discounts or promotional offers because "
                "demand is below the category average."
            )

    # Rule 3: Long preparation time
    if order.is_slow_to_prepare():
        recommendations.append(
            "Review kitchen preparation procedures because "
            f"preparation time exceeds {order.SLOW_PREP_MIN} minutes."
        )

    # Rule 4: Low customer rating
    if order.is_low_rated():
        recommendations.append(
            "Review food quality and customer feedback because "
            f"the customer rating is {order.LOW_RATING} stars or below."
        )

    return recommendations


def recommend_for_categories(category_summary):
    """Generate recommendations for entire menu categories."""

    recommendations = []

    if not category_summary:
        return recommendations

    # Identify the category with the highest revenue
    highest_revenue = max(
        category_summary,
        key=lambda category: category_summary[category]["revenue"]
    )

    revenue = category_summary[highest_revenue]["revenue"]

    recommendations.append(
        f"{highest_revenue}: Prioritise ingredient availability "
        f"because this category generates the highest revenue "
        f"of ${revenue:,.2f}."
    )

    # Identify the category with the lowest average rating
    lowest_rating = min(
        category_summary,
        key=lambda category: category_summary[category]["avg_rating"]
    )

    rating = category_summary[lowest_rating]["avg_rating"]

    recommendations.append(
        f"{lowest_rating}: Review food quality and customer "
        f"satisfaction because this category has the lowest "
        f"average rating of {rating:.2f} stars."
    )

    # Identify the category with the longest preparation time
    slowest_category = max(
        category_summary,
        key=lambda category:
        category_summary[category]["avg_prep_time_min"]
    )

    prep_time = category_summary[slowest_category]["avg_prep_time_min"]

    recommendations.append(
        f"{slowest_category}: Improve kitchen workflow because "
        f"this category has the longest average preparation "
        f"time of {prep_time:.2f} minutes."
    )

    return recommendations
