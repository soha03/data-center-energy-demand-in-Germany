# Data retrieval

## Eurostat

The first script retrieves the Germany subset of Eurostat dataset `nrg_d_serq_n` through the official Statistics API.

It saves:
- The untouched JSON-stat response under `data/raw/eurostat/`.
- Dataset and dimension metadata under `data/raw/eurostat/`.
- A labelled expansion of the Germany subset under `data/raw/eurostat/`.
- The selected annual electricity-consumption series for data-centre activities under `data/processed/`.

Category codes are resolved from the API's category labels at runtime. The script checks the expected dimension labels and raises an error if a category cannot be identified uniquely. Missing values and observation-status flags are retained.

Run from the repository root:

```bash
python -m pip install -r requirements.txt
python src/data/retrieve_eurostat.py
```

The raw response and generated CSV files are excluded from Git. Keep the retrieval script and metadata documentation under version control; record retrieval dates when reporting results.

**Important:** this is an initial retrieval and validation script. The dataset metadata and actual response must be inspected before interpreting the values or combining them with estimates from other sources.
