# Data model

## Vessel
- auto PK
- name = character field
- image_url = URL, nullable
- wiki_url = URL, nullable
- notes = text, nullable

## Muster
- auto PK
- vessel = FK
- date = date (python datetime.date)

## Sheet
- auto PK
- muster = FK
- filename = character field
- form_type = character field
- nara_url = URL, nullable
- nara_volume_no = integer
- nara_sheet_no = integer

## MusterCell
- auto PK
- machine_string = character field
- confidence = float
- corrected_string = character field, nullable
- value = character field
- contains_ditto = boolean, default False

## DerivedCell
- auto PK
- value = character field, nullable

## MusterLine
- auto PK
- sheet FK
- row_no = integer
- name = FK MusterCell, nullable
- ship_no = FK MusterCell, nullable
- rating = FK MusterCell, nullable
- where_born = FK MusterCell, nullable
- occupation = FK MusterCell, nullable
- age = FK MusterCell, nullable
- where_enlisted = FK MusterCell, nullable
- date_of_enlistment = FK MusterCell, nullable
- term_of_enlistment = FK MusterCell, nullable
- eyes_hair_complexion = FK MusterCell, nullable
- height = FK MusterCell, nullable
- country_of_birth = FK DerivedCell, nullable
- ethnicity = FK DerivedCell, nullable

## AncestryRecord
- auto PK
- muster_line = FK
- record_type = character field
- ancestry_url = URL
- confidence_score = float

