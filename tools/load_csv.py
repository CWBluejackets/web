import argparse
import json
import re
from datetime import date

import psycopg2
import csv
from django.db.models import ObjectDoesNotExist

from tools.metadata_handling import Metadata, make_index_key_from_pathname
from musters.models import Vessel, Sheet, Muster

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
                  nara_sheet_no=sheet_number, nara_volume_no=volume)
    with open(filename) as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            if i == 0:
                columns = row
            else:
                process_row(sheet, metadata0, columns, row)

    # TODO
    return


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


def process_row(sheet, metadata0, columns, row):
    # TODO create row and cells
    return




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
