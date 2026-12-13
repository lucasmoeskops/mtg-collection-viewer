# Sunday, december 13th 2026

## History for new cards, without guessing how many

After a quiet month, the project came back with a gap that had always been filled by hand. Cards that users add arrive without price history. Replaying all the old price files fills it in, but `bulk_update --newest N` only handles the N highest ids, so every run started with a guess at N. That is why the run was still started manually. The updater now has `--missing-only`. For each file it handles only the cards that were released before that file and have no price row in its ±5-day window, the same window that already deduplicates price rows. Replaying every file with this flag fills each gap, however old, and asks for no number at all. A throwaway Postgres confirmed it. A new card with a low id got its old price, and its current estimate was left alone. A card released after the file was skipped, and the backfilled collection value came out right to the cent. A second run wrote nothing. The verbose log now also reports how many of the handled cards don't appear in the file.

### Decision: how the run finds the new cards

- **Count the cards without any history and pass that as N**: simple, but a new card gets one price row at its first weekly import and then no longer counts, even though its past is still empty. New cards also don't have to be the highest ids.
- **Remember the highest id handled so far**: adds state that has to be kept somewhere, breaks on a failed run, and still assumes ids follow the order cards were added.
- **Let each file find its own gap** (chosen): no state and no count. A rerun is a cheap no-op, and an interrupted run is simply finished by the next one.

### Decision: cards a file doesn't contain

- **Record which cards were already checked against which file**: they would never be looked at again, but it needs a new table that would also have to be cleared if a file were ever corrected.
- **Check them again on every replay** (chosen): it costs one dictionary lookup per card and no writes. That is cheap enough to accept, and the code stays simple.

### Decision: how often to replay

- **Nightly**: new cards get their history a few days sooner. But every run parses every historical file and recomputes every week's value, and a replay of a file younger than five days would recompute its snapshot with what is owned now.
- **Weekly** (chosen): Saturdays at 1pm, an hour after the weekly price import. The colofon now tells users about it.

### Decision: files that are still recent

A file younger than five days counts as recent, and running it again recomputes its snapshot with what is owned *now*. So the replay's timing quietly depended on the import's.

- **Keep the replay close to the import**: works today, but breaks without warning if either schedule moves.
- **Skip recent files with `--missing-only`** (chosen): they are left alone until they count as backfill, a week later. Now neither schedule depends on the other.

The weekly chore no longer needs anyone to work out a number.

---

Author: Lucas Moeskops <lucasmoeskops@gmail.com>
Co-author: Claude Opus 5.5 <noreply@anthropic.com>
