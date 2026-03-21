# PropertySearch

## Overview
Property listing tracker for Auckland suburbs (St Heliers, Mission Bay, Orakei). Maintains a CSV of saved properties and fetches missing price estimates from homes.co.nz.

## Structure
- `data/saved_properties.csv` — Source of truth for all tracked properties
- `scripts/update_prices.py` — Fetches homes.co.nz estimates for properties without a numeric listed price
- `scripts/generate_map.py` — Generates `docs/index.html` with Google Maps driving routes for all properties
- `docs/index.html` — Generated GitHub Pages site (not manually edited)
- Obsidian vault copy at `~/Documents/Notes/pks/Resources/Saved Properties.md` — keep in sync with CSV

## homes.co.nz API
- Typeahead search: `GET https://gateway.homes.co.nz/typeahead/search?Address=<query>`
- Property details: `GET https://gateway.homes.co.nz/properties?property_ids=<uuid>`
- Both require `Origin: https://homes.co.nz` and `Referer: https://homes.co.nz/` headers
- Estimate field path: `cards[0].property_details.display_estimated_value_short`

## Conventions
- When updating prices, preserve the original sale method (e.g. `Auction (Homes Estimate $1.86M)`)
- After updating the CSV, also update the Obsidian vault markdown file
- CSV uses quoted fields (`csv.QUOTE_ALL`)
- Scripts use `ROOT_DIR` relative paths so they work from any working directory
