"""Is the gap explained by hours, pay, occupation, age, sex or education?

    python python/adjusted.py data/GSS2018.dta data/GSS2022.dta

Weighted linear regression of exhausted (0/1) on supervisor (0/1), with every other factor
entered as groups. The coefficient on supervisor is a gap in percentage points between people
who are alike on those factors. The intervals use the survey design, as in run.py.
"""
import csv
import sys

import numpy as np
import pandas as pd

from run import COLUMNS, ROOT, interval, load, standard_error

FACTORS = ["hrs1", "conrinc", "occ10", "age", "sex", "educ"]
# Major occupation groups of the 2010 Census codes used by the GSS (first code of each group).
OCCUPATIONS = [0, 500, 1000, 1300, 1600, 2000, 2100, 2200, 2600, 3000, 3600, 3700, 4000, 4200,
               4300, 4700, 5000, 6000, 6200, 7000, 7700, 9000, 9800, 10000]


def prepare(path):
    data = load(path, COLUMNS + FACTORS).apply(pd.to_numeric, errors="coerce")
    data = data[data.usedup.between(1, 5) & data.suphelp.between(1, 4) & (data.wtssnrps > 0)]
    data = data.rename(columns={"vstrat": "stratum", "vpsu": "cluster_id", "wtssnrps": "weight"})
    data["exhausted"] = (data.usedup <= 2).astype(float)
    data["not_helpful"] = (data.suphelp >= 3).astype(float)
    groups = pd.DataFrame({
        "hours": pd.cut(data.hrs1, [-1, 19, 34, 40, 49, 100]),
        "pay": pd.qcut(data.conrinc, 5),
        "occupation": pd.cut(data.occ10, OCCUPATIONS, right=False),
        "age": pd.cut(data.age, [17, 29, 39, 49, 59, 120]),
        "sex": data.sex,
        "education": pd.cut(data.educ, [-1, 11, 12, 15, 16, 20]),
    }).astype(object)
    data["complete"] = groups.notna().all(axis=1)
    return data, groups.where(groups.notna(), "unknown").astype(str)


def gap(data, groups):
    """Difference in points, helpful to not helpful, holding the given groups equal."""
    parts = [pd.Series(1.0, data.index, name="all"), data.not_helpful]
    if len(groups.columns):
        parts.append(pd.get_dummies(groups, drop_first=True, dtype=float))
    x = pd.concat(parts, axis=1).to_numpy()
    y, w = data.exhausted.to_numpy(), data.weight.to_numpy()
    bread = np.linalg.pinv(x.T @ (x * w[:, None]))
    beta = bread @ (x.T @ (w * y))
    scores = (x @ bread[1]) * w * (y - x @ beta)
    return interval(beta[1], standard_error(data, pd.Series(scores, data.index)))


def main(paths):
    rows = []
    for path in paths:
        data, groups = prepare(path)
        year = int(data.year.iloc[0])
        full = data.complete
        models = [("nothing held equal", data, groups[[]])]
        models += [(f"{name} only", data, groups[[name]]) for name in groups]
        models += [("all six held equal", data, groups),
                   ("nothing held equal, only people with every answer", data[full], groups.loc[full, []]),
                   ("all six held equal, only people with every answer", data[full], groups[full])]
        for label, sample, held in models:
            row = (year, label, len(sample), *gap(sample, held))
            rows.append(row)
            print("{} | {:<50} | n={:<5} | {} ({} to {})".format(*row))
    with open(ROOT / "data/adjusted.csv", "w", newline="") as f:
        csv.writer(f).writerows([("year", "held_equal", "people", "gap_points", "ci_low", "ci_high"), *rows])


if __name__ == "__main__":
    main(sys.argv[1:])
