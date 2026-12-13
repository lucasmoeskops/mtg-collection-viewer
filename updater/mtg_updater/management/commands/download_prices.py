import gzip
import io
import json
import logging
import os
import re
import urllib.request
from datetime import datetime, timedelta, timezone

from django.core.management import BaseCommand, CommandError
from django.utils.timezone import now

from ...prices import PRICE_FILE_KEYS, import_price_file, list_price_files, price_file_name, prices_dir

logger = logging.getLogger('mtg_updater')

BULK_DATA_API = 'https://api.scryfall.com/bulk-data'
EXCHANGE_RATE_API = 'https://api.frankfurter.dev/v2/rate/USD/EUR'
USER_AGENT = 'mtg-card-viewer-updater/1.0'
SCRYFALL_FILE_RE = re.compile(r'^default-cards-(\d{14})\.jsonl\.gz$')
# A new file is only downloaded once the newest one is this old: prices are kept per week
FRESHNESS = timedelta(weeks=1)


def get_json(url):
    request = urllib.request.Request(url, headers={'User-Agent': USER_AGENT, 'Accept': 'application/json'})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def get_dollar_per_euro() -> float:
    """How many euros one dollar buys, from the ECB rates via Frankfurter."""
    return float(get_json(EXCHANGE_RATE_API)['rate'])


def download_price_file(url, destination) -> int:
    """
    Streams Scryfall's gzipped JSON lines into a JSON array of cards with only PRICE_FILE_KEYS, so the whole file is never in memory.
    Written to <destination>.partial first and renamed when complete. Returns the number of cards.
    """
    partial = destination.with_name(destination.name + '.partial')
    count = 0
    request = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=60) as response, \
                io.TextIOWrapper(gzip.GzipFile(fileobj=response), encoding='utf-8') as lines, \
                partial.open('w', encoding='utf-8') as out:
            out.write('[\n')
            for line in lines:
                if not line.strip():
                    continue
                card = json.loads(line)
                if count:
                    out.write(',\n')
                json.dump({key: card[key] for key in PRICE_FILE_KEYS if key in card}, out, ensure_ascii=False)
                count += 1
            out.write('\n]\n')
        os.replace(partial, destination)
    finally:
        partial.unlink(missing_ok=True)
    return count


class Command(BaseCommand):
    help = 'Download the newest Scryfall prices once the newest price file is a week old, and import them (run daily).'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true', help='Download even if the newest file is less than a week old')

    def handle(self, *args, force, verbosity, **options):
        if verbosity >= 2:
            logger.setLevel(logging.DEBUG)
        try:
            self.download(force)
        except Exception as e:
            logger.exception('Downloading prices failed: %s', e)
            raise CommandError('Downloading prices failed') from e

    def download(self, force):
        files = list_price_files()
        if files and not force and files[-1].timestamp > now() - FRESHNESS:
            # Daily proof in cron.log that the job ran, without a phone notification
            logger.info('Nothing to do: the newest price file is from %s', f'{files[-1].timestamp:%Y-%m-%d}', extra={'telegram': False})
            return

        entries = get_json(BULK_DATA_API).get('data', [])
        entry = next((e for e in entries if e.get('type') == 'default_cards'), None)
        if not entry:
            raise RuntimeError(f"No 'default_cards' in Scryfall's bulk data, only {[e.get('type') for e in entries]}")
        url = entry['jsonl_download_uri']
        match = SCRYFALL_FILE_RE.match(url.rsplit('/', 1)[-1])
        if not match:
            raise RuntimeError(f'Unexpected file name in {url}')
        timestamp = datetime.strptime(match.group(1), '%Y%m%d%H%M%S').replace(tzinfo=timezone.utc)
        if files and files[-1].timestamp >= timestamp:
            logger.info('Scryfall has no newer prices than %s yet; trying again tomorrow', f'{files[-1].timestamp:%Y-%m-%d}')
            return

        dollar_per_euro = get_dollar_per_euro()
        destination = prices_dir() / price_file_name(timestamp, dollar_per_euro)
        logger.info('Downloading the prices of %s (1 dollar = %.4f euro)', f'{timestamp:%Y-%m-%d}', dollar_per_euro)
        count = download_price_file(url, destination)
        logger.info('Downloaded %s cards to %s, importing', f'{count:,}', destination.name)

        result = import_price_file(destination, dollar_per_euro, timestamp)
        logger.info(
            'Prices of %s cards stored, collection values updated (import %d, %s)',
            f'{result.updated:,}', result.import_id, result.source,
        )
