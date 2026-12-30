from urllib.request import Request

import pytest

from polysentiment_trader.client import AdanosApiError, AdanosClient, period_start


def test_get_json_wraps_timeout_error(monkeypatch):
    client = AdanosClient(base_url="https://api.adanos.org", api_key="test-key", timeout_seconds=3.0)

    def raise_timeout(_request: Request, timeout: float):
        assert timeout == 3.0
        raise TimeoutError("timed out")

    monkeypatch.setattr("polysentiment_trader.client.urlopen", raise_timeout)

    with pytest.raises(AdanosApiError, match="Timed out reading"):
        client.get_polymarket_trending(days=1, limit=25)


def test_requests_send_a_start_date(monkeypatch):
    queries = []
    monkeypatch.setattr(AdanosClient, "_get_json", lambda _self, _path, query: queries.append(query) or [])
    client = AdanosClient()

    client.get_polymarket_trending(days=7, limit=25)

    assert queries == [{"from": period_start(7), "limit": 25}]
    assert "days" not in queries[0]
