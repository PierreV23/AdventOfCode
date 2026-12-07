#!/usr/bin/env bash
mkdir -p $(date +%Y/day%d)
cp -n templates/py.py $(date +%Y/day%d/p1.py)
cp -n templates/py.py $(date +%Y/day%d/p2.py)
chmod +x $(date +%Y/day%d/p1.py)
chmod +x $(date +%Y/day%d/p2.py)
cd $(date +%Y/day%d)