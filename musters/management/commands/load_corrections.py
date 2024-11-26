import os
from datetime import datetime

from django.core.management.base import BaseCommand

from musters.management.commands._corrections import assemble_subjects, make_corrections


# https://docs.djangoproject.com/en/dev/howto/custom-management-commands/

# USAGE:
# conda activate cwbweb
# python manage.py load_corrections -j path/to/reconciled_classifications.json
#                                      path/to/pipeline/output/manifest_BATCH_00000_updated.json
#                                      path/to/pipeline/output/manifest_BATCH_00001_updated.json ...

timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
DEFAULT_LOG_FILE = os.path.join(os.environ['HOME'], f'corrections-{timestamp}.json')

class Command(BaseCommand):
    help = 'Load phase 2 corrections using JSON from classifications and updated batch manifests'

    def add_arguments(self, parser):
        # Named (optional) arguments
        parser.add_argument('-j', dest='updates',
                            type=str,
                            required=True,
                            metavar='classifications.json',
                            help='JSON file produced by phase2-process-classifications.py')

        parser.add_argument('-n', dest='dry_run',
                            action='store_true',
                            default=False,
                            help='do NOT modify the database')

        parser.add_argument('batch_files', metavar='BATCH_01234_updated.json',
                            nargs='+',
                            help='batch files updated with subject IDs')

        parser.add_argument('-L', dest='log_file',
                            metavar='FILE.json',
                            default=DEFAULT_LOG_FILE,
                            help='JSON ')

    def handle(self, *args, **options):
        # credentials are loaded in settings.py
        subject_data = assemble_subjects(options['batch_files'])
        make_corrections(subject_data, options['updates'], options['dry_run'], options['log_file'])
