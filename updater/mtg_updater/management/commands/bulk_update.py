import logging

from dateutil.parser import parse
from django.core.management import BaseCommand
from django.utils.timezone import make_aware, now

from ...prices import WINDOW, import_price_file

logger = logging.getLogger('mtg_updater')


class Command(BaseCommand):
    help = 'Import one price file by hand; download_prices and replay_prices do this for the files in PRICES_DIR.'

    def add_arguments(self, parser):
        parser.add_argument("file")
        parser.add_argument("dollar_per_euro")
        parser.add_argument("timestamp")
        parser.add_argument("--newest", default=0, type=int)
        parser.add_argument(
            "--missing-only", action='store_true',
            help="Only handle cards released before the file that have no price in its +-5 day window (fills history of new cards)",
        )
        parser.add_argument("--verbose", action='store_true')

    def handle(self, *args, file, dollar_per_euro, timestamp, **options):
        verbose = options['verbose']
        if verbose:
            logger.setLevel(logging.DEBUG)
        timestamp = parse(timestamp)
        if timestamp.tzinfo is None:
            timestamp = make_aware(timestamp)
        if options['missing_only'] and now() - WINDOW < timestamp:
            # Re-running a recent file would recompute its snapshot with what is owned now; it gets filled once it's a backfill
            logger.info('Skipped: a recent file is left to the regular import, --missing-only handles it once it is 5 days old')
            return
        result = import_price_file(
            file, float(dollar_per_euro), timestamp, newest=options['newest'] or None,
            missing_only=options['missing_only'], show_progress=verbose,
        )
        logger.info(
            'Price import %d finished: %d cards handled, %d of them not in the file', result.import_id, result.handled, result.not_in_file,
        )
