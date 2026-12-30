"""Retrieve monthly German grid-load data from the SMARD API.

This is an electricity-system dataset, not a direct measurement of
data-centre consumption. Values are retained as published; units and
aggregation semantics must be checked against SMARD metadata before analysis.

Run from the repository root:
    python src/data/retrieve_smard.py
"""

from __future__ import annotations

import csv
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from typing import Any

import requests

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw" / "smard"
PROCESSED_DIR = ROOT / "data" / "processed"
BASE_URL = "https://www.smard.de/app/chart_data"
FILTER = "410"
REGION = "DE"
RESOLUTION = "month"
START = "2020-01-01"
END = "2025-12-31"
TIMEOUT_SECONDS = 60

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


BERLIN = ZoneInfo("Europe/Berlin")


def to_epoch_ms(date_text: str) -> int:
    """Convert a German-local calendar date to a Unix timestamp in ms."""
    local_date = datetime.fromisoformat(date_text).replace(tzinfo=BERLIN)
    return int(local_date.timestamp() * 1000)


def get_json(url: str) -> dict[str, Any]:
    response = requests.get(
        url,
        headers={"User-Agent": "GermanDataCentreEnergyDemand/0.1"},
        timeout=TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict):
        raise ValueError(f"Unexpected JSON response from {url}")
    return payload


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    index_url = f"{BASE_URL}/{FILTER}/{REGION}/index_{RESOLUTION}.json"
    logger.info("Requesting SMARD timestamp index")
    index_payload = get_json(index_url)
    timestamps = index_payload.get("timestamps")
    if not isinstance(timestamps, list):
        raise ValueError(
            "SMARD timestamp index did not contain a 'timestamps' list. "
            f"Available keys: {list(index_payload)}"
        )

    start_ms = to_epoch_ms(START)
    # Use the next local midnight as an exclusive upper bound. This avoids
    # shifting January observations into December when SMARD timestamps are
    # represented as UTC milliseconds for German-local midnight.
    end_exclusive_ms = to_epoch_ms("2026-01-01")
    selected_timestamps = sorted(
        int(ts) for ts in timestamps if start_ms <= int(ts) < end_exclusive_ms
    )
    if not selected_timestamps:
        raise ValueError(f"No SMARD {RESOLUTION} chunks found for {START} to {END}")

    (RAW_DIR / f"grid_load_{RESOLUTION}_index.json").write_text(
        json.dumps(index_payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    observations: dict[int, Any] = {}
    chunk_metadata: list[dict[str, Any]] = []

    for timestamp in selected_timestamps:
        series_url = (
            f"{BASE_URL}/{FILTER}/{REGION}/"
            f"{FILTER}_{REGION}_{RESOLUTION}_{timestamp}.json"
        )
        logger.info("Downloading SMARD chunk %s", timestamp)
        payload = get_json(series_url)
        raw_path = RAW_DIR / f"{FILTER}_{REGION}_{RESOLUTION}_{timestamp}.json"
        raw_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        series = payload.get("series")
        if not isinstance(series, list):
            raise ValueError(
                f"SMARD chunk {timestamp} has no 'series' list; "
                f"available keys: {list(payload)}"
            )

        for item in series:
            if not isinstance(item, list) or len(item) != 2:
                raise ValueError(f"Unexpected observation in chunk {timestamp}: {item!r}")
            observation_time, value = item
            observation_time = int(observation_time)
            if start_ms <= observation_time < end_exclusive_ms:
                if observation_time in observations:
                    raise ValueError(f"Duplicate SMARD timestamp: {observation_time}")
                observations[observation_time] = value

        chunk_metadata.append(
            {
                "chunk_timestamp": timestamp,
                "metadata": payload.get("meta_data", {}),
                "observation_count": len(series),
            }
        )

    rows = []
    for timestamp, value in sorted(observations.items()):
        date_utc = datetime.fromtimestamp(timestamp / 1000, tz=timezone.utc)
        date_local = date_utc.astimezone(BERLIN)
        rows.append(
            {
                "timestamp_utc": date_utc.isoformat(),
                "timestamp_germany": date_local.isoformat(),
                "year": date_local.year,
                "month": date_local.month,
                "value_as_published": value,
            }
        )

    if not rows:
        raise ValueError("SMARD returned no observations in the requested period.")

    output_path = PROCESSED_DIR / "smard_germany_grid_load_monthly_2020_2025.csv"
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    metadata = {
        "source": "Bundesnetzagentur | SMARD",
        "source_url": "https://www.smard.de/en/downloadcenter/download-market-data/",
        "api_index_url": index_url,
        "filter": FILTER,
        "filter_description": "Electricity consumption: total grid load",
        "region": REGION,
        "resolution": RESOLUTION,
        "requested_period": {"start": START, "end": END, "timezone": "Europe/Berlin"},
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "observation_count": len(rows),
        "chunk_metadata": chunk_metadata,
        "important_note": (
            "Grid load is system-wide electricity consumption and is not "
            "a direct measurement of data-centre electricity consumption. "
            "The published value unit and monthly aggregation semantics must "
            "be verified before quantitative analysis."
        ),
    }
    (RAW_DIR / "grid_load_monthly_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    logger.info("Saved %s monthly observations to %s", len(rows), output_path)
    logger.info("Saved retrieval metadata to %s", RAW_DIR / "grid_load_monthly_metadata.json")
    print(f"Observations retrieved: {len(rows)}")
    print(f"First observation: {rows[0]}")
    print(f"Last observation: {rows[-1]}")
    print(f"CSV: {output_path}")


if __name__ == "__main__":
    main()
