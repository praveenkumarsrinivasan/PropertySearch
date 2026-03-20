# Property Search

Track and compare property listings across St Heliers, Mission Bay, and Orakei (Auckland).

## Files

- `saved_properties.csv` — Property listings with addresses, prices, and price updates
- `update_prices.py` — Script to fetch homes.co.nz estimates for properties missing a listed price

## Usage

### Update missing prices

```bash
python3 update_prices.py
```

This script:
1. Reads `saved_properties.csv`
2. Finds properties without a numeric price (Auction, Negotiation, Deadline Sale, etc.)
3. Looks up each property on [homes.co.nz](https://homes.co.nz) via their API
4. Appends the homes.co.nz estimate to the listing method (e.g. `Auction (Homes Estimate $1.86M)`)
5. Writes the updated CSV

### Requirements

```bash
pip install requests
```
