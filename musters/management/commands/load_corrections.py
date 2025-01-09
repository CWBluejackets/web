import json
import os
import re

from django.core.management.base import BaseCommand

from musters.management.commands._corrections import assemble_subjects, make_corrections
from panoptes_client import Panoptes


# https://docs.djangoproject.com/en/dev/howto/custom-management-commands/

# USAGE:
# conda activate cwbweb
# python manage.py load_corrections -j path/to/reconciled_classifications.json
#                                      path/to/pipeline/output/manifest_BATCH_00000_updated.json
#                                      path/to/pipeline/output/manifest_BATCH_00001_updated.json ...


class Command(BaseCommand):
    help = 'Load phase 2 corrections using JSON from classifications and updated batch manifests'

    def add_arguments(self, parser):
        # Named (optional) arguments
        parser.add_argument('-j', dest='updates',
                            type=str,
                            required=True,
                            metavar='classifications.json',
                            help='JSON file produced by phase2-process-classifications.py')

        parser.add_argument('batch_files', metavar='BATCH_01234_updated.json',
                            nargs='+',
                            help='batch files updated with subject IDs')

        parser.add_argument('-u', dest='user_id',
                             type=str,
                             metavar='USERID',
                             help='Zooniverse userid')

        parser.add_argument('-p', dest='password',
                             type=str,
                             metavar='PASSWORD',
                             help='Zooniverse password')

        parser.add_argument('-c', dest='auth_file',
                             type=str,
                             metavar='PATH/zooniverse.json',
                             help='path to JSON Zooniverse credentials file')

    def handle(self, *args, **options):
        # Load Zooniverse authorization file if specified but do NOT overwrite CLI options
        if options['auth_file']:
            print(f'Loading {options["auth_file"]}')
            with open(options['auth_file'], 'r') as f:
                auth = json.load(f)
        zoo_user_id = options['user_id'] or auth['user_id']
        zoo_password = options['password'] or auth['password']
        zooniverse = Panoptes.connect(username=zoo_user_id, password=zoo_password)

        # postgres credentials are loaded in settings.py
        subject_data = assemble_subjects(options['batch_files'])
        make_corrections(subject_data, options['updates'])
