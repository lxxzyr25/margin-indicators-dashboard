"""Fetch Eastmoney margin history and build the chart's data.json."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "data.json"
API = "https://datacenter-web.eastmoney.com/api/data/v1/get"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
    "Referer": "https://data.eastmoney.com/rzrq/total.html",
}


def fetch_page(report: str, sort_column: str, page: int) -> dict[str, Any]:
    params = {
        "reportName": report,
        "columns": "ALL",
        "source": "WEB",
        "sortColumns": sort_column,
        "sortTypes": "-1",
        "pageNumber": str(page),
        "pageSize": "500",
        "p": str(page),
        "pageNo": str(page),
        "pageNum": str(page),
    }
    request = Request(f"{API}?{urlencode(params)}", headers=HEADERS)
    last_error: Exception | None = None
    for attempt in range(3):
        try:
            with urlopen(request, timeout=40) as response:
                payload = json.loads(response.read().decode("utf-8"))
            result = payload.get("result")
            if not isinstance(result, dict) or not isinstance(result.get("data"), list):
                raise RuntimeError(f"{report}: unexpected response: {payload}")
            return payload
        except Exception as exc:  # retry transient network and source errors
            last_error = exc
            if attempt < 2:
                time.sleep(2 + attempt * 2)
    raise RuntimeError(f"Failed fetching {report} page {page}: {last_error}")


def fetch_all(report: str, sort_column: str) -> list[dict[str, Any]]:
    first = fetch_page(report, sort_column, 1)
    result = first["result"]
    pages = int(result.get("pages") or 1)
    rows = list(result["data"])
    for page in range(2, pages + 1):
        rows.extend(fetch_page(report, sort_column, page)["result"]["data"])
    return rows


def number(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def as_date(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value)
    if len(text) >= 10 and text[4] in "-/":
        return text[:10].replace("/", "-")
    return None


def main() -> None:
    account_rows = fetch_all("RPTA_WEB_MARGIN_DAILYTRADE", "STATISTICS_DATE")
    total_rows = fetch_all("RPTA_RZRQ_LSHJ", "DIM_DATE")

    account_by_date: dict[str, float | None] = {}
    for row in account_rows:
        date = as_date(row.get("STATISTICS_DATE"))
        if date:
            account_by_date[date] = number(row.get("AVG_GUARANTEE_RATIO"))

    records: dict[str, dict[str, Any]] = {}
    for row in total_rows:
        date = as_date(row.get("DIM_DATE"))
        if not date:
            continue
        records[date] = {
            "date": date,
            "guarantee_ratio": account_by_date.get(date),
            "margin_market_cap_ratio": number(row.get("RZYEZB")),
            "hs300_close": number(row.get("NEW")),
        }

    if not records:
        raise RuntimeError("No dated rows returned by Eastmoney")

    data = {
        "source": "Eastmoney Data Center",
        "updated_at": datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds"),
        "records": [records[key] for key in sorted(records)],
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {len(data['records'])} dated rows to {OUT}")
    print(f"Latest row: {data['records'][-1]}")


if __name__ == "__main__":
    main()

