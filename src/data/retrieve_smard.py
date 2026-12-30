    response.raise_for_status()
    try:
        payload = response.json()
    except requests.exceptions.JSONDecodeError as exc:
        raise ValueError(f"SMARD returned non-JSON content for {url}: {response.text[:300]!r}") from exc
    if not isinstance(payload, dict):
        raise ValueError(f"Unexpected JSON structure from {url}: expected object")
    return payload


def write_panel(all_series: dict[str, dict[int, Any]], output: Path) -> int:
    timestamps = sorted(set().union(*(values.keys() for values in all_series.values()))) if all_series else []
    fields = ["timestamp_utc", "timestamp_germany", "year", "month", *SERIES.keys()]
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for timestamp in timestamps:
            utc = datetime.fromtimestamp(timestamp / 1000, tz=timezone.utc)
            local = utc.astimezone(BERLIN)
            row: dict[str, Any] = {
                "timestamp_utc": utc.isoformat(), "timestamp_germany": local.isoformat(),
                "year": local.year, "month": local.month,
            }
            for name in SERIES:
                row[name] = all_series.get(name, {}).get(timestamp)
            writer.writerow(row)
    return len(timestamps)


def retrieve_series(session: requests.Session, name: str, config: dict[str, str],
                    start_ms: int, end_ms: int) -> tuple[dict[int, Any], dict[str, Any]]:
    filter_id, region = config["filter"], config["region"]
    index_url = f"{BASE_URL}/{filter_id}/{region}/index_{RESOLUTION}.json"
    index_payload = get_json(session, index_url)
    timestamps = index_payload.get("timestamps")
    if not isinstance(timestamps, list) or not timestamps:
        raise ValueError(f"No timestamps returned by SMARD index: {index_url}; response keys={list(index_payload)}")

    selected = sorted({int(ts) for ts in timestamps
                       if start_ms - CHUNK_LOOKBACK_MS <= int(ts) < end_ms})
    if not selected:
        available = [datetime.fromtimestamp(int(ts) / 1000, tz=timezone.utc).isoformat()
                     for ts in timestamps[:3]]
        raise ValueError(f"No hourly chunks overlap {START} to {END_EXCLUSIVE} for {name}. "
                         f"Index returned {len(timestamps)} timestamps; first examples={available}")

    observations: dict[int, Any] = {}
    chunk_meta = []
    for number, chunk_ts in enumerate(selected, start=1):
        url = f"{BASE_URL}/{filter_id}/{region}/{filter_id}_{region}_{RESOLUTION}_{chunk_ts}.json"
        payload = get_json(session, url)
