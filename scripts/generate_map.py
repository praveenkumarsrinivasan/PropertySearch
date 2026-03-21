#!/usr/bin/env python3
"""Generate a Google Maps URL with all saved properties as waypoints for car navigation."""

import csv
import os
import re
import urllib.parse

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_FILE = os.path.join(ROOT_DIR, "data", "saved_properties.csv")
OUTPUT_FILE = os.path.join(ROOT_DIR, "docs", "index.html")


def clean_address(address: str) -> str:
    """Clean address for geocoding: remove (Withdrawn), Lot prefix, unit prefixes."""
    address = re.sub(r"\s*\(Withdrawn\)", "", address)
    address = re.sub(r"^Lot\s+\d+/", "", address)
    return address.strip()


def extract_price_number(price: str) -> float | None:
    """Extract a numeric price value for sorting/display."""
    # Check shorthand first (e.g. $1.86M, $985K)
    m = re.search(r"\$([\d.]+)([MK])", price)
    if m:
        val = float(m.group(1))
        if m.group(2) == "M":
            val *= 1_000_000
        elif m.group(2) == "K":
            val *= 1_000
        return val
    # Full numeric price (e.g. $1,580,000)
    m = re.search(r"\$([\d,]+)", price)
    if m:
        return float(m.group(1).replace(",", ""))
    return None


def format_price_short(price: str) -> str:
    """Extract a short price display string."""
    m = re.search(r"\$([\d,.]+K?M?)", price)
    if m:
        return f"${m.group(1)}"
    return price[:30]


def main():
    with open(CSV_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    # Filter out properties over $2M
    MAX_PRICE = 2_000_000
    filtered_rows = []
    for row in rows:
        price_val = extract_price_number(row.get("Listed Price", ""))
        if price_val is None or price_val <= MAX_PRICE:
            filtered_rows.append(row)
    rows = filtered_rows

    # Group by suburb
    suburbs = {}
    for row in rows:
        suburb = row.get("Suburb", "Unknown")
        suburbs.setdefault(suburb, []).append(row)

    # Build addresses with Auckland, NZ suffix for geocoding
    all_addresses = []
    for row in rows:
        addr = clean_address(row["Address"])
        if "Auckland" not in addr:
            addr += ", Auckland, New Zealand"
        all_addresses.append({
            "address": addr,
            "suburb": row.get("Suburb", ""),
            "price": row.get("Listed Price", ""),
            "original": row["Address"],
        })

    # Generate Google Maps directions URL (max ~25 waypoints per URL)
    # Group into route chunks if needed
    MAX_WAYPOINTS = 23  # Google Maps limit: origin + destination + 23 waypoints = 25

    chunks = [all_addresses[i:i + MAX_WAYPOINTS] for i in range(0, len(all_addresses), MAX_WAYPOINTS)]

    maps_urls = []
    for chunk in chunks:
        # Use first address as origin, last as destination, rest as waypoints
        origin = chunk[0]["address"]
        destination = chunk[-1]["address"]
        waypoints = [p["address"] for p in chunk[1:-1]] if len(chunk) > 2 else []

        params = {
            "api": "1",
            "origin": origin,
            "destination": destination,
            "travelmode": "driving",
        }
        if waypoints:
            params["waypoints"] = "|".join(waypoints)

        url = "https://www.google.com/maps/dir/?" + urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
        maps_urls.append(url)

    # Generate HTML file with clickable map links and property list
    suburb_colors = {
        "St Heliers": "#2196F3",
        "Mission Bay": "#4CAF50",
        "Orakei": "#FF9800",
    }

    html_rows = ""
    for i, prop in enumerate(all_addresses, 1):
        color = suburb_colors.get(prop["suburb"], "#666")
        price_display = format_price_short(prop["price"])
        single_url = f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote(prop['address'])}"
        html_rows += f"""        <tr>
            <td>{i}</td>
            <td><span style="color:{color};font-weight:bold">{prop['suburb']}</span></td>
            <td><a href="{single_url}" target="_blank">{prop['original']}</a></td>
            <td>{price_display}</td>
        </tr>
"""

    route_buttons = ""
    for i, url in enumerate(maps_urls, 1):
        label = f"Route {i}" if len(maps_urls) > 1 else "Start Navigation Route"
        start_idx = i * MAX_WAYPOINTS - MAX_WAYPOINTS + 1
        end_idx = min(i * MAX_WAYPOINTS, len(all_addresses))
        route_buttons += f'    <a href="{url}" target="_blank" class="route-btn">&#128663; {label} (Properties {start_idx}-{end_idx})</a>\n'

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Property Search - Navigation Map</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }}
        h1 {{ color: #333; }}
        .route-btn {{
            display: inline-block; padding: 14px 28px; margin: 8px 4px;
            background: #1a73e8; color: white; text-decoration: none;
            border-radius: 8px; font-size: 16px; font-weight: 600;
        }}
        .route-btn:hover {{ background: #1557b0; }}
        .summary {{ background: white; padding: 16px 24px; border-radius: 8px; margin: 16px 0; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }}
        table {{ width: 100%; border-collapse: collapse; background: white; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }}
        th {{ background: #1a73e8; color: white; padding: 12px; text-align: left; }}
        td {{ padding: 10px 12px; border-bottom: 1px solid #eee; }}
        tr:hover {{ background: #f8f9fa; }}
        a {{ color: #1a73e8; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
    </style>
</head>
<body>
    <h1>Property Search - Navigation Map</h1>

    <div class="summary">
        <strong>{len(all_addresses)} properties</strong> across
        {', '.join(f'<span style="color:{suburb_colors.get(s, "#666")};font-weight:bold">{s}</span> ({len(props)})' for s, props in suburbs.items())}
    </div>

    <div style="margin: 20px 0;">
{route_buttons}    </div>

    <table>
        <thead>
            <tr><th>#</th><th>Suburb</th><th>Address</th><th>Price</th></tr>
        </thead>
        <tbody>
{html_rows}        </tbody>
    </table>
</body>
</html>
"""

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Generated {OUTPUT_FILE} with {len(all_addresses)} properties")
    print(f"Route links: {len(maps_urls)}")
    for i, url in enumerate(maps_urls, 1):
        print(f"\nRoute {i}: {url}")
    print(f"\nOpen {OUTPUT_FILE} in a browser to view all properties and start navigation.")


if __name__ == "__main__":
    main()
