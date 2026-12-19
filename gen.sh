#!/usr/bin/env bash
DAY=${1:-$(date +%d)}
YEAR=${2:-$(date +%Y)}
P="$YEAR/day$DAY"
mkdir -p $P
cp -n templates/py.py $P/p1.py
cp -n templates/py.py $P/p2.py
chmod +x $P/p1.py
chmod +x $P/p2.py
cd $P