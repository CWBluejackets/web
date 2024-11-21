import json
import os
import re

from django.core.management.base import BaseCommand

from musters.management.commands._csv_tool import process_file
from musters.management.commands._metadata_handling import Metadata


# https://docs.djangoproject.com/en/dev/howto/custom-management-commands/

# USAGE:
# conda activate cwbweb
# python manage.py load_corrections -j path/to/reconciled_classifications.json
#                                      path/to/pipeline/output/manifest_BATCH_00000_updated.json
#                                      path/to/pipeline/output/manifest_BATCH_00001_updated.json ...


class Command(BaseCommand):
    help = 'Load phase 2 corrections using JSON from classifications and updated batch manifests'

    def add_arguments(self, parser):
        # Positional arguments
        parser.add_argument("input_files", nargs="+", type=str)

        # Named (optional) arguments
        parser.add_argument('-j', dest='updates',
                            type=str,
                            required=True,
                            metavar='classifications.json',
                            help='JSON file produced by phase2-process-classifications.py')

        parser.add_argument('-d', dest='debug_dir',
                            type=str,
                            default=None,
                            metavar='DIR',
                            help='debug CSV output directory')

        parser.add_argument('batch_files', metavar='BATCH_01234_updated.json',
                            nargs='+',
                            help='batch files updated with subject IDs')

    def handle(self, *args, **options):
        # credentials are loaded in settings.py
        os.makedirs(options['debug_dir'], exist_ok=True)

        for input_file in options['input_files']:
            process_file(metadata, input_file, options['debug_dir'])
