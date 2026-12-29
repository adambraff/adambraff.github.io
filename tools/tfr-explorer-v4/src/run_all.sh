#!/bin/bash
# Rebuilds every estimate, the public CSVs and index.html from downloaded inputs. Run acquire.sh first.
set -e; cd "$(dirname "$0")"; for s in countries panel models predict survey monthly checks unfc best best2; do echo "== $s"; python3 $s.py > /tmp/tfr_$s.log 2>&1 || { tail -5 /tmp/tfr_$s.log; exit 1; }; done
node ../tests/test_engine.js > /dev/null; python3 pack.py; python3 manifest.py; python3 build.py ../index.html; python3 ../ask/build_demo.py --live
