import argparse
import json
import re

import psycopg2
import csv

from tools.metadata_handling import Metadata, make_index_key_from_pathname

DB_NAME = 'cwb'
FILENAME_RE = re.compile(r'(\d+)_(.+)_(\d+)\.csv')


# tables:
# public | musters_ancestryrecord     | table | cwb
# public | musters_derivedcell        | table | cwb
# public | musters_muster             | table | cwb
# public | musters_mustercell         | table | cwb
# public | musters_musterline         | table | cwb
# public | musters_sheet              | table | cwb
# public | musters_vessel             | table | cwb


def process_file(connection0, metadata0: Metadata, filename: str):
    index_key = make_index_key_from_pathname(filename)
    file_metadata = metadata0.get_metadata(index_key)
    vessel = file_metadata['vessel_ui']
    volume = file_metadata['volume']
    sheet = file_metadata['sheet']
    form_type = file_metadata['type']
    muster_date = file_metadata['muster_date']
    nara_url = file_metadata['nara_url']
    # TDDO SQL create sheet, vessel
    with open(filename) as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            if i == 0:
                columns = row
            else:
                 process_row(connection0, metadata0, columns, row)



    # TODO
    return


def process_row(connection0, metadata0, columns, row):
    # TODO SQL create row and cells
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

psycopg2.connect("dbname=test user=postgres")

metadata = Metadata(options.muster_log, options.muster_inventory)

connection = psycopg2.connect(dbname=DB_NAME, user=credentials['postgresql']['USER'],
                              password=credentials['postgresql']['PASSWORD'], host='localhost')

for input_file in options.input_files:
    process_file(connection, input_file)
