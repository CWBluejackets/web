import json
import os
import re

from django.core.management.base import BaseCommand

from musters.management.commands._csv_tool import process_file
from musters.management.commands._metadata_handling import Metadata

# https://docs.djangoproject.com/en/dev/howto/custom-management-commands/

# USAGE:
# conda activate cwbweb
# python manage.py load_csv <OPTIONS AND ARGUMENTS>
# python manage.py load_csv -c ~/.cwb_django.json -m path/to/Master_Sheet_Entry_Log.csv
#                           -M path/to/Muster_Roll_Inventory.csv
#                           path/to/pipeline/output/105_delaware_0007.csv
#                           path/to/pipeline/output/120_estrella_0011.csv


DB_NAME = 'cwb'
FILENAME_RE = re.compile(r'(\d+)_(.+)_(\d+)\.csv')


class Command(BaseCommand):
    help = 'Load data from CSV files'

    def add_arguments(self, parser):
        # Positional arguments
        parser.add_argument("input_files", nargs="+", type=str)

        # Named (optional) arguments
        parser.add_argument('-c', dest='credentials_file',
                            type=str,
                            required=True,
                            metavar='CREDENTIALS.json',
                            help='credentials file')

        parser.add_argument('-m', dest='muster_log',
                            type=str,
                            required=True,
                            metavar='MASTER_LOG.csv',
                            help='muster log file')

        parser.add_argument('-M', dest='muster_inventory',
                            type=str,
                            required=True,
                            metavar='MUSTER_INVENTORY.csv',
                            help='muster log file')

        parser.add_argument('-d', dest='debug_dir',
                            type=str,
                            default=None,
                            metavar='DIR',
                            help='debug CSV output directory')

    def handle(self, *args, **options):
        # if options["delete"]:
        #    poll.delete()
        with open(options['credentials_file']) as f:
            credentials = json.load(f)

        metadata = Metadata(options['muster_log'], options['muster_inventory'])

        for input_file in options['input_files']:
            process_file(metadata, input_file, options.debug_dir)


# tables:
# public | musters_ancestryrecord     | table | cwb
# public | musters_derivedcell        | table | cwb
# public | musters_muster             | table | cwb
# public | musters_mustercell         | table | cwb
# public | musters_musterline         | table | cwb
# public | musters_sheet              | table | cwb
# public | musters_vessel             | table | cwb


