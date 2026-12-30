"""Retrieve and inspect Germany's Eurostat services energy-consumption data.

Dataset: nrg_d_serq_n
The script first requests the Germany subset, inspects the live JSON-stat
dimension metadata, and identifies the annual electricity / data-centre
series by labels. It does not assume that dimension codes are stable or
guess them from a spreadsheet export.

Run from the repository root:
    python -m pip install -r requirements.txt
    python src/data/retrieve_eurostat.py
"""

from __future__ import annotations

import csv
import json
import logging
from datetime import datetime, timezone
from itertools import product
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

import requests

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw" / "eurostat"
PROCESSED_DIR = ROOT / "data" / "processed"
DATASET = "nrg_d_serq_n"
BASE_URL = (
    "https://ec.europa.eu/eurostat/api/dissemination/"
    f"statistics/1.0/data/{DATASET}"
)
TIMEOUT_SECONDS = 90

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
)
logger = logging.getLogger(__name__)


def fetch_dataset() -> dict[str, Any]:
    """Download the Germany subset and retain the untouched JSON response."""
    params = {"lang": "EN", "geo": "DE"}
    url = f"{BASE_URL}?{urlencode(params)}"
    logger.info("Requesting Eurostat dataset %s for Germany", DATASET)

    response = requests.get(
        url,
        headers={"User-Agent": "GermanDataCentreEnergyDemand/0.1"},
        timeout=TIMEOUT_SECONDS,
    )
    response.raise_for_status()

    payload = response.json()
    if payload.get("class") != "dataset":
        raise ValueError(
            "The API response is not a JSON-stat dataset. "
            f"Response keys: {list(payload)[:15]}"
        )

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    raw_path = RAW_DIR / f"{DATASET}_DE.json"
    raw_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    logger.info("Saved raw API response to %s", raw_path)
    return payload


def dimension_categories(payload: dict[str, Any], dimension_id: str) -> list[tuple[str, str]]:
    """Return (code, label) pairs for a JSON-stat dimension."""
    try:
        category = payload["dimension"][dimension_id]["category"]
    except KeyError as exc:
        available = payload.get("id", [])
        raise KeyError(
            f"Dimension {dimension_id!r} not found. Available dimensions: {available}"
        ) from exc

    indices = category.get("index", {})
    labels = category.get("label", {})
    if isinstance(indices, dict):
        ordered_codes = sorted(indices, key=indices.get)
    else:
        ordered_codes = list(indices)

    return [(code, labels.get(code, code)) for code in ordered_codes]


def find_code(
    payload: dict[str, Any],
    dimension_id: str,
    expected_label: str,
) -> str:
    """Resolve a category code by matching its official label."""
    categories = dimension_categories(payload, dimension_id)
    matches = [
        code
        for code, label in categories
        if label.strip().casefold() == expected_label.casefold()
    ]
    if len(matches) != 1:
        available = "; ".join(f"{code}: {label}" for code, label in categories)
        raise ValueError(
            f"Could not uniquely identify {expected_label!r} in "
            f"{dimension_id!r}. Available categories: {available}"
        )
    return matches[0]


def ordered_dimension_codes(payload: dict[str, Any], dimension_id: str) -> list[str]:
    """Return category codes in JSON-stat array order."""
    category = payload["dimension"][dimension_id]["category"]
    indices = category.get("index", {})
    if isinstance(indices, dict):
        return sorted(indices, key=indices.get)
    return list(indices)


