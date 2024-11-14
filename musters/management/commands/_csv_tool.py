import csv
import os
import re
from collections import Counter
from datetime import date
from typing import Tuple

from musters.management.commands._metadata_handling import Metadata, make_index_key_from_pathname
from musters.models import MusterLine, MusterCell, Sheet, Vessel, Muster, STRING_LENGTH
from ._ditto import resolve_row

DATE_RE = re.compile(r'(\d+)/(\d+)/(\d+)')


def process_file(metadata: Metadata, filename: str, debug_dir: str):
    """
    Create a sheet and add it and its lines to the database.
    :param debug_dir:
    :param metadata: object derived from muster log and inventory
    :param filename: CSV file name
    :return:
    """
    index_key = make_index_key_from_pathname(filename)
    print(f'Reading {filename} with key {index_key}')
    file_metadata = metadata.get_metadata(index_key)
    vessel_name = file_metadata['vessel_ui']
    volume = file_metadata['volume']
    sheet_number = file_metadata['sheet']
    form_type = file_metadata['type']
    muster_date = file_metadata['muster_date']
    nara_url = file_metadata['nara_url']
    vessel = get_or_create_vessel(vessel_name)
    muster = get_or_create_muster(vessel, muster_date)
    if not muster:
        print('Skipping this one!')
        return
    # keep going if we can
    sheet = Sheet(muster=muster, form_type=form_type, nara_url=nara_url,
                  nara_sheet_no=sheet_number, nara_volume_no=volume,
                  filename=filename)
    sheet.save()
    # previous_values = dict workflow id -> string
    previous_row_data = None
    debug_filename = make_debug_filename(debug_dir, filename)
    debug_rows = []
    with open(filename) as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            if i == 0:
                columns = row
                column_map = make_column_map(columns)
            else:
                row_data = convert_row_to_record(row, column_map)
                if validate_status(row_data):
                    # TODO count number of refer, blank, keep and use a heuristic to treat
                    # the whole rwo as blank
                    resolve_row(previous_row_data, row_data)
                    process_row(sheet, column_map, row_data)
                    if debug_filename:
                        debug_rows.append(make_debug_row(row_data))
                    previous_row_data = row_data
                else:
                    print(f'Ignoring row {row_data["row_no"]} as blank')
        sheet.save()
    if debug_filename:
        with open(debug_filename, 'w') as f:
            writer = csv.writer(f)
            writer.writerow(make_debug_header(column_map))
            for row in debug_rows:
                writer.writerow(row)
    return


def convert_row_to_record(row: list, column_map: dict) -> dict:
    result = {'row_no': row[0],
              'content': {}}
    for workflow_id, column_no in column_map.items():
        result['content'][workflow_id] = {'htr': row[column_no],
                                          'resolved': row[column_no],
                                          'status': row[column_no + 1],
                                          'conf': row[column_no + 2],
                                          'blank': row[column_no + 3]}
    # Note: 'resolved' values are modified later
    # if 'status'=='blank' OR by ditto resolution
    return result


def validate_status(row_record):
    '''
    Treat a row as valid if it contains any 'keep' confidence score;
    or invalid if 'blank' outnumbers 'refer'
    or valid otherwise
    :param row_record:
    :return:
    '''
    content = row_record['content']
    count = Counter(value['status'] for value in content.values())
    if count['keep']:
        valid = True
    elif count['blank'] > count['refer']:
        valid = False
    else:
        valid = True
    return valid


def make_debug_filename(debug_dir: str, input_path: str):
    if debug_dir:
        base, suffix = os.path.splitext(os.path.basename(input_path))
        filename = f'{base}_debug{suffix}'
        debug_path = os.path.join(debug_dir, filename)
    else:
        debug_path = None
    return debug_path


def make_column_map(columns):
    """
    Index the workflows in the CSV header row.
    :param columns: CSV header row
    :return: workflow ID to column number
    """
    return {column: columns.index(column) for column in columns[1::4]}


def make_debug_header(column_map):
    result = ['row']
    for workflow_id in sorted(column_map.keys()):
        headings = [f'{workflow_id} {name}' for name in ['htr', 'resolved', 'status', 'conf', 'blank']]
        result.extend(headings)
    return result


