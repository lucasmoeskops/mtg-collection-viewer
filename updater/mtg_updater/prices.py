"""
Importing one price file into mtg_price, shared by the bulk_update, download_prices and replay_prices commands.

Price files live in PRICES_DIR (/prices in the container) and are named default-cards-<scryfall timestamp>-<dollar_per_euro×100>.json:
a JSON array of Scryfall cards, reduced to the keys in PRICE_FILE_KEYS.
"""
import json
import logging
import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from django.conf import settings
from django.db import connection, transaction
from django.db.models import Exists, OuterRef
from django.utils.timezone import now

from .helpers import normalize_collector_number, update_mtg_price_point_from_mtg_card
from .models import MTGCardData, MTGCardPrice, MTGPriceImport

logger = logging.getLogger(__name__)

PRICE_FILE_RE = re.compile(r"^default-cards-(\d{14})-(\d+)\.json$")
PRICE_FILE_KEYS = ("id", "set", "collector_number", "prices")
# Mirrors the price point deduplication; a file younger than this is a snapshot, older ones are backfills
WINDOW = timedelta(days=5)


@dataclass(frozen=True)
class PriceFile:
    path: Path
    timestamp: datetime
    dollar_per_euro: float

    @property
    def is_recent(self):
        return now() - WINDOW < self.timestamp < now() + timedelta(days=1)


@dataclass(frozen=True)
class ImportResult:
    import_id: int
    handled: int
    not_in_file: int
    updated: int
    source: str


def prices_dir() -> Path:
    return Path(settings.PRICES_DIR)


def price_file_name(timestamp: datetime, dollar_per_euro: float) -> str:
    return f"default-cards-{timestamp:%Y%m%d%H%M%S}-{round(dollar_per_euro * 100)}.json"


def parse_price_file(path: Path) -> PriceFile | None:
    match = PRICE_FILE_RE.match(path.name)
    if not match:
        return None
    timestamp = datetime.strptime(match.group(1), "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
    return PriceFile(path=path, timestamp=timestamp, dollar_per_euro=int(match.group(2)) / 100)


def list_price_files() -> list[PriceFile]:
    """Every price file in PRICES_DIR, oldest first."""
    files = (parse_price_file(path) for path in prices_dir().iterdir())
    return sorted((f for f in files if f), key=lambda f: f.timestamp)


def import_price_file(
    path, dollar_per_euro: float, timestamp: datetime, newest: int | None = None, missing_only=False, show_progress=False,
) -> ImportResult:
    """
    Stores the prices of one file and recomputes the collection values of its import.
    missing_only: only cards released before the file without a price in its window (fills history of new cards).
    """
    if not (.1 < dollar_per_euro < 10):
        raise ValueError(f'Unexpectedly weird currency exchange: {dollar_per_euro}')
    timestamp_date = timestamp.date()
    is_recent = now() - WINDOW < timestamp < now() + timedelta(days=1)
    with open(path, 'rb') as f:
        all_data = json.load(f)
    price_import = start_price_import(str(path), dollar_per_euro, timestamp)
    lookup = defaultdict(list)
    for i, card in enumerate(all_data):
        lookup[card['set'], normalize_collector_number(card['collector_number'])].append(i)
    card_data_qs = MTGCardData.objects.all().order_by('-id')
    if missing_only:
        # Same window as the price point deduplication: a card with a price in it is already covered by this file
        has_price = MTGCardPrice.objects.filter(
            mtg_data=OuterRef('pk'),
            timestamp__gt=timestamp - WINDOW,
            timestamp__lt=timestamp + WINDOW,
        )
        card_data_qs = card_data_qs.filter(release_date__lt=timestamp_date).exclude(Exists(has_price))
    if newest:
        card_data_qs = card_data_qs[:newest]
    cards = list(card_data_qs)
    count = len(cards)
    logger.debug('%s: handling %d cards', Path(path).name, count)
    not_in_file = updated = 0
    for i, card_data_instance in enumerate(cards):
        if card_data_instance.release_date >= timestamp_date:
            card_data_instance.prices.filter(timestamp__lte=timestamp).delete()
            continue
        follow_indices = lookup.get((card_data_instance.series, card_data_instance.cardnumber))
        if not follow_indices:
            not_in_file += 1
            continue
        follow_indices.sort(key=lambda i: all_data[i]['collector_number'])
        card_data = all_data[follow_indices[0]].copy()
        for index in follow_indices[1:]:
            for key, val in all_data[index]['prices'].items():
                if card_data['prices'].get(key) is None:
                    card_data['prices'][key] = val
        update_mtg_price_point_from_mtg_card(
            prices=card_data['prices'], instance=card_data_instance, dollar_per_euro=dollar_per_euro,
            timestamp=timestamp, price_import=price_import,
        )
        updated += 1
        if show_progress:
            print(f'\r{i}/{count}', end='', flush=True)
    if show_progress:
        print(f'\r{count}/{count}')
    # Only a recent import sees ownership as it is at price time; older ones are estimates
    source = 'snapshot' if is_recent else 'backfill'
    finish_price_import(price_import, source=source)
    result = ImportResult(import_id=price_import.id, handled=count, not_in_file=not_in_file, updated=updated, source=source)
    logger.debug(
        '%s: %d cards handled, %d not in the file; import %d finished (%s)',
        Path(path).name, result.handled, result.not_in_file, result.import_id, source,
    )
    return result


def start_price_import(file, dollar_per_euro, timestamp):
    # Mirrors the price point deduplication: one import per +-5 day window, re-running a file reuses it
    price_import = MTGPriceImport.objects.filter(
        price_timestamp__gt=timestamp - WINDOW,
        price_timestamp__lt=timestamp + WINDOW,
    ).order_by('-price_timestamp').first() or MTGPriceImport(price_timestamp=timestamp)
    price_import.price_timestamp = max(price_import.price_timestamp, timestamp)
    price_import.started_at = now()
    price_import.finished_at = None
    price_import.source_file = file
    price_import.dollar_per_euro = dollar_per_euro
    price_import.save()
    return price_import


def finish_price_import(price_import, source):
    cards_updated = MTGCardPrice.objects.filter(price_import=price_import).count()
    # One transaction, database clock: finished_at must equal calculated_at, otherwise the app sees the values as outdated
    with transaction.atomic(), connection.cursor() as cursor:
        cursor.execute(
            'UPDATE mtg_price_import SET finished_at = now(), cards_updated = %s WHERE id = %s',
            [cards_updated, price_import.id],
        )
        cursor.execute('SELECT compute_collection_values(%s, %s)', [price_import.id, source])
