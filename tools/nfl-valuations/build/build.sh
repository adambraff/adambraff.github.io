#!/bin/sh
# Rebuild everything from the raw inputs. Usage: NFL_RAW=/path/raw NFL_OUT=/path/work sh build.sh
set -e; cd "$(dirname "$0")"; : "${NFL_RAW:?set NFL_RAW}" "${NFL_OUT:?set NFL_OUT}"
for s in 01_valuations 02_markets superbowls 03_seasons 04_build 05_export; do echo "== $s"; python3 $s.py > "$NFL_OUT/$s.log"; done
