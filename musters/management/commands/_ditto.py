import re

DITTO = re.compile(r'(")|([Dd]o(\.)?)|([Dd]itto)')


def count_dittos(s: str) -> int:
    # https://stackoverflow.com/questions/1374457/find-out-how-many-times-a-regex-matches-in-a-string-in-python
    return sum(1 for m in DITTO.finditer(s))


def resolve_row(previous_values: dict, current_row, column_map: dict) -> dict:
    """
    Resolve ditto marks
    :param previous_values:
    :param current_row:
    :param column_map: workflow_id -> CSV column_number
    :return: workflow_id -> resolved string
    """
    results = dict()
    for workflow_id, column_number in column_map.items():
        status_column = column_number + 1
        if current_row[status_column] == 'blank':
            results[workflow_id] = ''
        else:
            try:
                previous_value = previous_values[workflow_id]
                results[workflow_id] = resolve_cell(previous_value, current_row[column_number], workflow_id)
            except KeyError:
                # Can't change anything if there wasn't a previous value
                results[workflow_id] = current_row[column_number]
    return results


def resolve_cell(previous_value: str, literal: str, workflow_id: str) -> str:
    nbr = count_dittos(literal)
    if nbr:
        result = ''
        # TODO
    else:
        result = literal
    return result


# 21955 Names
# 21969 Ratings
# 21986 Where Born
# 21987 Occupation
# 22014 Age
# 22015 Where Enlisted
# 22016 Date of Enlistment
# 22031 Ship's Number
# 22038 Term of Enlistment
# 22044 Eyes, Hair & Complexion
# 22045 Height
