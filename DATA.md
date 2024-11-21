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
- name = FK MusterCell, nullable (21955)
- ship_no = FK MusterCell, nullable (22031)
- rating = FK MusterCell, nullable (21969)
- where_born = FK MusterCell, nullable (21986)
- occupation = FK MusterCell, nullable (21987)
- age = FK MusterCell, nullable (22014)
- where_enlisted = FK MusterCell, nullable (22815)
- date_of_enlistment = FK MusterCell, nullable (22016)
- term_of_enlistment = FK MusterCell, nullable (22038)
- eyes_hair_complexion = FK MusterCell, nullable (22044)
- height = FK MusterCell, nullable (22045)
- country_of_birth = FK DerivedCell, nullable (not yet implemented)
- ethnicity = FK DerivedCell, nullable (not yet implemented)

## AncestryRecord
- auto PK
- muster_line = FK
- record_type = character field
- ancestry_url = URL
- confidence_score = float

