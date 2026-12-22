"""Twelve Data Basic personal EOD only. Never persist plaintext keys or provider OHLC."""
from __future__ import annotations

import base64
import ctypes
import getpass
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone

from ops.review_signals import require
from smartflow.research.common import digest, read_json, stamp, write_json
from smartflow.research.prices import MAX_BYTES, NY, parse

USE = {"provider": "twelve_data", "plan": "Basic", "rights_status": "OWNER_CONFIRMED",
       "use": "personal_internal_noncommercial", "send_raw_to_gpt": False,
       "retention_basis": "owner_confirmed_private_derived_performance_only_no_raw_bars",
       "source": "https://twelvedata.com/terms"}
MIC = {"NASDAQ": {"XNAS", "XNGS", "XNMS", "XNCM", "XNGM"}, "NYSE": {"XNYS"}}


def dpapi(data, protect):
    """Windows CurrentUser, UI forbidden, never use a machine-wide key."""
    class Blob(ctypes.Structure):
        _fields_ = [("size", ctypes.c_uint32), ("data", ctypes.c_void_p)]

    buffer = ctypes.create_string_buffer(data)
    source = Blob(len(data), ctypes.addressof(buffer))
    out = Blob()
    fn = (ctypes.windll.crypt32.CryptProtectData if protect
          else ctypes.windll.crypt32.CryptUnprotectData)
    try:
        if not fn(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(out)):
            raise ValueError("windows_current_user_protection_failed")
        return ctypes.string_at(out.data, out.size)
    finally:
        ctypes.memset(source.data, 0, source.size)
        if out.data:
            ctypes.memset(out.data, 0, out.size)
            ctypes.windll.kernel32.LocalFree(ctypes.c_void_p(out.data))


def key_for(root):
    path = root / "basic.dpapi.json"
    if not path.is_file():
        return None
    record = read_json(path)
    require(record["terms_reviewed_at"] and all(record.get(k) == v for k, v in USE.items()),
            "basic_personal_rights_required")
    key = dpapi(base64.b64decode(record["protected"], validate=True), False).decode("ascii")
    require(re.fullmatch(r"[A-Za-z0-9_-]{12,128}", key), "invalid_basic_key")
    return key


def checked_series(raw, ticker, exchange, now):
    data = json.loads(raw)
    meta = data.get("meta", {})
    mic, venue = meta.get("mic_code"), meta.get("exchange")
    if ticker == "SPY":
        require(exchange == "NYSE Arca" and venue in {"NYSE", "NYSE Arca", "NYSE ARCA", "NYSEARCA"}
                and mic == "ARCX" and meta.get("type") == "ETF", "benchmark_identity")
    else:
        require(exchange in MIC and venue == exchange and mic in MIC[exchange]
                and meta.get("type") == "Common Stock", "stock_identity")
    rows = parse(data, {"symbol": ticker, "exchange": venue, "timezone": "America/New_York",
                        "currency": "USD"}, now)
    require(rows and date.fromisoformat(rows[-1]["session"]) >= now.astimezone(NY).date() - timedelta(days=7),
            "stale_daily_data")
    return {"source_sha256": digest(raw), "venue": venue, "mic": mic, "symbol": ticker,
            "retrieved_at": stamp(now), "rows": {row["session"]: row for row in rows}}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class Basic:
    def __init__(self, key):
        self.key = key
        self.last = None
        self.count = 0

    def get(self, ticker, exchange, start, now):
        require(self.count < 31 and re.fullmatch("[A-Z]{1,6}", ticker), "quote_scope")
        if self.last is not None:
            time.sleep(max(0, 8.1 - (time.monotonic() - self.last)))
        self.last = time.monotonic()
        self.count += 1
        params = {"symbol": ticker, "interval": "1day", "start_date": date.fromisoformat(start).isoformat(),
                  # The provider treats a date-only end as the start of that date.
                  # parse() still excludes any session not past the next NY midnight.
                  "end_date": now.astimezone(NY).date().isoformat(),
                  "adjust": "splits", "format": "JSON", "outputsize": 365, "country": "United States"}
        params["exchange"] = "NYSE" if ticker == "SPY" else exchange
        url = "https://api.twelvedata.com/time_series?" + urllib.parse.urlencode(params)
        request = urllib.request.Request(url, headers={"Authorization": "apikey " + self.key})
        try:
            with urllib.request.build_opener(NoRedirect()).open(request, timeout=25) as response:
                raw = response.read(MAX_BYTES + 1)
        except Exception as exc:
            code = getattr(exc, "code", 0)
            raise ValueError("provider_http_" + str(code) if isinstance(code, int) else "provider_error") from None
        require(len(raw) <= MAX_BYTES and self.key.encode() not in raw, "invalid_provider_response")
        return checked_series(raw, ticker, exchange, now)


def setup(root):
    require(sys.stdin.isatty() and sys.stdout.isatty(), "use_interactive_console")
    print("SmartFlow | Twelve Data Basic (free, no card) | private paper study only\n"
          "https://twelvedata.com/register\nhttps://twelvedata.com/terms\n"
          "Use your own Basic account. No paid account, add-on or upgrade.\n"
          "Only US symbols and daily date ranges go to Twelve Data. No orders.\n"
          "The task saves private derived performance and receipt hashes, not provider bars.\n"
          "Your key is encrypted for this Windows user with DPAPI. A new key replaces the old one.\n"
          "Confirm your Basic plan, personal research rights, terms and retention permission.")
    if input("Type BASIC to confirm or Enter to cancel: ").strip() != "BASIC":
        return False
    key = getpass.getpass("Paste the API key here only (hidden), then press Enter: ").strip()
    require(re.fullmatch(r"[A-Za-z0-9_-]{12,128}", key), "invalid_basic_key")
    now = datetime.now(timezone.utc)
    basic = Basic(key)
    start = (now.astimezone(NY).date() - timedelta(days=12)).isoformat()
    for ticker, venue in (("SPY", "NYSE Arca"), ("AAPL", "NASDAQ")):
        basic.get(ticker, venue, start, now)
        print(ticker, "verified.")
    protected = dpapi(key.encode("ascii"), True)
    require(dpapi(protected, False) == key.encode("ascii"), "key_readback_failed")
    write_json(root / "basic.dpapi.json", {**USE, "terms_reviewed_at": stamp(),
                                           "protected": base64.b64encode(protected).decode("ascii")})
    print("Saved for this Windows user. The scheduled paper task will use it automatically.")
    return True
