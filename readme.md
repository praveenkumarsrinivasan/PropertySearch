# Property Search

Track and compare property listings across St Heliers, Mission Bay, and Orakei (Auckland).

## Project Structure

```
PropertySearch/
├── data/
│   └── saved_properties.csv    — Property listings with addresses, prices, and updates
├── scripts/
│   ├── generate_map.py         — Generate navigation map from CSV
│   └── update_prices.py        — Fetch homes.co.nz estimates for missing prices
├── docs/
│   └── index.html              — Generated GitHub Pages site (navigation map)
├── CLAUDE.md
└── readme.md
```

## Usage

### Update missing prices

```bash
python3 scripts/update_prices.py
```

This script:
1. Reads `data/saved_properties.csv`
2. Finds properties without a numeric price (Auction, Negotiation, Deadline Sale, etc.)
3. Looks up each property on [homes.co.nz](https://homes.co.nz) via their API
4. Appends the homes.co.nz estimate to the listing method (e.g. `Auction (Homes Estimate $1.86M)`)
5. Writes the updated CSV

### Generate navigation map

```bash
python3 scripts/generate_map.py
```

This script:
1. Reads `data/saved_properties.csv`
2. Filters properties by price (currently ≤ $2M)
3. Groups properties by suburb with colour-coded labels
4. Generates `docs/index.html` with:
   - Driving route links for Google Maps (split into multiple routes if >23 waypoints)
   - Clickable individual property links
   - Price summary table

The map is published via GitHub Pages at the repo's Pages URL.

### Requirements

```bash
pip install requests
```
