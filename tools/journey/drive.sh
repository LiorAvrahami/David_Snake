#!/bin/bash
# A room played with words, move by move: for testers who don't know its solution. Between two calls the game stands still.
#   WEB=… tools/journey/drive.sh FILE new ZONE/ROOM     begins (FILE keeps the game); FILE.png shows the room
#   WEB=… tools/journey/drive.sh FILE new ZONE          ... at the lamp of a whole world, to go all through it; the numbers are the view's then
#   WEB=… tools/journey/drive.sh FILE "R5 U3 L*"        five cells right, three up, left until there is no going on; FILE.png shows
#                                                       some moments on the way, the last and largest is now. The numbers at the
#                                                       edges are the room's columns and rows.
#   WEB=… tools/journey/drive.sh FILE back              takes the last call back
# Environment: as for check.sh; SET=spears=0,... plays with other settings than the usual ones.
here=$(cd "$(dirname "$0")" && pwd); f=$(realpath -m "$1"); shift
if [ "$1" = new ]; then echo "$2" > "$f.room"; echo look > "$f"
elif [ "$1" = back ]; then [ "$(wc -l < "$f")" -gt 1 ] && sed -i '$ d' "$f"
else echo "$*" >> "$f"; fi
r=$(cat "$f.room"); z=${r%%/*}
"$here/check.sh" drive zones="$z" room="$r" file="$f" ${SET:+set=$SET} || { sed -i '$ d' "$f"; exit 1; }
read -r a b < "$f.times"
ZONES=$z node "$here/film.js" "$f.log" "$f.png" "drive:$a:$b:$r" 3 1.25 > /dev/null
