#!/usr/bin/env python3
"""Fetch missing property prices from homes.co.nz and update the CSV."""

import csv
import os
import re
import time
import requests

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_FILE = os.path.join(ROOT_DIR, "data", "saved_properties.csv")
HEADERS = {
    "Origin": "https://homes.co.nz",
    "Referer": "https://homes.co.nz/",
    "User-Agent": "Mozilla/5.0",
}
TYPEAHEAD_URL = "https://gateway.homes.co.nz/typeahead/search"
PROPERTIES_URL = "https://gateway.homes.co.nz/properties"


def has_numeric_price(price: str) -> bool:
    """Check if the price string contains a dollar amount."""
    return bool(re.search(r"\$[\d,]+", price))


def search_property_id(address: str) -> str | None:
    """Look up a property ID from homes.co.nz by address."""
    resp = requests.get(TYPEAHEAD_URL, params={"Address": address}, headers=HEADERS, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    results = data.get("Results", [])
    # Filter to actual properties (Type 4)
    properties = [r for r in results if r.get("Type") == 4]
    if properties:
        return properties[0].get("PropertyID")
    return None


def clean_address(address: str) -> str:
    """Clean address for search: remove (Withdrawn), Lot prefix, etc."""
    address = re.sub(r"\s*\(Withdrawn\)", "", address)
    address = re.sub(r"^Lot\s+", "", address)
    return address.strip()


def get_homes_estimate(property_id: str) -> str | None:
    """Fetch the homes.co.nz estimate for a property."""
    resp = requests.get(
        PROPERTIES_URL,
        params={"property_ids": property_id},
        headers=HEADERS,
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()
    cards = data.get("cards", [])
    if not cards:
        return None
    details = cards[0].get("property_details", {})
    estimate = details.get("display_estimated_value_short")
    if estimate:
        return f"Homes Estimate ${estimate}"
    return None


def main():
    # Read existing CSV
    with open(CSV_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        rows = list(reader)

    updated = 0
    for row in rows:
        price = row.get("Listed Price", "")
        if has_numeric_price(price):
            continue

        address = row.get("Address", "")
        cleaned = clean_address(address)
        search_query = f"{cleaned}, Auckland"
        print(f"Looking up: {address} (current: {price})")

        try:
            property_id = search_property_id(search_query)
            if not property_id:
                print(f"  No result, trying shorter query...")
                property_id = search_property_id(cleaned)

            if not property_id:
                print(f"  Could not find property ID")
                continue

            estimate = get_homes_estimate(property_id)
            if estimate:
                row["Listed Price"] = f"{price} ({estimate})"
                print(f"  Updated: {price} ({estimate})")
                updated += 1
            else:
                print(f"  No estimate available")

            time.sleep(0.5)  # Be polite to the API

        except Exception as e:
            print(f"  Error: {e}")

    # Write updated CSV
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, quoting=csv.QUOTE_ALL)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nDone! Updated {updated} properties in {CSV_FILE}")


if __name__ == "__main__":
    main()
