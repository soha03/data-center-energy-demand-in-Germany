"""Robust hourly SMARD retrieval with checkpoints and failure diagnostics.

Run from the repository root:
    python src/data/retrieve_smard.py

The script retrieves hourly electricity-system context, not data-centre
consumption. It writes a checkpoint after each series and records failures.
"""
from __future__ import annotations

import csv
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw" / "smard"
PROCESSED_DIR = ROOT / "data" / "processed"
BASE_URL = "https://www.smard.de/app/chart_data"
RESOLUTION = "hour"
START = "2024-01-01"
END_EXCLUSIVE = "2026-01-01"
TIMEOUT_SECONDS = 60
BERLIN = ZoneInfo("Europe/Berlin")
CHUNK_LOOKBACK_MS = 7 * 24 * 60 * 60 * 1000

SERIES = {
    "grid_load": {"filter": "410", "region": "DE", "description": "Total grid load", "unit": "MWh"},
    "wind_offshore": {"filter": "1225", "region": "DE", "description": "Wind generation, offshore", "unit": "MWh"},
    "wind_onshore": {"filter": "4067", "region": "DE", "description": "Wind generation, onshore", "unit": "MWh"},
    "solar": {"filter": "4068", "region": "DE", "description": "Photovoltaic generation", "unit": "MWh"},
    "residual_load": {"filter": "4359", "region": "DE", "description": "Published residual load", "unit": "MWh"},
    "day_ahead_price": {"filter": "4169", "region": "DE-LU", "description": "Day-ahead market price", "unit": "EUR/MWh"},
}
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def local_midnight_epoch_ms(date_text: str) -> int:
    local = datetime.fromisoformat(date_text).replace(tzinfo=BERLIN)
    return int(local.timestamp() * 1000)


def make_session() -> requests.Session:
    retry = Retry(
        total=5, connect=5, read=5, backoff_factor=1.0,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset(["GET"]),
    )
    session = requests.Session()
    session.mount("https://", HTTPAdapter(max_retries=retry))
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (compatible; GermanDataCentreEnergyDemand/0.4; research)",
        "Accept": "application/json,text/plain,*/*",
        "Referer": "https://www.smard.de/",
    })
    return session


