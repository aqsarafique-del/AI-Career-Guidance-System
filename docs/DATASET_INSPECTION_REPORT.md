# Dataset Inspection Report

## Sources
- O*NET Database v31.1 (CSV package): `datasets/raw/onet/db_31_1_csv/`
- ESCO v1.2.1 English CSV classification: `datasets/raw/esco/`

## O*NET inventory (relevant)
- occupation_data.csv (1,016 occupations): O*NET-SOC Code, Title, Description
- knowledge.csv (60,060 rows): occupation + Element ID/Name, Scale, Data Value
- abilities.csv (94,640): same pattern
- work_styles.csv (37,422): Element ID/Name, Scale, Data Value
- related_occupations.csv (18,460): Related O*NET-SOC Code/Title, Relatedness Tier, Index
- education.csv (11,495): Required Level of Education categories
- training_and_experience.csv (26,812): experience/training categories
- career_interest_types.csv (8,307): RIASEC occupational interests
- specific_interest_areas.csv (73,062): detailed interest areas
- essential_skills.csv (18,200), transferable_skills.csv (45,500), software_skills.csv (31,821)

## ESCO inventory (relevant)
- occupations_en.csv (3,043): conceptUri, iscoGroup, preferredLabel, altLabels, description, code, naceCode
- skills_en.csv (13,960): conceptUri, skillType, reuseLevel, preferredLabel, definition, description
- occupationSkillRelations_en.csv (126,051): occupationUri/Label, relationType (essential/optional), skillType, skillUri/Label
- ISCOGroups_en.csv (619), skillGroups_en.csv (640)
- broaderRelationsOccPillar_en.csv (3,648), broaderRelationsSkillPillar_en.csv (20,819)

## Missing/unavailable
- O*NET has no explicit qualification-to-occupation mapping; education levels are category distributions.
- ESCO qualifications files not present in this package; qualification relationships unavailable unless added.
- Educational pathway/subject-to-career progression not directly supplied by either dataset (requires curated, documented edges).

## Mapping strategy
- Normalize labels (lowercase, trim, punctuation); map by normalized name + fuzzy match with confidence threshold.
- Preserve O*NET-SOC codes and ESCO URIs as provenance.
- Keep mapping table; flag uncertain matches; no silent merges.
- ESCO occupationSkillRelations provides explicit skill relations; O*NET provides importance ratings for knowledge/abilities/skills.

## Licensing/attribution
- Respect O*NET and ESCO licenses; include attribution in docs and app. Do not redistribute raw archives by default (.gitignore). Derived data only if permitted.

## Recommended preprocessing
1. Inspect actual files (done).
2. Build loaders that scan directories and record filenames.
3. Normalize and deduplicate with provenance.
4. Map occupations/skills with confidence.
5. Build unified career profiles and graph nodes/edges (60–120 initial nodes).
6. Validate counts and provenance.