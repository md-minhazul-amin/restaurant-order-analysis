import statistics
from collections import Counter
from data_loader import load_orders
def compute_stats(values):
    return {
        "count": len(values),
        "minimum": min(values),
        "maximum": max(values),
        "mean": round(statistics.mean(values), 2),
        "median": statistics.median(values),
        "std_dev": round(statistics.stdev(values), 2) if len(values) > 1 else 0,
        "range": max(values) - min(values)
    }
def classify_demand(quantity, q1, q3):
    if quantity >= q3:
        return "High Demand"
    elif quantity <= q1:
        return "Low Demand"
    else:
        return "Medium Demand"
def main():
    valid_records, categories, skipped = load_orders("orders.csv")

    print("Total records:", len(valid_records) + skipped)
    print("Valid records:", len(valid_records))
    print("Invalid records:", skipped)

    quantities = [int(record["quantity"]) for record in valid_records]

    fields = ["quantity", "unit_price", "prep_time_min", "rating"]

    for field in fields:
        values = [float(record[field]) for record in valid_records]
        stats = compute_stats(values)

        print("\n---", field.upper(), "STATISTICS ---")
        print("Total records:", stats["count"])
        print("Minimum:", stats["minimum"])
        print("Maximum:", stats["maximum"])
        print("Mean:", stats["mean"])
        print("Median:", stats["median"])
        print("Standard deviation:", stats["std_dev"])
        print("Range:", stats["range"])

    category_groups = {}

    for record in valid_records:
        category = record["category"]

        if category not in category_groups:
            category_groups[category] = []

        category_groups[category].append(record)

    print("\n--- CATEGORY SUMMARY ---")

    for category, items in category_groups.items():
        print("\nCategory:", category)
        print("Number of records:", len(items))

        for field in ["quantity", "unit_price", "prep_time_min", "rating"]:
            values = [float(item[field]) for item in items]
            print("Average", field + ":", round(statistics.mean(values), 2))

        revenue = sum(float(item["unit_price"]) * int(item["quantity"])
                      for item in items)

        print("Total revenue: $", round(revenue, 2))
    quartiles = statistics.quantiles(quantities, n=4)

    q1 = quartiles[0]
    q3 = quartiles[2]

    print("\n--- CLASSIFICATION THRESHOLDS ---")
    print("Lower quartile (Q1):", q1)
    print("Upper quartile (Q3):", q3)
    classifications = []

    print("\n--- ORDER CLASSIFICATION ---")

    for record in valid_records:
        quantity = int(record["quantity"])

        demand = classify_demand(quantity, q1, q3)

        classifications.append(demand)

        print(record["order_id"],
              record["item_name"],
              "Quantity:", quantity,
              "Classification:", demand)
    classification_counts = Counter(classifications)

    print("\n--- CLASSIFICATION SUMMARY ---")

    for demand, count in classification_counts.items():
        print(demand + ":", count)

    print("Total classified records:", sum(classification_counts.values()))

if __name__ == "__main__":
    main()
