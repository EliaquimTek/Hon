"""Opt-in reference quotes. This module never receives customer records."""
import json
import re
from datetime import datetime, timezone
from decimal import Decimal
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class QuoteError(Exception):
    pass


def history(symbol, period="1mo"):
    symbol = symbol.strip().upper()
    if not re.fullmatch(r"[A-Z][A-Z0-9-]{0,11}", symbol) or period not in ("1mo", "3mo", "1y"):
        raise ValueError("Símbolo o periodo inválido / Invalid symbol or period")
    query = urlencode({"range": period, "interval": "1d", "events": "splits"})
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?{query}"
    try:
        req = Request(url, headers={"User-Agent": "Hon/2.0 portfolio audit"})
        with urlopen(req, timeout=8) as response:
            chart = json.loads(response.read(1_000_000), parse_float=Decimal)["chart"]
        result = chart["result"][0]
        meta = result["meta"]
        if (meta["symbol"] != symbol or meta["currency"] != "USD"
                or meta["exchangeTimezoneName"] != "America/New_York"
                or meta["instrumentType"] not in ("EQUITY", "ETF")):
            raise QuoteError("Solo acciones y ETF de EE. UU. en USD / US stocks and ETFs in USD only")
        prices = result["indicators"]["quote"][0]["close"]
        # Exclude the entire current UTC session, including provisional intraday quotes.
        today = datetime.now(timezone.utc).date()
        points = {}
        for stamp, price in zip(result["timestamp"], prices, strict=True):
            day = datetime.fromtimestamp(stamp, timezone.utc).date()
            if day >= today or price is None:
                continue
            if type(price) not in (int, Decimal) or not Decimal(price).is_finite() or price <= 0:
                raise QuoteError("Precio inválido / Invalid price")
            points[day.isoformat()] = round(Decimal(price), 4)
        if not points:
            raise QuoteError("Sin cierres disponibles / No closes available")
        return {"symbol": symbol, "period": period, "source": "Yahoo Finance",
                "currency": "USD", "exchange": meta["exchangeName"],
                "splits": bool(result.get("events", {}).get("splits")),
                "prices": sorted(points.items()), "url": f"https://finance.yahoo.com/quote/{symbol}/history/"}
    except HTTPError as exc:
        exc.close()
        if exc.code == 404:
            raise QuoteError("Símbolo no encontrado / Symbol not found") from exc
        raise QuoteError(f"Yahoo Finance · HTTP {exc.code}") from exc
    except (OSError, ValueError, TypeError, KeyError, IndexError, ArithmeticError, AttributeError) as exc:
        raise QuoteError("Datos no disponibles / Quotes unavailable") from exc
