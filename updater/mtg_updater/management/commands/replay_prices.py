import logging

from django.core.management import BaseCommand, CommandError

from ...prices import import_price_file, list_price_files

logger = logging.getLogger('mtg_updater')

PROGRESS_EVERY = 20  # files between progress messages


class Command(BaseCommand):
    help = (
        'Fill in the price history of newly added cards: replays every price file older than 5 days with --missing-only '
        '(run weekly, after download_prices). Recent files are left to download_prices, whose snapshot they hold.'
    )

    def handle(self, *args, verbosity, **options):
        if verbosity >= 2:
            logger.setLevel(logging.DEBUG)
        files = [f for f in list_price_files() if not f.is_recent]
        logger.info('Filling in history of new cards from %d price files', len(files))
        added = failed = 0
        for number, price_file in enumerate(files, start=1):
            try:
                result = import_price_file(price_file.path, price_file.dollar_per_euro, price_file.timestamp, missing_only=True)
                added += result.updated
            except Exception as e:
                failed += 1
                logger.exception('%s failed: %s', price_file.path.name, e)
            if number % PROGRESS_EVERY == 0 and number < len(files):
                logger.info('%d/%d files, %s prices added so far', number, len(files), f'{added:,}')
        logger.info('History filled in: %s prices added from %d files%s', f'{added:,}', len(files), f', {failed} failed' if failed else '')
        if failed:
            raise CommandError(f'{failed} price files failed')
