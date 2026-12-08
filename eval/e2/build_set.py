"""Freeze the E2 judge set: 50 PPD human reference conversations, A/B order, and the 20 flip-check pairs.

python -m eval.e2.build_set PATH/TO/ppd_ready.csv

Eligible conversations (decided before sampling, see eval/e2/README.md):
  - one device domain (Task Info is exactly Phone, Laptop or Camera), the domains the MAS sells;
  - no images on either side (the run does not load the image adapter, and the judge reads text only);
  - every row has Arabic text on both sides, and at least 4 buyer turns.
Everything random is drawn here, once, from SEED, and written to sets/judge_set_50.json.
The file is never regenerated after the first MAS run (the script refuses to overwrite it).
"""
import json
import random
import sys
from pathlib import Path

import pandas as pd

SEED = 20261208
N_PAIRS = 50
N_FLIP = 20
DOMAINS = {"Phone": "phone", "Laptop": "laptop", "Camera": "camera"}
OUT = Path(__file__).resolve().parent / "sets" / "judge_set_50.json"


def conversations(csv_path):
    df = pd.read_csv(csv_path)
    convs, cur, start = [], [], None
    for i, r in df.iterrows():
        u, a = r["USER"], r["AGENT"]
        if not pd.isna(u) and not pd.isna(a) and str(u) == str(a) and str(u).strip().isdigit():
            if cur:
                convs.append((start, cur))
            cur, start = [], int(str(u).strip())
            continue
        cur.append(r)
    if cur:
        convs.append((start, cur))
    return convs


def eligible(rows):
    task = str(rows[0]["Task Info"]).strip()
    if task not in DOMAINS:
        return None
    for r in rows:
        if not pd.isna(r["UserImages"]) or not pd.isna(r["AgentImages"]):
            return None
        if any(pd.isna(r[c]) or len(str(r[c]).strip()) < 2 for c in ("UserArabic", "AgentArabic")):
            return None
    if len(rows) < 4:
        return None
    return DOMAINS[task]


def main():
    if OUT.exists():
        raise SystemExit(f"{OUT} exists and is frozen; delete it only if no MAS run has used it.")
    pool = []
    for ppd_id, rows in conversations(sys.argv[1]):
        dev = eligible(rows)
        if dev:
            turns = []
            for r in rows:
                turns.append({"role": "buyer", "text": str(r["UserArabic"]).strip()})
                turns.append({"role": "seller", "text": str(r["AgentArabic"]).strip()})
            pool.append({"ppd_conversation": ppd_id, "device_type": dev, "human": turns})
    rng = random.Random(SEED)
    chosen = sorted(rng.sample(pool, N_PAIRS), key=lambda p: p["ppd_conversation"])
    for i, p in enumerate(chosen):
        p["id"] = f"e2_{i:03d}"
        p["seed"] = SEED + i
        p["mas_is"] = rng.choice(["A", "B"])  # which side the MAS conversation is shown on
    flip_ids = sorted(rng.sample([p["id"] for p in chosen], N_FLIP))
    json.dump({"name": "judge_set_50", "seed": SEED, "source": "PPD (Arabic translation), ppd_ready.csv",
               "eligible_pool": len(pool), "eligibility": __doc__.split("Eligible conversations")[1].split("Everything")[0].strip(),
               "flip_check_ids": flip_ids, "pairs": [{k: p[k] for k in ("id", "ppd_conversation", "device_type", "seed", "mas_is", "human")} for p in chosen]},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    from collections import Counter
    print(f"pool={len(pool)} chosen={len(chosen)} devices={Counter(p['device_type'] for p in chosen)} "
          f"mas_is={Counter(p['mas_is'] for p in chosen)}")


if __name__ == "__main__":
    main()
