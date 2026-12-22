import os
import pandas as pd

ESCO_DIR = os.path.join("datasets", "raw", "esco")

def _read_csv(path):
    return pd.read_csv(path, dtype=str, keep_default_na=True)

def load_esco(base_dir=ESCO_DIR):
    files = {
        "occupations": "occupations_en.csv",
        "skills": "skills_en.csv",
        "occupation_skill_relations": "occupationSkillRelations_en.csv",
        "isco_groups": "ISCOGroups_en.csv",
        "skill_groups": "skillGroups_en.csv",
        "broader_occ": "broaderRelationsOccPillar_en.csv",
        "broader_skill": "broaderRelationsSkillPillar_en.csv",
    }
    data = {}
    for key, fname in files.items():
        path = os.path.join(base_dir, fname)
        if os.path.exists(path):
            data[key] = _read_csv(path)
        else:
            data[key] = None
    return data
