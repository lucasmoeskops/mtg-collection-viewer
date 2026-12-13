#!/bin/sh
# Restores a plain SQL dump (on stdin) without dropping anything: it is loaded into a new database,
# and only when that succeeds is the current database renamed to <name>_before_<stamp> and the new one put in its place.
# Runs in the db-tools container (make import_database); the database user needs CREATEDB.
set -eu

url="$DATABASE_URL"
case "$url" in
  *\?*) query="?${url#*\?}"; base="${url%%\?*}" ;;
  *) query=""; base="$url" ;;
esac
server="${base%/*}"
name="${base##*/}"
stamp=$(date +%Y%m%d_%H%M%S)
restored="${name}_restore_${stamp}"
old="${name}_before_${stamp}"
admin="${server}/postgres${query}"

echo "Loading the dump into ${restored}"
psql -q -v ON_ERROR_STOP=1 "$admin" -c "CREATE DATABASE \"${restored}\""
if ! psql -q -v ON_ERROR_STOP=1 "${server}/${restored}${query}" >/dev/null; then
  echo "The dump did not load; ${name} is untouched and the partial copy is left in ${restored}" >&2
  exit 1
fi

echo "Swapping: ${name} -> ${old}, ${restored} -> ${name}"
psql -q -v ON_ERROR_STOP=1 "$admin" \
  -c "ALTER DATABASE \"${name}\" RENAME TO \"${old}\"" \
  -c "ALTER DATABASE \"${restored}\" RENAME TO \"${name}\""
echo "Done. The previous database is kept as ${old}; drop it yourself once you are sure."