def get_json(session: requests.Session, url: str) -> dict[str, Any]:
    response = session.get(url, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
    try:
        payload = response.json()
    except requests.exceptions.JSONDecodeError as exc:
        raise ValueError(
            f"SMARD returned non-JSON content for {url}: {response.text[:300]!r}"
        ) from exc
    if not isinstance(payload, dict):
        raise ValueError(f"Unexpected JSON structure from {url}: expected object")
    return payload


def write_panel(all_series: dict[str, dict[int, Any]], output: Path) -> int:
    timestamps = sorted(
        set().union(*(values.keys() for values in all_series.values()))
    ) if all_series else []
    fields = ["timestamp_utc", "timestamp_germany", "year", "month", *SERIES.keys()]
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for timestamp in timestamps:
            utc = datetime.fromtimestamp(timestamp / 1000, tz=timezone.utc)
            local = utc.astimezone(BERLIN)
            row: dict[str, Any] = {
                "timestamp_utc": utc.isoformat(),
                "timestamp_germany": local.isoformat(),
                "year": local.year,
                "month": local.month,
            }
            for name in SERIES:
                row[name] = all_series.get(name, {}).get(timestamp)
            writer.writerow(row)
    return len(timestamps)


def retrieve_series(
    session: requests.Session, name: str, config: dict[str, str],
    start_ms: int, end_ms: int,
) -> tuple[dict[int, Any], dict[str, Any]]:
    filter_id, region = config["filter"], config["region"]
    index_url = f"{BASE_URL}/{filter_id}/{region}/index_{RESOLUTION}.json"
    index_payload = get_json(session, index_url)
    timestamps = index_payload.get("timestamps")
    if not isinstance(timestamps, list) or not timestamps:
        raise ValueError(
            f"No timestamps returned by SMARD index: {index_url}; "
            f"response keys={list(index_payload)}"
        )

    # Index timestamps identify data chunks, not individual observations.
    selected = sorted({
        int(ts) for ts in timestamps
        if start_ms - CHUNK_LOOKBACK_MS <= int(ts) < end_ms
    })
    if not selected:
        examples = [
            datetime.fromtimestamp(int(ts) / 1000, tz=timezone.utc).isoformat()
            for ts in timestamps[:3]
        ]
        raise ValueError(
            f"No hourly chunks overlap {START} to {END_EXCLUSIVE} for {name}. "
            f"Index returned {len(timestamps)} timestamps; examples={examples}"
        )

    observations: dict[int, Any] = {}
    chunk_meta = []
    for number, chunk_ts in enumerate(selected, start=1):
        url = (
            f"{BASE_URL}/{filter_id}/{region}/"
            f"{filter_id}_{region}_{RESOLUTION}_{chunk_ts}.json"
        )
        payload = get_json(session, url)
        series = payload.get("series")
        if not isinstance(series, list):
            raise ValueError(
                f"No 'series' list in SMARD chunk: {url}; "
                f"response keys={list(payload)}"
            )

        raw_path = RAW_DIR / f"{name}_{chunk_ts}.json"
        raw_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        for item in series:
            if not isinstance(item, list) or len(item) != 2:
                raise ValueError(f"Unexpected observation in {name}: {item!r}")
            timestamp, value = int(item[0]), item[1]
            if start_ms <= timestamp < end_ms:
                if timestamp in observations:
                    raise ValueError(
                        f"Duplicate timestamp for {name}: {timestamp}"
                    )
                observations[timestamp] = value

        chunk_meta.append({
            "timestamp": chunk_ts,
            "observation_count": len(series),
            "meta_data": payload.get("meta_data", {}),
        })
        if number % 20 == 0 or number == len(selected):
            logger.info(
                "%s: downloaded %s/%s chunks",
                name, number, len(selected),
            )

    if not observations:
        raise ValueError(
            f"SMARD returned zero observations for {name} in the requested period"
        )

    # SMARD chart-data chunks omit units from meta_data. Units are defined
    # by the documented filter: consumption/generation series are MWh per
    # interval; wholesale price series are EUR/MWh.
    unit = config["unit"]
    return observations, {
        "filter": filter_id,
        "region": region,
        "resolution": RESOLUTION,
        "description": config["description"],
        "unit": unit,
        "unit_basis": "SMARD filter definition; chunk meta_data does not contain unit", 
        "unit_values_in_source_metadata": [unit],
        "index_url": index_url,
        "chunks": chunk_meta,
        "retrieved_observations": len(observations),
    }


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    output = PROCESSED_DIR / "smard_germany_hourly_system_context_2024_2025.csv"
    status_path = RAW_DIR / "hourly_system_context_retrieval_status.json"
    start_ms = local_midnight_epoch_ms(START)
    end_ms = local_midnight_epoch_ms(END_EXCLUSIVE)

    all_series: dict[str, dict[int, Any]] = {}
    series_metadata: dict[str, Any] = {}
    status: dict[str, Any] = {
        "status": "running",
        "started_at_utc": datetime.now(timezone.utc).isoformat(),
        "requested_period_local": {
            "start": START, "end_exclusive": END_EXCLUSIVE,
            "timezone": "Europe/Berlin",
        },
        "completed_series": [],
        "failed_series": None,
        "error": None,
    }
    status_path.write_text(
        json.dumps(status, indent=2), encoding="utf-8"
    )

    try:
        with make_session() as session:
            for index, (name, config) in enumerate(SERIES.items(), start=1):
                logger.info(
                    "Retrieving %s (%s/%s)", name, index, len(SERIES)
                )
                observations, metadata = retrieve_series(
                    session, name, config, start_ms, end_ms
                )
                all_series[name] = observations
                series_metadata[name] = metadata
                status["completed_series"].append(name)
                status["series_metadata"] = series_metadata
                status["checkpoint_rows"] = write_panel(all_series, output)
                status_path.write_text(
                    json.dumps(status, indent=2, ensure_ascii=False),
                    encoding="utf-8",
                )
                logger.info(
                    "%s: %s observations; checkpoint contains %s timestamps",
                    name, len(observations), status["checkpoint_rows"],
                )

        count = write_panel(all_series, output)
        metadata = {
            "source": "Bundesnetzagentur | SMARD",
            "source_url": "https://www.smard.de/en/downloadcenter/download-market-data/",
            "api_base_url": BASE_URL,
            "licence": "CC BY 4.0; attribution: Bundesnetzagentur | SMARD.de",
            "requested_period_local": status["requested_period_local"],
            "resolution": RESOLUTION,
            "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
            "series": series_metadata,
            "interpretation": (
                "SMARD system series are not data-centre measurements. Values "
                "are preserved as published. Physical series use DE; day-ahead "
                "prices use DE-LU."
            ),
            "output": str(output.relative_to(ROOT)),
        }
        (RAW_DIR / "hourly_system_context_metadata.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        status.update({
            "status": "complete",
            "finished_at_utc": datetime.now(timezone.utc).isoformat(),
            "output": str(output.relative_to(ROOT)),
            "row_count": count,
        })
        status_path.write_text(
            json.dumps(status, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        logger.info("SUCCESS: saved %s hourly timestamps to %s", count, output)

    except Exception as exc:
        failed = next((name for name in SERIES if name not in all_series), None)
        status.update({
            "status": "failed",
            "finished_at_utc": datetime.now(timezone.utc).isoformat(),
            "failed_series": failed,
            "error": f"{type(exc).__name__}: {exc}",
            "partial_output": (
                str(output.relative_to(ROOT)) if output.exists() else None
            ),
        })
        status_path.write_text(
            json.dumps(status, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        logger.exception(
            "SMARD retrieval failed. Diagnostic saved to %s", status_path
        )
        raise


if __name__ == "__main__":
    main()