def make_debug_row(row_data):
    result = [row_data['row_no']]
    for workflow_id in sorted(row_data['content'].keys()):
        data = row_data['content'][workflow_id]
        result.extend([data['htr'], data['resolved'], data['status'], data['conf'], data['blank']])
    return result


def get_or_create_vessel(vessel_name: str):
    """
    Get or create the model's vessel object based on name.
    :param vessel_name: vessel name
    :return: Vessel object
    """
    try:
        vessel = Vessel.objects.get(name=vessel_name)
    except Vessel.DoesNotExist:
        vessel = Vessel(name=vessel_name)
        vessel.save()
    return vessel


def get_or_create_muster(vessel, muster_date_str):
    """
    Get or create the model's muster object based on vessel and date.
    :param vessel: vessel object (not name)
    :param muster_date_str: date string obtained from the metadata
    :return: Muster object
    """
    muster_date = convert_date(muster_date_str)
    if muster_date:
        try:
            muster = Muster.objects.get(vessel=vessel, date=muster_date)
        except Muster.DoesNotExist:
            muster = Muster(vessel=vessel, date=muster_date)
            muster.save()
    else:
        muster = None
    return muster


def convert_date(date_string: str) -> date:
    """
    Convert date string from metadata to date object
    :param date_string: e.g. "28/01/63"
    :return: e.g. date(1863, 02, 28)
    """
    match = DATE_RE.match(date_string)
    if match:
        day = int(match.group(1))
        month = int(match.group(2))
        year = 1800 + int(match.group(3))
        result = date(year, month, day)
    else:
        print(f'Cannot parse muster date {date_string}')
        result = None
    return result


def process_row(sheet, column_map, row_data: dict) -> None:
    """
    Process one row of the sheet and populate the database.
    :param sheet: Sheet object
    :param column_map: index of columns and workflows
    :param row_data
    """
    row_no = row_data['row_no']
    muster_line = MusterLine(sheet=sheet, row_no=row_no)
    muster_line.save()
    if '21955' in column_map:
        muster_line.name = create_cell(muster_line, row_data, '21955')
    if '21969' in column_map:
        muster_line.rating = create_cell(muster_line, row_data, '21969')
    if '21986' in column_map:
        muster_line.where_born = create_cell(muster_line, row_data, '21986')
    if '21987' in column_map:
        muster_line.occupation = create_cell(muster_line, row_data, '21987')
    if '22014' in column_map:
        muster_line.age = create_cell(muster_line, row_data, '22014')
    if '22015' in column_map:
        muster_line.where_enlisted = create_cell(muster_line, row_data, '22015')
    if '22016' in column_map:
        muster_line.date_of_enlistment = create_cell(muster_line, row_data, '22016')
    if '22031' in column_map:
        muster_line.ship_no = create_cell(muster_line, row_data, '22031')
    if '22038' in column_map:
        muster_line.term_of_enlistment = create_cell(muster_line, row_data, '22038')
    if '22044' in column_map:
        muster_line.eyes_hair_complexion = create_cell(muster_line, row_data, '22044')
    if '22045' in column_map:
        muster_line.height = create_cell(muster_line, row_data, '22045')
    muster_line.save()
    return


def create_cell(muster_line, row_data, workflow_id):
    """
    Add MusterCell object to the database.
    :param workflow_id:
    :param muster_line: MusterLine object
    :param row_data: resolved data
    :return: MusterCell object after saving
    """
    confidence = row_data['content'][workflow_id]['conf']
    machine_string = row_data['content'][workflow_id]['htr']
    resolved = row_data['content'][workflow_id]['resolved']
    contains_ditto = (machine_string != resolved)
    if len(machine_string) > STRING_LENGTH:
        print(f'Truncating HTR {workflow_id} "{machine_string}"')
        machine_string = machine_string[:STRING_LENGTH]
    if len(resolved) > STRING_LENGTH:
        print(f'Truncating resolved {workflow_id} "{resolved}"')
        resolved = resolved[:STRING_LENGTH]
    cell = MusterCell(machine_string=machine_string, confidence=confidence,
                      value=resolved, contains_ditto=contains_ditto)
    cell.save()
    return cell
