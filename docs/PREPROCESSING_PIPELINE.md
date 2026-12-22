# Preprocessing Pipeline

## Environment
Python 3.12.10, virtual env `.venv`.

Activate:
```
.\.venv\Scripts\Activate.ps1
```

Install:
```
python -m pip install -r requirements.txt
```

## Run pipeline
```
python -m ai_engine.preprocessing.merger
```

## Tests
```
python -m pytest tests -q
```

## Inputs
- datasets/raw/onet/db_31_1_csv/
- datasets/raw/esco/

## Outputs
- datasets/processed/onet_careers.csv
- datasets/processed/esco_careers.csv
- datasets/processed/careers.csv
- datasets/processed/occupation_mappings.csv
- datasets/processed/occupation_mappings_review.csv
- datasets/processed/graph_sample.json

## Methodology
Flexible filename-based loaders, normalized labels, provenance preserved, fuzzy mapping with confidence threshold, uncertain matches in review file, no automatic merge below threshold.

## Missing data
Qualification relationships and educational progression pathways not directly available; left for documented curated additions.