#!/bin/bash
# the town outside: the whole of it small (only ever seen out of focus), the part the last stop looks at large, in two strips
cd "$(dirname "$0")"; mkdir -p out; P=${BLENDER_PYTHON:-python3}
$P krakow.py low -1.28 1.28 .10 -.48 900 48
$P krakow.py a -.33 .09 .085 -.225 3500 64
$P krakow.py b .05 .45 .085 -.225 3500 64
