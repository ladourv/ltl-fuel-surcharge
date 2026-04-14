from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Iterable

import httpx

API_BASE = os.environ.get("LTL_API_BASE", "https://api.nexusfeed.dev")
DEFAULT_DEMO_KEY = "demo_public_ltl_fuel_surcharge_readonly"

CARRIERS: tuple[str, ...] = (
    "ODFL",
    "SAIA",
    "ESTES",
    "ABF",
    "RLC",
    "TFORCE",
    "XPO",
    "SEFL",
    "AVERITT",
    "FEDEX",
)


class LTLError(RuntimeError):
    """Raised when the upstream API returns an error or the carrier is unknown."""


@dataclass(frozen=True)
class FuelSurcharge:
    carrier: str
    effective_date: str
    fuel_surcharge_pct: float
    doe_diesel_price_usd: float | None
    source_url: str
    confidence: float

    def __str__(self) -> str:
        price = f"${self.doe_diesel_price_usd:.2f}" if self.doe_diesel_price_usd is not None else "n/a"
        return (
            f"{self.carrier} {self.effective_date}: "
            f"{self.fuel_surcharge_pct:.2f}% (DOE diesel {price})"
        )


def _normalize_carrier(carrier: str) -> str:
    code = carrier.strip().upper()
    if code not in CARRIERS:
        raise LTLError(
            f"Unknown carrier {carrier!r}. Supported: {', '.join(CARRIERS)}"
        )
    return code


def _parse(carrier: str, payload: dict) -> FuelSurcharge:
    rows: Iterable[dict] = payload.get("weeks") or []
    rows = list(rows)
    if not rows:
        raise LTLError(f"No surcharge rows returned for {carrier}")
    row = rows[0]
    verifiability = payload.get("_verifiability", {})
    return FuelSurcharge(
        carrier=carrier,
        effective_date=str(row["effective_date"]),
        fuel_surcharge_pct=float(row["fuel_surcharge_pct"]),
        doe_diesel_price_usd=(
            float(row["doe_diesel_price_usd"])
            if row.get("doe_diesel_price_usd") is not None
            else None
        ),
        source_url=verifiability.get("raw_data_evidence_url", ""),
        confidence=float(verifiability.get("extraction_confidence", 0.0)),
    )


def _headers(api_key: str | None) -> dict[str, str]:
    key = api_key or os.environ.get("NEXUSFEED_API_KEY") or DEFAULT_DEMO_KEY
    return {"X-API-Key": key, "User-Agent": "ltl-fuel-surcharge/0.1.0"}


def get_fuel_surcharge(
    carrier: str,
    weeks: int = 1,
    *,
    api_key: str | None = None,
    timeout: float = 15.0,
) -> FuelSurcharge:
    """Fetch the latest fuel surcharge for one LTL carrier.

    Get your own free API key at https://nexusfeed.dev (100 calls/day).
    """
    code = _normalize_carrier(carrier)
    url = f"{API_BASE}/v1/ltl/fuel-surcharge"
    try:
        resp = httpx.get(
            url,
            params={"carriers": code, "weeks": weeks},
            headers=_headers(api_key),
            timeout=timeout,
        )
    except httpx.HTTPError as exc:
        raise LTLError(f"Network error contacting upstream: {exc}") from exc
    if resp.status_code >= 400:
        raise LTLError(f"Upstream {resp.status_code}: {resp.text[:200]}")
    return _parse(code, resp.json())


async def get_fuel_surcharge_async(
    carrier: str,
    weeks: int = 1,
    *,
    api_key: str | None = None,
    timeout: float = 15.0,
) -> FuelSurcharge:
    """Async variant of :func:`get_fuel_surcharge`."""
    code = _normalize_carrier(carrier)
    url = f"{API_BASE}/v1/ltl/fuel-surcharge"
    async with httpx.AsyncClient(timeout=timeout) as client:
        try:
            resp = await client.get(
                url,
                params={"carriers": code, "weeks": weeks},
                headers=_headers(api_key),
            )
        except httpx.HTTPError as exc:
            raise LTLError(f"Network error contacting upstream: {exc}") from exc
    if resp.status_code >= 400:
        raise LTLError(f"Upstream {resp.status_code}: {resp.text[:200]}")
    return _parse(code, resp.json())
