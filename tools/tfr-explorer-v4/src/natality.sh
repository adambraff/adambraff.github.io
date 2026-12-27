#!/bin/bash
# Downloads NCHS public-use natality files and keeps month x age x birth-order counts only (about 8.5 GB of downloads).
export B=https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/DVS/natality R=${DATA:-$(cd $(dirname $0)/.. && pwd)/work}
one(){ y=$1
 case $y in 1968) f=Nat1968.ZIP;p="32 38 12 49 0 0 2";; 1969|1970|1971) f=Nat$y.zip;p="84 41 12 63 0 0 2";;
 197?) f=Nat$y.zip;p="84 41 12 63 208 0 1";; 198[0-4]) f=Nat$y.zip;p="84 41 12 63 208 0 1";; 198[5-8]) f=Nat$y.zip;p="84 41 12 63 0 0 1";;
 1989|199[0-3]) f=Nat$y.zip;p="172 70 6 102 0 0 1";; 199?|200[0-2]) f=Nat${y}us.zip;p="172 70 6 102 0 0 1";;
 2003) f=Nat2003us.zip;p="19 89 138 212 0 13 1";; 200?|201[0-3]) f=Nat${y}us.zip;p="19 89 138 212 0 0 1";;
 2015) curl -sS --http1.1 -o $R/raw/nat/2015.zip $B/Nat2015us.zip; 7za x -so $R/raw/nat/2015.zip | $R/natcount 13 75 104 179 0 0 1 > $R/out/nat/2015.csv; return;; # PPMd archive, needs 7-Zip
 2017|2025) f=Nat${y}US.zip;p="13 75 104 179 0 0 1";; 2021|2022) f=nat${y}us.zip;p="13 75 104 179 0 0 1";; *) f=Nat${y}us.zip;p="13 75 104 179 0 0 1";; esac
 [ -s $R/out/nat/$y.csv ] && return 0
 curl -sS --http1.1 --retry 3 -o $R/raw/nat/$y.zip $B/$f && unzip -p $R/raw/nat/$y.zip 2>$R/out/nat/$y.err | $R/natcount $p >$R/out/nat/$y.csv 2>$R/out/nat/$y.log; echo "$y $(cat $R/out/nat/$y.log)"; }
mkdir -p $R/raw/nat $R/out/nat; [ -x $R/natcount ] || gcc -O3 -o $R/natcount $(dirname $0)/natcount.c
export -f one; seq 1968 2025 | xargs -P 2 -I{} bash -c 'one {}'
