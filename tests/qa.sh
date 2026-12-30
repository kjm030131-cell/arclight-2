#!/bin/bash
# the whole game, two checks at a time: printf 'name|command' lines on stdin -> /tmp/qa/<name>.txt
export ROOT=${ROOT-/home/user/web}
run(){ n=${1%%|*}; c=${1#*|}; s=$(date +%s); timeout ${LIM:-190} node $c > /tmp/qa/$n.txt 2>&1; echo "$n exit $? $(( $(date +%s)-s ))s"; }; export -f run
xargs -d '\n' -P2 -I{} bash -c 'run "$1"' _ {}
