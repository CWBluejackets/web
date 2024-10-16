import argparse
import csv
import json
import os
import re
import sys
from datetime import date

from _metadata_handling import Metadata, make_index_key_from_pathname

# TODO
# https://docs.djangoproject.com/en/dev/howto/custom-management-commands/



# https://stackoverflow.com/questions/32088702/using-django-for-cli-tool
if __name__ == '__main__':
    sys.path.append(os.getcwd())
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "main.settings")
    import django
    print('FOO!')
    django.setup()
    from musters.models import Vessel, Sheet, Muster, MusterLine, MusterCell

DB_NAME = 'cwb'
FILENAME_RE = re.compile(r'(\d+)_(.+)_(\d+)\.csv')
DATE_RE = re.compile(r'(\d+)/(\d+)/(\d+)')

# tables:
# public | musters_ancestryrecord     | table | cwb
# public | musters_derivedcell        | table | cwb
# public | musters_muster             | table | cwb
# public | musters_mustercell         | table | cwb
# public | musters_musterline         | table | cwb
# public | musters_sheet              | table | cwb
# public | musters_vessel             | table | cwb


def process_file(metadata0: Metadata, filename: str):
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
    with open(filename) as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            if i == 0:
                columns = row
                column_map = make_column_map(columns)
            else:
                process_row(sheet, metadata0, column_map, row)
    sheet.save()
    return


def make_column_map(columns):
    return {column: columns.index(column) for column in columns[1::4]}


def get_or_create_vessel(vessel_name: str):
    try:
        vessel = Vessel.objects.get(name=vessel_name)
    except Vessel.DoesNotExist:
        vessel = Vessel(name=vessel_name)
        vessel.save()
    return vessel


def get_or_create_muster(vessel, muster_date_str):
    muster_date = convert_date(muster_date_str)
    try:
        muster = Muster.objects.get(vessel=vessel, muster_date=muster_date)
    except Muster.DoesNotExist:
        muster = Muster(vessel=vessel, date=muster_date)
        muster.save()
    return muster


def convert_date(date_string: str) -> date:
    match = DATE_RE.fullmatch(date_string)
    day = int(match.group(1))
    month = int(match.group(2))
    year = 1800 + int(match.group(3))
    return date(year, month, day)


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

def process_row(sheet, metadata0, column_map, row):
    row_no = row[0]
    muster_line = MusterLine(sheet=sheet, row_no=row_no)
    muster_line.save()
    if '21955' in column_map:
        muster_line.name = create_cell(muster_line, row, column_map['21955'])
    if '21969' in column_map:
        muster_line.rating = create_cell(muster_line, row, column_map['21969'])
    if '21986' in column_map:
        muster_line.where_born = create_cell(muster_line, row, column_map['21986'])
    if '21987' in column_map:
        muster_line.occupation = create_cell(muster_line, row, column_map['21987'])
    if '22014' in column_map:
        muster_line.age = create_cell(muster_line, row, column_map['22014'])
    if '22015' in column_map:
        muster_line.where_enlisted = create_cell(muster_line, row, column_map['22015'])
    if '22016' in column_map:
        muster_line.date_of_enlistment = create_cell(muster_line, row, column_map['22016'])
    if '22031' in column_map:
        muster_line.ship_no = create_cell(muster_line, row, column_map['22031'])
    if '22038' in column_map:
        muster_line.term_of_enlistment = create_cell(muster_line, row, column_map['22038'])
    if '22044' in column_map:
        muster_line.eyes_hair_complexion = create_cell(muster_line, row, column_map['22044'])
    if '22045' in column_map:
        muster_line.height = create_cell(muster_line, row, column_map['22045'])
    muster_line.save()
    return muster_line


def create_cell(muster_line, row, start_column):
    if row[start_column + 1] == 'blank':
        machine_string = ''
    else:
        machine_string = row[start_column]
    confidence = row[start_column + 2]
    value = machine_string
    cell = MusterCell(machine_string= machine_string, confidence=confidence, value=value)
    cell.save()
    return cell

if __name__ == '__main__':
    oparser = argparse.ArgumentParser(description="Load CSVs into the CWB database",
                                      formatter_class=argparse.ArgumentDefaultsHelpFormatter)

    oparser.add_argument('-c', dest='credentials_file',
                         type=str,
                         required=True,
                         metavar='FILE.json',
                         help='credentials file')

    oparser.add_argument('-m', dest='muster_log',
                         type=str,
                         required=True,
                         metavar='FILE.csv',
                         help='muster log file')

    oparser.add_argument('-M', dest='muster_inventory',
                         type=str,
                         required=True,
                         metavar='FILE.csv',
                         help='muster log file')

    oparser.add_argument('input_files',
                         nargs='+',
                         metavar='FILE.csv',
                         help='input CSV files')

    options = oparser.parse_args()

    with open(options.credentials_file) as f:
        credentials = json.load(f)

    metadata = Metadata(options.muster_log, options.muster_inventory)

    for input_file in options.input_files:
        process_file(metadata, input_file)
