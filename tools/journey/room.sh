#!/bin/bash
# One riddle on its own (a room file, see rooms.py), tried out in a little world that holds nothing else:
#   tools/journey/room.sh solve FILE [quick=1]             what the solver says of it (check/Solve.kt)
#   tools/journey/room.sh play FILE [seeds=12 ...]         the test player walks through it (check/Player.kt)
#   tools/journey/room.sh look FILE OUT.png [seed=1 ...]   pictures of it being played (WEB: see film.js)
# Environment: as for check.sh.
here=$(cd "$(dirname "$0")" && pwd); what=$1; f=$(realpath "$2"); shift 2
[ "$what" = look ] && { out=$(realpath -m "$1"); shift; }
d=$(mktemp -d); trap 'rm -rf "$d"' EXIT
PYTHONDONTWRITEBYTECODE=1 python3 "$here/rooms.py" "$f" --zone "$d"
[ -e "$d/room.txt" ] || exit 1
name=$(sed -n 's/^room \([^ ]*\) .*/\1/p' "$d/room.txt")
export ZONES=$d
case $what in
  solve) exec "$here/check.sh" solve "$@";;
  play) exec "$here/check.sh" walk room="$name" seeds=12 "$@";;
  look) "$here/check.sh" walk room="$name" seeds=1 log="$d/run.log" "$@" | head -1
        s=$(( $(tail -1 "$d/run.log" | sed 's/.*"n":\([0-9]*\).*/\1/') / 200 ))
        ASSETS=$d ZONES=room node "$here/film.js" "$d/run.log" "$out" 1:$((s + 1)):$(( (s + 1) / 11 + 1 )) 3 0.9;;
  *) echo "room.sh solve | play | look FILE ..."; exit 2;;
esac
