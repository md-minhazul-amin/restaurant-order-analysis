"""
data_loader.py  (Student 1: Data and validation)

Reads orders.csv, checks every row, skips bad rows with a warning,
and returns the good records for the rest of the project.
"""

import csv

CSV_FILE = "orders.csv"

# Every row must have these columns with a value in them.
REQUIRED_FIELDS = (
    "order_id", "item_name", "category",
    "quantity", "unit_price", "prep_time_min", "rating",
)

# The type each number column is converted to.
# int = whole numbers only, float = decimals allowed.
NUMBER_TYPES = {
    "quantity": int,
    "unit_price": float,
    "prep_time_min": int,
    "rating": int,
}

# Each rule is a tuple: (field name, smallest allowed value, largest allowed value)
VALIDATION_RULES = (
    ("quantity", 1, 50),           # an order has at least 1 item
    ("unit_price", 0.50, 150.00),  # no free or negative prices
    ("prep_time_min", 1, 120),     # more than 2 hours is not a normal prep time
    ("rating", 1, 5),              # star rating from 1 to 5
)


def clean_row(row):
    """Remove extra spaces from every text value in one row."""
    cleaned = {}
    for key, value in row.items():
        if isinstance(value, str):
            cleaned[key] = value.strip()
        else:
            cleaned[key] = value
    return cleaned


def check_required(row):
    """Raise ValueError if a required field is missing or empty."""
    for field in REQUIRED_FIELDS:
        if not row.get(field):
            raise ValueError(f"missing value for '{field}'")


def convert_numbers(row):
    """Change number text such as '12' or '4.50' into int or float values."""
    for field, convert in NUMBER_TYPES.items():
        text = row[field]
        try:
            row[field] = convert(text)
        except ValueError:
            raise ValueError(f"'{field}' must be a number, but got '{text}'")


def check_ranges(row):
    """Raise ValueError if a number is outside its allowed range."""
    for field, smallest, largest in VALIDATION_RULES:
        value = row[field]
        # Written as "not (in range)" so that NaN (not a number) also fails.
        if not (smallest <= value <= largest):
            raise ValueError(
                f"'{field}' = {value} is outside the allowed range "
                f"{smallest} to {largest}"
            )


def check_unique_id(order_id, seen_ids):
    """Raise ValueError if this order ID has already been used."""
    if order_id in seen_ids:
        raise ValueError(f"duplicate order_id '{order_id}'")


def read_rows(filename):
    """Read the CSV file and return each row as a dictionary."""
    with open(filename, newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        return list(reader)


def load_orders(filename):
    """
    Load and validate all orders.

    Returns:
        records    - list of dictionaries, one for each valid row
        categories - set of unique category names from the valid rows
        skipped    - number of rows that were rejected
    """
    records = []        # list: the valid records
    categories = set()  # set: unique category names
    seen_ids = set()    # set: order IDs already accepted
    skipped = 0

    raw_rows = read_rows(filename)

    # start=2 because line 1 of the file is the header row
    for line_number, raw_row in enumerate(raw_rows, start=2):
        row = clean_row(raw_row)
        try:
            check_required(row)
            convert_numbers(row)
            check_ranges(row)
            check_unique_id(row["order_id"], seen_ids)
        except ValueError as error:
            print(f"WARNING line {line_number}: row skipped - {error}")
            skipped += 1
            continue

        # The row passed every check, so keep it.
        records.append(row)
        seen_ids.add(row["order_id"])
        categories.add(row["category"])

    return records, categories, skipped


def main():
    print(f"Loading orders from {CSV_FILE} ...\n")
    try:
        records, categories, skipped = load_orders(CSV_FILE)
    except FileNotFoundError:
        print(f"ERROR: the file '{CSV_FILE}' was not found.")
        return

    print()
    print(f"Valid records loaded : {len(records)}")
    print(f"Rows skipped         : {skipped}")
    print(f"Unique categories    : {sorted(categories)}")


if __name__ == "__main__":
    main()
