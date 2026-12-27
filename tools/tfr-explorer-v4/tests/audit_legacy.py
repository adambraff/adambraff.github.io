import csv
import sys
from collections import Counter, defaultdict
from statistics import mean

mix, paired = defaultdict(list), defaultdict(list)
with open(sys.argv[1], newline="", encoding="utf-8-sig") as source:
    for row in csv.DictReader(source):
        year, age, sex, m, e, r, h, i = (
            int(row[k]) for k in
            "YEAR AGE SEX MARITAL EDUC RELIG CHILDS CHLDIDEL".split()
        )
        if sex != 2 or not 40 <= age <= 55 or h < 0:
            continue
        d = year // 10 * 10
        if 0 <= i <= 7:
            paired[d].append((h, i))
        if 1 <= m <= 5 and min(e, r) >= 0:
            mix[d].append((1 if m == 1 else 3 if m == 5 else 2,
                           0 if e < 12 else 1 if e == 12 else 2 if e < 16 else 3,
                           int(r == 4), h))

def fit(rows, target, cols):
    weights = [1 / len(rows)] * len(rows)
    for _ in range(25):
        for j in cols:
            goal = Counter(row[j] for row in target)
            total = Counter()
            for row, w in zip(rows, weights):
                total[row[j]] += w
            assert set(goal) == set(total)
            weights = [w * goal[row[j]] / len(target) / total[row[j]]
                       for row, w in zip(rows, weights)]
    mu = sum(w * row[3] for row, w in zip(rows, weights))
    return mu, 1 / sum(w*w for w in weights), max(weights)*len(rows)

a, b = mix[1970], mix[2020]
A, B = mean(x[3] for x in a), mean(x[3] for x in b)
print("n, means", len(a), len(b), A, B)
assert (len(a), len(b)) == (1449, 1403)
assert abs(A - 3.1808) < .0001 and abs(B - 2.1019) < .0001
for cols in [(0,), (1,), (2,), (0,1), (0,2), (1,2), (0,1,2)]:
    late, early = fit(b, a, cols), fit(a, b, cols)
    f, g = (late[0]-B)/(A-B), (A-early[0])/(A-B)
    print(cols, "mean/ESS/max relative weight", late, early,
          "shares", f, g, (f+g)/2)
    if len(cols) == 3:
        assert abs(late[0]-2.6738) < .0002
        assert abs(early[0]-2.4583) < .0002
for d, rows in sorted(paired.items()):
    print(d, len(rows), mean(h for h,i in rows), mean(i for h,i in rows),
          mean(i-h for h,i in rows), mean(h<i for h,i in rows))
assert len(paired[2020]) == 648
