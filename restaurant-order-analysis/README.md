# Restaurant Order Analysis and Decision Support System

MICT802 Development of Advanced Applications, Assessment 3 (Group Project).

A Python console application that loads restaurant order data, validates it,
calculates descriptive statistics, classifies each order by demand and
generates rule-based recommendations for the restaurant manager.

## How to run

Requires Python 3.8 or later. No third-party libraries are needed.

```
python main.py            # interactive menu
python main.py --report   # print the full report once
python test_integration.py
```

`orders.csv` must be in the same folder as the code.

## Modules

| File | Owner | Purpose |
|---|---|---|
| `data_loader.py` | Student 1 | Load `orders.csv`, validate rows, skip invalid ones |
| `models.py` | Student 2 | `Order` class |
| `main.py` | Student 2 | Pipeline, menu and output |
| `analytics.py` | Student 3 | Descriptive statistics and demand classification |
| `recommender.py` | Student 4 | Rule-based recommendations |
| `test_integration.py` | Student 2 | Integration tests |

## Workflow

We use GitHub Flow:

1. Create a branch from `main` for your work (`feature/<name>`).
2. Commit with short imperative messages, e.g. "Add category summary".
3. Merge the latest `main` into your branch, run `python test_integration.py`.
4. Open a pull request. Another member reviews it before it is merged.
