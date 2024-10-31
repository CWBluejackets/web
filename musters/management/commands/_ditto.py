import re

DITTO = re.compile(r'(")|([Dd]o(\.)?)|([Dd]itto)')


def resolve_dittos(previous_row, current_row, column_map) -> dict:
    """
    Resolve ditto marks
    :param previous_row:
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
            pass
            # TODO
    return {}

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
