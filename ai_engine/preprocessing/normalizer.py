import re
import pandas as pd

def normalize_text(value):
    if value is None:
        return None
    value = str(value).strip().lower()
    value = re.sub(r"[^a-z0-9\s]", " ", value)
    value = re.sub(r"\s+", " ", value).strip()
    return value

def add_normalized_column(df, source_col, target_col="normalized_label"):
    if df is None:
        return df
    df = df.copy()
    df[target_col] = df[source_col].apply(normalize_text)
    return df

def drop_duplicates_by(df, cols):
    if df is None:
        return df
    return df.drop_duplicates(subset=cols).reset_index(drop=True)
