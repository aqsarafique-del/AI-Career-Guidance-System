# Datasets

## Acquisition (manual)
1. O*NET: https://www.onetcenter.org/database.html — download latest database package. Extract into `datasets/raw/onet/`.
2. ESCO: https://esco.ec.europa.eu/en/use-esco/download — download English CSV classification. Extract into `datasets/raw/esco/`.

Do not rename/move files arbitrarily; loaders inspect actual package structure and document filenames used.

## Flexible loaders
Preprocessing scripts will scan directories, detect by filename patterns, and record actual files in metadata. No hardcoded filenames.

## International scope
Qualifications displayed with source/geographic context. Do not treat US/EU requirements as universal.