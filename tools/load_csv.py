import argparse
import json

import psycopg2
import csv

DB_NAME = 'cwb'

# tables:
#  public | musters_ancestryrecord     | table | cwb
#  public | musters_derivedcell        | table | cwb
#  public | musters_muster             | table | cwb
#  public | musters_mustercell         | table | cwb
#  public | musters_musterline         | table | cwb
#  public | musters_sheet              | table | cwb
#  public | musters_vessel             | table | cwb


def process_file(connection0, input_file0):
    # TODO
    return


oparser = argparse.ArgumentParser(description="Load CSVs into the CWB database",
                                  formatter_class=argparse.ArgumentDefaultsHelpFormatter)

oparser.add_argument('-c', dest='credentials_file',
                     type=str,
                     required=True,
                     metavar='FILE.json',
                     help='credentials file')

oparser.add_argument('input_files',
                     nargs='+',
                     metavar='FILE.csv',
                     help='input CSV files')

options = oparser.parse_args()

with open(options.credentials_file) as f:
    credentials = json.load(f)

psycopg2.connect("dbname=test user=postgres")

connection = psycopg2.connect(dbname=DB_NAME, user=credentials['postgresql']['USER'],
                              password=credentials['postgresql']['PASSWORD'], host='localhost')

for input_file in options.input_files:
    process_file(connection, input_file)
