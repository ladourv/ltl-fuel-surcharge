import httpx
import pytest

import ltl_fuel_surcharge.client as client_mod
from ltl_fuel_surcharge import (
    CARRIERS,
    FuelSurcharge,
    LTLError,
    get_fuel_surcharge,
    get_fuel_surcharge_async,
)

SAMPLE = {
    "carrier": "ODFL",
    "weeks": [
        {
            "effective_date": "2026-04-07",
            "fuel_surcharge_pct": 41.5,
            "doe_diesel_price_usd": 3.712,
        }
    ],
    "_verifiability": {
        "source_timestamp": "2026-04-07T09:00:00Z",
        "extraction_confidence": 0.97,
        "raw_data_evidence_url": "https://api.odfl.com/tools/fuel-history/v1.0/fuel-history.list",
        "extraction_method": "api_mirror",
        "data_freshness_ttl_seconds": 604800,
    },
}


def _install_transport(monkeypatch, handler):
    sync_transport = httpx.MockTransport(handler)
    async_transport = httpx.MockTransport(handler)

    def fake_get(url, **kwargs):
        kwargs.pop("timeout", None)
        with httpx.Client(transport=sync_transport) as c:
            return c.get(url, **kwargs)

    class FakeAsyncClient(httpx.AsyncClient):
        def __init__(self, *args, **kwargs):
            kwargs["transport"] = async_transport
            kwargs.pop("timeout", None)
            super().__init__(*args, **kwargs)

    monkeypatch.setattr(client_mod.httpx, "get", fake_get)
    monkeypatch.setattr(client_mod.httpx, "AsyncClient", FakeAsyncClient)


def test_unknown_carrier_raises():
    with pytest.raises(LTLError):
        get_fuel_surcharge("NOTREAL")


def test_supported_carriers_exposed():
    assert "ODFL" in CARRIERS
    assert "ESTES" in CARRIERS
    assert len(CARRIERS) == 10


def test_get_fuel_surcharge_parses_response(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/ltl/fuel-surcharge"
        assert dict(request.url.params) == {"carriers": "ODFL", "weeks": "1"}
        assert request.headers["X-API-Key"]
        return httpx.Response(200, json=SAMPLE)

    _install_transport(monkeypatch, handler)
    result = get_fuel_surcharge("odfl")
    assert isinstance(result, FuelSurcharge)
    assert result.carrier == "ODFL"
    assert result.fuel_surcharge_pct == 41.5
    assert result.doe_diesel_price_usd == 3.712
    assert result.confidence == 0.97


def test_upstream_error_raises(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, text="extractor failed")

    _install_transport(monkeypatch, handler)
    with pytest.raises(LTLError):
        get_fuel_surcharge("SAIA")


@pytest.mark.asyncio
async def test_async_variant(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/ltl/fuel-surcharge"
        assert dict(request.url.params) == {"carriers": "ESTES", "weeks": "1"}
        return httpx.Response(200, json=SAMPLE)

    _install_transport(monkeypatch, handler)
    result = await get_fuel_surcharge_async("estes")
    assert result.carrier == "ESTES"
    assert result.effective_date == "2026-04-07"
