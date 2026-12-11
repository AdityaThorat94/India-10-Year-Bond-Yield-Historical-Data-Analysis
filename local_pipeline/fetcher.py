import json
import random
import re
import string
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import websocket


SYMBOL = "TVC:IN10Y"
IST = ZoneInfo("Asia/Kolkata")
CLOSE_CUTOFF = time(18, 0)


def latest_complete_date(now: datetime | None = None) -> date:
    current = now or datetime.now(tz=IST)
    if current.tzinfo is None:
        raise ValueError("The cutoff time must include a timezone.")
    current = current.astimezone(IST)
    cutoff = datetime.combine(current.date(), CLOSE_CUTOFF, tzinfo=IST)
    if current <= cutoff:
        return current.date() - timedelta(days=1)
    return current.date()


def _frame(method: str, params: list[Any]) -> str:
    payload = json.dumps({"m": method, "p": params}, separators=(",", ":"))
    return f"~m~{len(payload)}~m~{payload}"


def _session_id(prefix: str) -> str:
    suffix = "".join(random.choice(string.ascii_lowercase) for _ in range(12))
    return prefix + suffix


def fetch_bond_yields(year: int = 2026) -> list[dict[str, Any]]:
    last_fetchable_date = latest_complete_date()
    chart_session = _session_id("cs_")
    ws = websocket.create_connection(
        "wss://data.tradingview.com/socket.io/websocket",
        origin="https://data.tradingview.com",
        timeout=30,
    )

    try:
        ws.send(_frame("set_auth_token", ["unauthorized_user_token"]))
        ws.send(_frame("chart_create_session", [chart_session, ""]))
        ws.send(_frame("resolve_symbol", [
            chart_session,
            "symbol_1",
            '={"symbol":"TVC:IN10Y","adjustment":"splits","session":"regular"}',
        ]))
        ws.send(_frame(
            "create_series",
            [chart_session, "s1", "s1", "symbol_1", "1D", 3000, ""],
        ))

        raw_messages: list[str] = []
        for _ in range(300):
            raw = ws.recv()
            if not raw:
                break
            raw_messages.append(raw)
            if '"m":"timescale_update"' in raw:
                break
    finally:
        ws.close()

    response = "".join(raw_messages)
    payloads = re.findall(r"~m~\d+~m~(\{.*?\})(?=~m~\d+~m~|\Z)", response)

    series = None
    for payload in payloads:
        try:
            message = json.loads(payload)
        except json.JSONDecodeError:
            continue
        if message.get("m") != "timescale_update":
            continue
        for update in message.get("p", []):
            if isinstance(update, dict) and "s1" in update:
                series = update["s1"].get("s", [])
                break
        if series is not None:
            break

    if series is None:
        raise RuntimeError("TradingView did not return a daily IN10Y series")

    updated_at = datetime.now(tz=IST).isoformat(timespec="seconds")
    bars: list[dict[str, Any]] = []
    for item in series:
        values = item["v"]
        timestamp = datetime.fromtimestamp(int(values[0]), tz=IST)
        if timestamp.year != year or timestamp.date() > last_fetchable_date:
            continue
        bars.append({
            "Date": timestamp.strftime("%Y-%m-%d"),
            "Open": float(values[1]),
            "High": float(values[2]),
            "Low": float(values[3]),
            "Close": float(values[4]),
            "Updated_At": updated_at,
        })

    bars.sort(key=lambda bar: bar["Date"])
    if not bars:
        raise RuntimeError(f"No {SYMBOL} bars were returned for {year}")

    unique = {bar["Date"]: bar for bar in bars}
    return [unique[date] for date in sorted(unique)]