def flatten_jsonstat(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Expand dense or sparse JSON-stat values into labelled rows."""
    dimension_ids = payload["id"]
    sizes = payload["size"]
    codes_by_dimension = [
        ordered_dimension_codes(payload, dimension_id)
        for dimension_id in dimension_ids
    ]

    expected_length = 1
    for size in sizes:
        expected_length *= size

    values = payload.get("value", {})
    statuses = payload.get("status", {})

    # Eurostat may encode observations as a sparse object keyed by their
    # zero-based flat position, or as a dense list. Missing sparse keys
    # represent unavailable observations and are retained as None.
    if isinstance(values, dict):
        value_at = lambda index: values.get(str(index))
    elif isinstance(values, list):
        if len(values) != expected_length:
            raise ValueError(
                f"Dense JSON-stat value array has {len(values)} entries; "
                f"dimension sizes imply {expected_length}."
            )
        value_at = lambda index: values[index]
    else:
        raise TypeError(
            "Unsupported JSON-stat value format: "
            f"{type(values).__name__}"
        )

    if isinstance(statuses, dict):
        status_at = lambda index: statuses.get(str(index), "")
    elif isinstance(statuses, list):
        status_at = lambda index: (
            statuses[index] if index < len(statuses) else ""
        )
    else:
        status_at = lambda index: ""

    labels_by_dimension = {
        dimension_id: dict(dimension_categories(payload, dimension_id))
        for dimension_id in dimension_ids
    }

    rows: list[dict[str, Any]] = []
    for coordinates in product(*[range(size) for size in sizes]):
        flat = 0
        for coordinate, size in zip(coordinates, sizes):
            flat = flat * size + coordinate

        row: dict[str, Any] = {}
        for dimension_id, codes, coordinate in zip(
            dimension_ids, codes_by_dimension, coordinates
        ):
            code = codes[coordinate]
            row[f"{dimension_id}_code"] = code
            row[f"{dimension_id}_label"] = labels_by_dimension[
                dimension_id
            ].get(code, code)

        row["value"] = value_at(flat)
        row["status"] = status_at(flat)
        rows.append(row)

    logger.info(
        "Expanded %s possible dimension combinations; %s observations "
        "were explicitly supplied by Eurostat.",
        expected_length,
        len(values),
    )
    return rows


def select_data_centre_electricity(
    payload: dict[str, Any],
    rows: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Select the target series using category labels from the API metadata."""
    required_labels = {
        "freq": "Annual",
        "unit": "Gigawatt-hour",
        "nace_r2": "Data centres activities",
        "siec": "Electricity",
        "geo": "Germany",
    }

    selected_codes = {
        dimension: find_code(payload, dimension, label)
        for dimension, label in required_labels.items()
    }

    logger.info("Resolved Eurostat category codes: %s", selected_codes)

    selected = []
    for row in rows:
        if all(
            row.get(f"{dimension}_code") == code
            for dimension, code in selected_codes.items()
        ):
            selected.append(
                {
                    "year": row.get("time_code"),
                    "value_gwh": row.get("value"),
                    "status": row.get("status", ""),
                    "geo": row.get("geo_label"),
                    "activity": row.get("nace_r2_label"),
                    "energy_product": row.get("siec_label"),
                    "unit": row.get("unit_label"),
                    "frequency": row.get("freq_label"),
                }
            )

    selected.sort(key=lambda item: item["year"] or "")
    if not selected:
        raise ValueError(
            "The API returned no observations for the selected series. "
            "Inspect the raw JSON and category metadata before changing filters."
        )
    return selected


def write_csv(rows: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    payload = fetch_dataset()

    metadata_path = RAW_DIR / f"{DATASET}_DE_metadata.json"
    metadata = {
        "dataset_code": DATASET,
        "dataset_label": payload.get("label"),
        "source": payload.get("source"),
        "updated": payload.get("updated"),
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "dimension_ids": payload.get("id"),
        "dimension_sizes": payload.get("size"),
        "dimension_labels": {
            dimension_id: payload.get("dimension", {})
            .get(dimension_id, {})
            .get("label")
            for dimension_id in payload.get("id", [])
        },
    }
    metadata_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    all_rows = flatten_jsonstat(payload)
    all_path = RAW_DIR / f"{DATASET}_DE_all_dimensions.csv"
    write_csv(all_rows, all_path)

    selected = select_data_centre_electricity(payload, all_rows)
    selected_path = PROCESSED_DIR / "eurostat_germany_data_centre_electricity.csv"
    write_csv(selected, selected_path)

    print("\nSelected annual series")
    print("----------------------")
    for item in selected:
        value = item["value_gwh"]
        value_display = "missing" if value is None else f"{value:,.1f} GWh"
        status_display = item["status"] or "no status flag"
        print(f"{item['year']}: {value_display} ({status_display})")

    print("\nDataset metadata")
    print("----------------")
    print(f"Title: {payload.get('label')}")
    print(f"Last updated: {payload.get('updated')}")
    print(f"Retrieved at: {metadata['retrieved_at_utc']}")
    print(f"Raw JSON: {RAW_DIR / f'{DATASET}_DE.json'}")
    print(f"Processed CSV: {selected_path}")


if __name__ == "__main__":
    main()
