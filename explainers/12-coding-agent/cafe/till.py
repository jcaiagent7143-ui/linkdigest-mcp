"""The till of a small cafe. Prices come from menu.csv."""
import csv
import json
import pathlib

from card import discount

HERE = pathlib.Path(__file__).parent


def menu():
    """Name -> (kind, price). The csv is read once and kept in menu.cache.json, because the old tablet was slow."""
    cache = HERE / "menu.cache.json"
    if cache.exists():
        return {name: tuple(row) for name, row in json.loads(cache.read_text()).items()}
    with open(HERE / "menu.csv") as f:
        items = {row["name"]: (row["kind"], float(row["price"])) for row in csv.DictReader(f)}
    cache.write_text(json.dumps(items))
    return items


def total(order, card=False):
    """order: list of (name, how many). Returns what the customer pays."""
    items, pay = menu(), 0
    for name, count in order:
        kind, price = items[name]
        line = price * count
        if card:
            line = line - discount(kind, line)
        pay += round(line, 2)
    return round(pay, 2)
