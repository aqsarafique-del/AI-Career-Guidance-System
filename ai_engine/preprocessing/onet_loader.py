import os
import pandas as pd

ONET_DIR = os.path.join("datasets", "raw", "onet", "db_31_1_csv")

def _read_csv(path):
    return pd.read_csv(path, dtype=str, keep_default_na=True)

def load_onet(base_dir=ONET_DIR):
    files = {
        "occupation_data": "occupation_data.csv",
        "knowledge": "knowledge.csv",
        "abilities": "abilities.csv",
        "work_styles": "work_styles.csv",
        "related_occupations": "related_occupations.csv",
        "education": "education.csv",
        "training_experience": "training_and_experience.csv",
        "career_interests": "career_interest_types.csv",
        "specific_interests": "specific_interest_areas.csv",
        "essential_skills": "essential_skills.csv",
        "transferable_skills": "transferable_skills.csv",
        "software_skills": "software_skills.csv",
    }
    data = {}
    for key, fname in files.items():
        path = os.path.join(base_dir, fname)
        if os.path.exists(path):
            data[key] = _read_csv(path)
        else:
            data[key] = None
    return data
