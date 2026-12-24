#!/bin/bash
# Runs the journey's checks (tools/journey/check/Main.kt) on the zones in the
# app's assets:  tools/journey/check.sh map|walk|camera [name=value ...]
# Needs Kotlin 1.9 (kotlinc on the PATH) and Java; compiles only when a source changed.
cd "$(dirname "$0")/../.." || exit 1
unset JAVA_TOOL_OPTIONS _JAVA_OPTIONS
OUT=${JOURNEY_CLASSES:-/tmp/journey-check}
GAME=app/src/main/java/com/davidsnake/game
SRC="$GAME/journey/*.kt $GAME/Recognizers.kt $GAME/MlModel.kt $GAME/GameEngine.kt $GAME/LabLog.kt $GAME/InputSession.kt tools/journey/check/*.kt"
LIB=${KOTLIN_HOME:-$(dirname "$(dirname "$(readlink -f "$(command -v kotlinc)")")")}/lib/kotlin-stdlib.jar
if [ ! -e "$OUT/stamp" ] || [ -n "$(find $SRC -newer "$OUT/stamp" 2>/dev/null)" ]; then
  mkdir -p "$OUT"
  if [ -n "$KTC" ]; then $KTC jvm -no-stdlib -cp "$LIB" -jvm-target 17 -d "$OUT" $(realpath $SRC) || exit 1
  else kotlinc -nowarn -cp "$LIB" -jvm-target 17 -d "$OUT" $SRC || exit 1; fi
  touch "$OUT/stamp"
fi
exec java -cp "$OUT:$LIB" com.davidsnake.game.journey.check.MainKt "${ZONES:-app/src/main/assets/journey}" "$@"
