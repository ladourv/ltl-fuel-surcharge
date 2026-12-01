# ltl-fuel-surcharge

> [!WARNING]
> **NexusFeed is discontinued (December 2026).** The hosted API at `api.nexusfeed.dev` is offline and the `nexusfeed.dev` domain will not be renewed. This repository is archived for reference only — do not point it at any `nexusfeed.dev` URL.

Real-time LTL fuel surcharge rates for 10 US carriers. One function, one answer.

```python
from ltl_fuel_surcharge import get_fuel_surcharge

fsc = get_fuel_surcharge("ODFL")
print(fsc)
# ODFL 2026-04-07: 41.50% (DOE diesel $3.71)
```

Tired of maintaining your own scraper that breaks every time a carrier ships a new tariff page? This package wraps a hosted data feed ([NexusFeed](https://nexusfeed.dev)) so you get a clean Python function instead of a folder full of Playwright scripts.

## Why this exists

Every freight broker, factoring company, and 3PL eventually writes the same scraper:

1. Scrape ODFL's tariff page on Monday.
2. Scrape Saia's page on Tuesday.
3. Wake up on Wednesday to a broken selector because someone re-templated the page.
4. Repeat forever.

Multiply by 10 carriers. This package replaces all of that with one function.

## Install

```bash
pip install ltl-fuel-surcharge
```

## Supported carriers

| Code | Carrier |
|------|---------|
| `ODFL` | Old Dominion Freight Line |
| `SAIA` | Saia |
| `ESTES` | Estes Express |
| `ABF` | ABF Freight |
| `RLC` | R+L Carriers |
| `TFORCE` | TForce Freight |
| `XPO` | XPO Logistics |
| `SEFL` | Southeastern Freight Lines |
| `AVERITT` | Averitt Express |
| `FEDEX` | FedEx Freight |

## Usage

### Sync

```python
from ltl_fuel_surcharge import get_fuel_surcharge

fsc = get_fuel_surcharge("SAIA")
print(fsc.fuel_surcharge_pct)        # 38.9
print(fsc.doe_diesel_price_usd)      # 3.712
print(fsc.effective_date)            # "2026-04-07"
print(fsc.source_url)                # verifiable upstream URL
print(fsc.confidence)                # 0.0 - 1.0
```

### Async

```python
import asyncio
from ltl_fuel_surcharge import get_fuel_surcharge_async

async def main():
    fsc = await get_fuel_surcharge_async("ODFL")
    print(fsc)

asyncio.run(main())
```

### Your own API key

The bundled demo key is rate-limited. Get a free key (100 calls/day) at [nexusfeed.dev](https://nexusfeed.dev) or via [RapidAPI](https://rapidapi.com/ladourv/api/ltl-fuel-surcharge-api):

```python
get_fuel_surcharge("ODFL", api_key="sk_live_...")
```

Or set `NEXUSFEED_API_KEY` in your environment.

## Provenance

Every response carries the upstream source URL and an extraction confidence score. If you're auditing an invoice, you can link the number back to the carrier's own tariff page.

## License

MIT.
