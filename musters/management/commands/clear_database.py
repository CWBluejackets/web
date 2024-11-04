import json


from django.core.management.base import BaseCommand

from musters.management.commands._csv_tool import process_file
from musters.management.commands._metadata_handling import Metadata
from musters.models import Vessel, MusterCell, DerivedCell

# https://docs.djangoproject.com/en/dev/howto/custom-management-commands/

# USAGE:
# conda activate cwbweb
# python manage.py -c CREDENTIALS.json clear_database


DB_NAME = 'cwb'


class Command(BaseCommand):
    help = 'Clear the database'

    def add_arguments(self, parser):
        # Positional arguments
        parser.add_argument("input_files", nargs="+", type=str)

        # Named (optional) arguments
        parser.add_argument('-c', dest='credentials_file',
                            type=str,
                            required=True,
                            metavar='CREDENTIALS.json',
                            help='credentials file')

    def handle(self, *args, **options):
        with open(options['credentials_file']) as f:
            credentials = json.load(f)
        # delete all Vessel, MusterCell, DerivedCell
        # everything else should get hit by on_delete=models.CASCADE
        print("This will clear the database completely.")
        answer = input("Are you sure? (y/N) ")
        if answer.lower().startswith('y'):
            print('Deleting...')
            vessels = Vessel.objects.all()
            vessels.delete()
            muster_cells = MusterCell.objects.all()
            muster_cells.delete()
            derived_cells = DerivedCell.objects.all()
            derived_cells.delete()
        else:
            print('Cancelled!')

