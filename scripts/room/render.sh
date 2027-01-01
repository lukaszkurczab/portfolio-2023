#!/bin/bash
# All final renders, one after another, each in its own process. Finished pictures are skipped: after an interruption just run it again.
# A low battery pauses it and a nearly full disk stops it (ready() in shots.py).
# The first and last frame of a move are the stills themselves, so they are not rendered.
cd "$(dirname "$0")"; P=${BLENDER_PYTHON:-python3}
run() { echo "== $* $(date +%H:%M)"; sysctl -n vm.swapusage 2>/dev/null; $P room.py "$@" || exit 1; }
for t in t4 t5 t1 t2 t3; do
  spp=48; [ $t = t1 -o $t = t2 ] && spp=32
  run D 1800 $spp $t:1-99; $P pack.py; run M 960 $spp $t:1-99; $P pack.py
done
for s in "exp" "hero phone mac" "door end"; do run D 2400 64 $s; run M 1170 64 $s; done
run D 1200 1 mesh; run M 780 1 mesh
for d in "D 1200" "M 780"; do for m in "mask-hero mask-phone" mask-end mask-mac "mask-exp mask-door"; do run $d 1 $m; done; done
$P compose.py && $P version.py
