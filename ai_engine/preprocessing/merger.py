import os, json
import pandas as pd
from rapidfuzz import fuzz
from .onet_loader import load_onet
from .esco_loader import load_esco
from .normalizer import normalize_text, add_normalized_column, drop_duplicates_by

PROCESSED = os.path.join("datasets", "processed")

def ensure_dir():
    os.makedirs(PROCESSED, exist_ok=True)

def build_onet_careers(onet):
    df = onet["occupation_data"].copy()
    df = df.rename(columns={"O*NET-SOC Code": "source_id", "Title": "label", "Description": "description"})
    df["source"] = "ONET"
    df["dataset_version"] = "31.1"
    df["normalized_label"] = df["label"].apply(normalize_text)
    return df[["source", "source_id", "dataset_version", "label", "normalized_label", "description"]]

def build_esco_careers(esco):
    df = esco["occupations"].copy()
    df = df.rename(columns={"conceptUri": "source_id", "preferredLabel": "label", "description": "description"})
    df["source"] = "ESCO"
    df["dataset_version"] = "1.2.1"
    df["normalized_label"] = df["label"].apply(normalize_text)
    return df[["source", "source_id", "dataset_version", "label", "normalized_label", "description"]]

def cross_map(onet_careers, esco_careers, threshold=85):
    rows = []
    review = []
    for _, o in onet_careers.iterrows():
        best = None
        for _, e in esco_careers.iterrows():
            score = fuzz.token_sort_ratio(o["normalized_label"], e["normalized_label"])
            if best is None or score > best[0]:
                best = (score, e)
        if best and best[0] >= threshold:
            rows.append({
                "onet_id": o["source_id"], "onet_label": o["label"],
                "esco_id": best[1]["source_id"], "esco_label": best[1]["label"],
                "confidence": best[0], "status": "auto"
            })
        else:
            review.append({
                "onet_id": o["source_id"], "onet_label": o["label"],
                "best_esco_id": best[1]["source_id"] if best else None,
                "best_esco_label": best[1]["label"] if best else None,
                "confidence": best[0] if best else 0, "status": "review"
            })
    return pd.DataFrame(rows), pd.DataFrame(review)

def build_graph(careers):
    nodes = []
    for _, c in careers.iterrows():
        nodes.append({"id": f"{c['source']}:{c['source_id']}", "type": "Career", "label": c["label"], "source": c["source"], "source_id": c["source_id"]})
    edges = []
    return nodes, edges

def run_pipeline():
    ensure_dir()
    onet = load_onet()
    esco = load_esco()
    onet_careers = build_onet_careers(onet)
    esco_careers = build_esco_careers(esco)
    all_careers = pd.concat([onet_careers, esco_careers], ignore_index=True)
    all_careers = drop_duplicates_by(all_careers, ["source", "source_id"])
    onet_careers.to_csv(os.path.join(PROCESSED, "onet_careers.csv"), index=False)
    esco_careers.to_csv(os.path.join(PROCESSED, "esco_careers.csv"), index=False)
    all_careers.to_csv(os.path.join(PROCESSED, "careers.csv"), index=False)
    mapped, review = cross_map(onet_careers, esco_careers)
    mapped.to_csv(os.path.join(PROCESSED, "occupation_mappings.csv"), index=False)
    review.to_csv(os.path.join(PROCESSED, "occupation_mappings_review.csv"), index=False)
    nodes, edges = build_graph(all_careers.head(120))
    with open(os.path.join(PROCESSED, "graph_sample.json"), "w", encoding="utf-8") as f:
        json.dump({"nodes": nodes, "edges": edges}, f, indent=2)
    print("ONET careers:", len(onet_careers))
    print("ESCO careers:", len(esco_careers))
    print("Total careers:", len(all_careers))
    print("Mappings auto:", len(mapped))
    print("Mappings review:", len(review))

if __name__ == "__main__":
    run_pipeline()
