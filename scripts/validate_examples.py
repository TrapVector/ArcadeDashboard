"""`make validate`: placeholder until M1 task 5 adds the real validator (rules 1-11).

Checks only that each example file is there, has the columns its format requires, and has rows.
Formats: docs/menu-import-format.md v1 and docs/calendar-import-format.md v1.
"""

import csv
import sys
from pathlib import Path

EXAMPLES = Path(__file__).resolve().parents[1] / "docs" / "examples"

REQUIRED_COLUMNS = {
    "calendar.csv": {"date", "is_bank_holiday", "school_period"},
    "menu-import/products.csv": {"product_id", "product_name", "active"},
    "menu-import/stock_items.csv": {"stock_id", "name", "unit", "active"},
    "menu-import/menu_items.csv": {"menu_item_id", "name", "active"},
    "menu-import/components.csv": {"menu_item_id", "stock_id", "quantity"},
    "menu-import/choice_groups.csv": {"group_id", "name"},
    "menu-import/choice_options.csv": {"group_id", "stock_id", "label", "display_order"},
    "menu-import/choice_slots.csv": {"menu_item_id", "group_id", "count"},
    "menu-import/till_mappings.csv": {"product_id", "menu_item_id", "quantity"},
}


def problems(name: str, required: set[str]) -> list[str]:
    path = EXAMPLES / name
    if not path.exists():
        return [f"{name}: missing"]
    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        missing = required - set(reader.fieldnames or [])
        rows = sum(1 for _ in reader)
    found = [f"{name}: missing column {column}" for column in sorted(missing)]
    if rows == 0:
        found.append(f"{name}: no rows")
    return found


def main() -> int:
    found = [p for name, required in REQUIRED_COLUMNS.items() for p in problems(name, required)]
    for problem in found:
        print(problem)
    if found:
        return 1
    print(f"{len(REQUIRED_COLUMNS)} example files have their required columns.")
    print("Placeholder: the full validation rules arrive with M1 task 5.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
