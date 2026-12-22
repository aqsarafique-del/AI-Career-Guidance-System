import json, os
import pandas as pd

P = "datasets/processed"

def test_careers_files():
    assert os.path.exists(os.path.join(P, "careers.csv"))
    df = pd.read_csv(os.path.join(P, "careers.csv"))
    assert {"source","source_id","dataset_version","label","normalized_label"}.issubset(df.columns)
    assert len(df) == 4055

def test_mappings_confidence():
    df = pd.read_csv(os.path.join(P, "occupation_mappings.csv"))
    assert (df["confidence"] >= 85).all()

def test_graph_sample_refs():
    with open(os.path.join(P, "graph_sample.json"), encoding="utf-8") as f:
        g = json.load(f)
    ids = {n["id"] for n in g["nodes"]}
    for e in g["edges"]:
        assert e["source"] in ids and e["target"] in ids

def test_review_exists():
    assert os.path.exists(os.path.join(P, "occupation_mappings_review.csv"))