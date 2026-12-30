"""Does the 2022 answer change if the extra AmeriSpeak respondents are included?

    python python/sensitivity.py data/GSS2022.dta

The main analysis uses wtssnrps, which covers the main sample only. The survey also has a
weight for the main and extra samples together (wtssnrps_as). This repeats the analysis with it.
"""
import sys

import pandas as pd

from run import COLUMNS, analyse, load

raw = load(sys.argv[1], [c if c != "wtssnrps" else "wtssnrps_as" for c in COLUMNS])
data = raw.apply(pd.to_numeric, errors="coerce")
data = data[data.usedup.between(1, 5) & data.suphelp.between(1, 4) & (data.wtssnrps_as > 0)]
data = data.rename(columns={"vstrat": "stratum", "vpsu": "cluster_id", "wtssnrps_as": "weight"})
data["exhausted"] = (data.usedup <= 2).astype(int)
data["supervisor"] = data.suphelp.map(lambda x: "helpful" if x <= 2 else "not helpful")
for kind, label, people, pct, low, high in analyse(data):
    if kind != "level":
        print(f"{label:<26} n={people:<5} {pct} ({low} to {high})")
