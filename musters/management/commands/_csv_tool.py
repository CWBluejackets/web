import csv
import os
import re
from datetime import date
from typing import Tuple

from musters.management.commands._metadata_handling import Metadata, make_index_key_from_pathname
from musters.models import MusterLine, MusterCell, Sheet, Vessel, Muster
from ._ditto import resolve_row

DATE_RE = re.compile(r'(\d+)/(\d+)/(\d+)')


def process_file(metadata0: Metadata, filename: str, debug_dir: str):
    """
    Create a sheet and add it and its lines to the database.
    :param metadata0: object derived from muster log and inventory
    :param filename: CSV file name
    :return:
    """
    index_key = make_index_key_from_pathname(filename)
    file_metadata = metadata0.get_metadata(index_key)
    vessel_name = file_metadata['vessel_ui']
    volume = file_metadata['volume']
    sheet_number = file_metadata['sheet']
    form_type = file_metadata['type']
    muster_date = file_metadata['muster_date']
    nara_url = file_metadata['nara_url']
    vessel = get_or_create_vessel(vessel_name)
    muster = get_or_create_muster(vessel, muster_date)
    sheet = Sheet(muster=muster, form_type=form_type, nara_url=nara_url,
                  nara_sheet_no=sheet_number, nara_volume_no=volume,
                  filename=filename)
    sheet.save()
    previous_values = None
    debug_filename = make_debug_filename(debug_dir, filename)
    with open(filename) as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            if i == 0:
                columns = row
                column_map = make_column_map(columns)
            elif i == 1:
                process_row(sheet, metadata0, column_map, row, previous_values)
                previous_values = updated_values
            else:
                process_row(sheet, metadata0, column_map, row, previous_values)
                previous_values = updated_values
    sheet.save()
    return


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
    :return: column position numbers to workflows
    """
    return {column: columns.index(column) for column in columns[1::4]}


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
    try:
        muster = Muster.objects.get(vessel=vessel, date=muster_date)
    except Muster.DoesNotExist:
        muster = Muster(vessel=vessel, date=muster_date)
        muster.save()
    return muster


def convert_date(date_string: str) -> date:
    """
    Convert date string from metadata to date object
    :param date_string: e.g. "28/01/63"
    :return: e.g. date(1863, 02, 28)
    """
    match = DATE_RE.fullmatch(date_string)
    day = int(match.group(1))
    month = int(match.group(2))
    year = 1800 + int(match.group(3))
    return date(year, month, day)


# TODO
# Process row by passing a map of previous values, column map, and row contents to one
# function that returns a map of current (resolved) values, a map of literal values,
# a map of confidence scores, and an expanded row with resolved values (5 columns per workflow)
# so we can output a debugging CSV showing the literal and resolved values.


def process_row(sheet, metadata0, column_map, row, previous_values: dict) -> Tuple[MusterLine, dict]:
    """
    Process one row of the sheet and populate the database.
    :param updated_values: values that may have been modified by ditto resolution
    :param sheet: Sheet object
    :param metadata0: derived from muster log and inventory
    :param column_map: index of columns and workflows
    :param row: CSV row as list of str
    :return: MusterLine object after saving
    """
    row_no = row[0]
    muster_line = MusterLine(sheet=sheet, row_no=row_no)
    muster_line.save()
    if '21955' in column_map:
        muster_line.name = create_cell(muster_line, row, column_map, updated_values, '21955')
    if '21969' in column_map:
        muster_line.rating = create_cell(muster_line, row, column_map, updated_values, '21969')
    if '21986' in column_map:
        muster_line.where_born = create_cell(muster_line, row, column_map, updated_values, '21986')
    if '21987' in column_map:
        muster_line.occupation = create_cell(muster_line, row, column_map, updated_values, '21987')
    if '22014' in column_map:
        muster_line.age = create_cell(muster_line, row, column_map, updated_values, '22014')
    if '22015' in column_map:
        muster_line.where_enlisted = create_cell(muster_line, row, column_map, updated_values, '22015')
    if '22016' in column_map:
        muster_line.date_of_enlistment = create_cell(muster_line, row, column_map, updated_values, '22016')
    if '22031' in column_map:
        muster_line.ship_no = create_cell(muster_line, row, column_map, updated_values, '22031')
    if '22038' in column_map:
        muster_line.term_of_enlistment = create_cell(muster_line, row, column_map, updated_values, '22038')
    if '22044' in column_map:
        muster_line.eyes_hair_complexion = create_cell(muster_line, row, column_map, updated_values, '22044')
    if '22045' in column_map:
        muster_line.height = create_cell(muster_line, row, column_map, updated_values, '22045')
    muster_line.save()
    return muster_line, resolved_values


def create_cell(muster_line, row, column_map, updated_values, workflow_id):
    """
    Add MusterCell object to the database.
    :param workflow_id:
    :param updated_values: values that may have been modified by ditto resolution
    :param column_map: index of workflow IDs to CSV column numbers
    :param muster_line: MusterLine object
    :param row: CSV row as list of str
    :return: MusterCell object after saving
    """
    start_column = column_map[workflow_id]
    contains_ditto = False
    if row[start_column + 1] == 'blank':
        machine_string = ''
    else:
        machine_string = row[start_column]
    confidence = row[start_column + 2]
    if updated_values:
        value = updated_values[workflow_id]
        contains_ditto = (value != machine_string)
    else:
        value = machine_string
    cell = MusterCell(machine_string=machine_string, confidence=confidence,
                      value=value, contains_ditto=contains_ditto)
    cell.save()
    return cell
