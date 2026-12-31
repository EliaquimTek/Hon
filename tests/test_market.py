import json
from datetime import datetime, timezone
from io import BytesIO
from unittest import TestCase
from unittest.mock import patch
from urllib.error import HTTPError

from app import app


class MarketTests(TestCase):
    def setUp(self):
        self.client = app.test_client()
        mocked = patch("market.urlopen")
        self.http = mocked.start()
        self.addCleanup(mocked.stop)
        self.meta = dict(symbol="NVDA", currency="USD", exchangeTimezoneName="America/New_York",
                         exchangeName="NMS", instrumentType="EQUITY")
        self.payload = dict(meta=self.meta, timestamp=[1735830000, 1735916400],
                            indicators={"quote": [{"close": [100, 101.125]}]})

    def ask(self, symbol="nvda", period="1mo"):
        body = json.dumps({"chart": {"result": [self.payload]}}).encode()
        self.http.return_value = BytesIO(body)
        return self.client.post("/api/market", headers={"X-Hon": "local"},
                                data=dict(symbol=symbol, period=period))

    def test_history_sends_only_market_inputs(self):
        response = self.ask(" nvda ", "3mo")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["prices"], [["2025-01-02", "100.0000"], ["2025-01-03", "101.1250"]])
        request = self.http.call_args.args[0]
        self.assertEqual(request.full_url,
                         "https://query1.finance.yahoo.com/v8/finance/chart/NVDA?range=3mo&interval=1d&events=splits")
        self.assertIsNone(request.data)
        self.assertNotIn("Authorization", request.headers)

    def test_market_requires_local_header(self):
        self.assertEqual(self.client.post("/api/market").status_code, 403)
        self.http.assert_not_called()

    def test_bad_ticker_or_range_never_contacts_provider(self):
        for ticker, period in [("../test", "1mo"), ("A?key", "1mo"), ("", "1mo"), ("NVDA", "10y")]:
            self.assertEqual(self.ask(ticker, period).status_code, 400)
        self.http.assert_not_called()

    def test_foreign_currency_and_symbol_mismatch(self):
        for key, value in [("currency", "MXN"), ("symbol", "MSFT"), ("instrumentType", "FUTURE"),
                           ("exchangeTimezoneName", "Europe/London")]:
            with patch.dict(self.meta, {key: value}):
                self.assertEqual(self.ask().status_code, 502)

    def test_etf(self):
        self.meta["instrumentType"] = "ETF"
        self.assertEqual(self.ask(period="1y").status_code, 200)

    def test_excludes_provisional_quotes_and_nulls(self):
        self.payload["timestamp"] += [int(datetime.now(timezone.utc).timestamp()), 4102444800]
        self.payload["indicators"]["quote"][0]["close"] = [None, 45, 46, 47]
        self.assertEqual(self.ask().json["prices"], [["2025-01-03", "45.0000"]])

    def test_reject_bad_arrays(self):
        for values in [[None, None], [0, 1], [True, 2], [-1, 10], [1], [2, "30"]]:
            self.payload["indicators"]["quote"][0]["close"] = values
            self.assertEqual(self.ask().status_code, 502)

    def test_provider_failures(self):
        for error in [TimeoutError(), HTTPError("url", 404, "Missing", {}, None),
                      HTTPError("url", 429, "Too many requests", {}, None)]:
            self.http.side_effect = error
            result = self.ask()
            self.assertEqual(result.status_code, 502)
            self.assertIn("error", result.json)

    def test_synthetic_reports_are_unchanged_offline(self):
        before = self.client.get("/api/demo/month").json
        self.http.assert_not_called()
        self.ask()
        self.assertEqual(before, self.client.get("/api/demo/month").json)
        self.http.assert_called_once()
