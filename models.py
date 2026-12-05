"""
models.py  (Student 2: Object-oriented design)

Defines the Order class. One Order object represents one order line from
orders.csv: a single menu item and the quantity ordered of it.

The data loader (data_loader.py) has already checked and converted every
value before an Order is created, so this class assumes its inputs are valid.
"""

from analytics import classify_demand
from recommender import recommend_for_order


class Order:
    """One order line: a menu item, how many were ordered, and its details."""

    # Policy values chosen by the group. They are kept here as named
    # constants so they can be changed in one place.
    SLOW_PREP_MIN = 15  # minutes; dishes above this slow the kitchen down
    LOW_RATING = 3      # ratings of 3 stars or less count as low

    def __init__(self, order_id, item_name, category,
                 quantity, unit_price, prep_time_min, rating):
        self.order_id = order_id
        self.item_name = item_name
        self.category = category
        self.quantity = quantity
        self.unit_price = unit_price
        self.prep_time_min = prep_time_min
        self.rating = rating

        # These are filled in later by classify() and recommend().
        self.demand_level = None
        self.recommendations = []

    @classmethod
    def from_dict(cls, row):
        """Create an Order from one validated row returned by load_orders()."""
        return cls(
            order_id=row["order_id"],
            item_name=row["item_name"],
            category=row["category"],
            quantity=row["quantity"],
            unit_price=row["unit_price"],
            prep_time_min=row["prep_time_min"],
            rating=row["rating"],
        )

    # ----- Data analysis methods -----

    @property
    def revenue(self):
        """Money earned from this order line (quantity x unit price)."""
        return round(self.quantity * self.unit_price, 2)

    @property
    def kitchen_minutes(self):
        """Total preparation time this line puts on the kitchen."""
        return self.quantity * self.prep_time_min

    def is_slow_to_prepare(self):
        """True if one serving takes longer than SLOW_PREP_MIN minutes."""
        return self.prep_time_min > self.SLOW_PREP_MIN

    def is_low_rated(self):
        """True if the customer rating is LOW_RATING or below."""
        return self.rating <= self.LOW_RATING

    def compare_to_category(self, category_summary):
        """
        Compare this order with the averages for its own category.

        category_summary is the dictionary returned by
        analytics.category_summary(). Returns the difference from the
        category average for quantity, price, prep time and rating
        (positive means above average).
        """
        averages = category_summary[self.category]
        return {
            "quantity": round(self.quantity - averages["avg_quantity"], 2),
            "unit_price": round(self.unit_price - averages["avg_unit_price"], 2),
            "prep_time_min": round(self.prep_time_min - averages["avg_prep_time_min"], 2),
            "rating": round(self.rating - averages["avg_rating"], 2),
        }

    # ----- Classification method -----

    def classify(self, q1, q3):
        """
        Label this order High, Medium or Low Demand.

        q1 and q3 are the quartiles of quantity across the whole dataset,
        so main.py calculates them once and passes them in. The rule itself
        is Student 3's classify_demand() function in analytics.py.
        """
        self.demand_level = classify_demand(self.quantity, q1, q3)
        return self.demand_level

    # ----- Recommendation method -----

    def recommend(self, category_summary):
        """
        Generate recommendations for this order.

        The rules are Student 4's recommend_for_order() function in
        recommender.py. classify() must be called first, because the
        rules use demand_level.
        """
        self.recommendations = recommend_for_order(self, category_summary)
        return self.recommendations

    # ----- Display helpers -----

    def to_dict(self):
        """Return the order's main values as a dictionary."""
        return {
            "order_id": self.order_id,
            "item_name": self.item_name,
            "category": self.category,
            "quantity": self.quantity,
            "unit_price": self.unit_price,
            "prep_time_min": self.prep_time_min,
            "rating": self.rating,
            "revenue": self.revenue,
            "demand_level": self.demand_level,
        }

    def __str__(self):
        return (f"Order {self.order_id}: {self.item_name} ({self.category}) "
                f"x{self.quantity} at ${self.unit_price:.2f}")

    def __repr__(self):
        return (f"Order(order_id={self.order_id!r}, item_name={self.item_name!r}, "
                f"category={self.category!r}, quantity={self.quantity}, "
                f"unit_price={self.unit_price}, prep_time_min={self.prep_time_min}, "
                f"rating={self.rating})")
