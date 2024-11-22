import re
from collections import deque
from itertools import zip_longest

DITTO = re.compile(r'"|(do(\W)?)|(ditto(\W)?)', re.IGNORECASE)
ALL_DITTO = re.compile(r'\s*(("|(do(\W)?)|(ditto(\W)?))\s*)+', re.IGNORECASE)
PREFIX = re.compile(r'light|dark|lt(\W)?|dk(\W)?', re.IGNORECASE)


def count_dittos(s: str) -> int:
    # https://stackoverflow.com/questions/1374457/find-out-how-many-times-a-regex-matches-in-a-string-in-python
    return sum(1 for m in DITTO.finditer(s))


def resolve_row(previous_row_data: dict, current_row_data: dict) -> None:
    """
    Resolve ditto marks
    :param previous_row_data:
    :param current_row_data: modified to add 'resolved' to each cell
    """
    for workflow_id in current_row_data['content'].keys():
        cell_data = current_row_data['content'][workflow_id]
        if cell_data['status']  == 'blank':
            cell_data['resolved'] = ''
        elif previous_row_data:
            previous_value = previous_row_data['content'][workflow_id]['resolved']
            cell_data['resolved'] = resolve_cell(previous_value, cell_data['htr'], workflow_id)
        # else leave resolved value as it was, copied from htr
    return


def resolve_cell(previous_value: str, literal: str, workflow_id: str) -> str:
    if previous_value is None:
        return literal
    # if it's all ditto(s) and perhaps whitespace, copy the whole previous value
    if ALL_DITTO.fullmatch(literal):
        return previous_value
    # if no ditto(s), do not overwrite anything
    if not DITTO.search(literal):
        return literal
    # special handling for EHC
    if workflow_id == '22044':
        return resolve_ehc_ditto(previous_value, literal)
    # special handling for date of enlistment MAYBE
    if workflow_id == '22016':
        return resolve_date_ditto(previous_value, literal)
    # general handling
    return resolve_general_ditto(previous_value, literal)


def resolve_general_ditto(previous_value: str, literal: str) -> str:
    previous_tokens = previous_value.split()
    current_tokens = literal.split()
    return resolve_tokens(previous_tokens, current_tokens)


def resolve_tokens(previous_tokens, current_tokens) -> str:
    accumulator = []
    last_was_ditto = False
    for previous_token, current_token in zip_longest(previous_tokens, current_tokens, fillvalue=''):
        if DITTO.match(current_token):
            accumulator.append(previous_token)
            last_was_ditto = True
        elif current_token:
            accumulator.append(current_token)
            last_was_ditto = False
        else:
            accumulator.append(previous_token)
            last_was_ditto = False
    if last_was_ditto and (len(previous_tokens) > len(current_tokens)):
        accumulator.extend(previous_tokens[len(current_tokens):])
    return ' '.join(accumulator)


def resolve_date_ditto(previous_value: str, literal: str) -> str:
    # TODO or maybe not needed?
    return resolve_general_ditto(previous_value, literal)


def resolve_ehc_ditto(previous_value: str, literal: str) -> str:
    previous_tokens = tokenize_ehc(previous_value)
    current_tokens = tokenize_ehc(literal)
    return resolve_tokens(previous_tokens, current_tokens)


def tokenize_ehc(ehc: str):
    """
    Merge lt/light/dk/dark with following words
    :param ehc:
    :return: list of tokens
    """
    tokens = deque(ehc.split())
    result = []
    while tokens:
        token = tokens.popleft()
        if tokens and PREFIX.fullmatch(token) and not DITTO.match(tokens[0]):
            result.append(token + ' ' + tokens.popleft())
        else:
            result.append(token)
    return result

