import re
from collections import deque
from itertools import zip_longest

DITTO = re.compile(r'"|(do(\W)?)|(ditto(\W)?)', re.IGNORECASE)
ALL_DITTO = re.compile(r'\s*(("|(do(\W)?)|(ditto(\W)?))\s*)+', re.IGNORECASE)
PREFIX = re.compile(r'light|dark|lt(\W)?|dk(\W)?', re.IGNORECASE)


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
    # if it's all ditto(s) and perhaps whitespace, copy the whole previous value
    if ALL_DITTO.fullmatch(literal):
        return previous_value
    # if no ditto(s), do not overwrite anything
    if not DITTO.search(literal):
        return literal
    # special handling for EHC
    if workflow_id == '22044':
        return resolve_ehc_ditto(previous_value, literal)
    # special handling for date of enlistment
    if workflow_id == '22016':
        return resolve_date_ditto(previous_value, literal)
    # general handling
    return resolve_general_ditto(previous_value, literal)


def resolve_general_ditto(previous_value: str, literal: str) -> str:
    previous_tokens = previous_value.split()
    current_tokens = literal.split()
    accumulator = []
    for previous_token, current_token in zip_longest(previous_tokens, current_tokens, fillvalue=''):
        if DITTO.match(current_token):
            accumulator.append(previous_token)
        elif current_token:
            accumulator.append(current_token)
        else:
            accumulator.append(previous_token)
    if len(previous_tokens) > len(current_tokens):
        accumulator.extend(previous_tokens[len(current_tokens):])
    return ' '.join(accumulator)


def resolve_date_ditto(previous_value: str, literal: str) -> str:
    # TODO or maybe not needed?
    return resolve_general_ditto(previous_value, literal)


def resolve_ehc_ditto(previous_value: str, literal: str) -> str:
    previous_tokens = tokenize_ehc(previous_value)
    current_tokens = tokenize_ehc(literal)
    accumulator = []
    for i, current_token in enumerate(current_tokens):
        if DITTO.match(current_token):
            accumulator.append(previous_tokens[i])
        else:
            accumulator.append(current_token)
    if len(previous_tokens) > len(current_tokens):
        accumulator.extend(previous_tokens[len(current_tokens):])
    return resolve_general_ditto(previous_value, literal)


def tokenize_ehc(ehc: str):
    tokens = deque(ehc.split())
    result = []
    while tokens:
        token = tokens.popleft()
        if tokens and PREFIX.fullmatch(token):
            result.append(token + ' ' + tokens.popleft())
        else:
            result.append(token)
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
