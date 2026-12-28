#!/bin/sh
# Download the public inputs into $NFL_RAW (default ./raw). No keys or logins. Forbes 2024-26 are typed in forbes_recent.csv.
set -e; HERE="$(cd "$(dirname "$0")" && pwd)"; RAW="${NFL_RAW:-raw}"; mkdir -p "$RAW/fort" "$RAW/census/x" "$RAW/wiki"; cd "$RAW"
N=https://raw.githubusercontent.com/nflverse/nfldata/master/data
for f in games.csv win_totals.csv standings.csv; do curl -fsS "$N/$f" -o $f; done
curl -fsS "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCNS" -o cpin.csv
curl -fsSL https://apps.bea.gov/regional/zip/CAINC1.zip -o census/CAINC1.zip; unzip -qo census/CAINC1.zip -d census/x
C=https://www2.census.gov/programs-surveys
curl -fsS $C/popest/datasets/2020-2025/metro/totals/cbsa-est2025-alldata.csv -o census/4ffbbc
curl -fsS $C/acs/summary_file/2025/table-based-SF/data/1YRData/acsdt1y2025-b19001.dat -o census/acsdt1y2025-b19001.dat
curl -fsS $C/cbp/datasets/2023/cbp23msa.zip -o census/cbp23msa.zip
curl -fsS --get --data-urlencode "title=List of Super Bowl champions" --data action=raw https://en.wikipedia.org/w/index.php -o wiki/sb.txt
cd fort && python3 "$HERE/fetch_fort.py"
