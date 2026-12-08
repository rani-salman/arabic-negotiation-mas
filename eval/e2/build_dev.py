"""A development set for E2: 15 PPD conversations, same eligibility as the test set, none of the 50 test ones.
Changes to the MAS are tried on this set only; the 50 test pairs are run once, after the code is frozen.

python -m eval.e2.build_dev PATH/TO/ppd_ready.csv
"""
import json
import random
import sys
from pathlib import Path

from eval.e2.build_set import conversations, eligible

SEED = 20261210
OUT = Path(__file__).resolve().parent / "sets" / "judge_dev_15.json"


def main():
    test = {p["ppd_conversation"] for p in json.load(open(OUT.parent / "judge_set_50.json", encoding="utf-8"))["pairs"]}
    pool = []
    for ppd_id, rows in conversations(sys.argv[1]):
        dev = eligible(rows)
        if dev and ppd_id not in test:
            turns = []
            for r in rows:
                turns += [{"role": "buyer", "text": str(r["UserArabic"]).strip()},
                          {"role": "seller", "text": str(r["AgentArabic"]).strip()}]
            pool.append({"ppd_conversation": ppd_id, "device_type": dev, "human": turns})
    rng = random.Random(SEED)
    chosen = sorted(rng.sample(pool, 15), key=lambda p: p["ppd_conversation"])
    for i, p in enumerate(chosen):
        p.update(id=f"e2dev_{i:03d}", seed=SEED + i, mas_is=rng.choice(["A", "B"]))
    json.dump({"name": "judge_dev_15", "seed": SEED, "excludes": "the 50 test conversations", "flip_check_ids": [],
               "pairs": [{k: p[k] for k in ("id", "ppd_conversation", "device_type", "seed", "mas_is", "human")} for p in chosen]},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(pool), [p["device_type"] for p in chosen])


if __name__ == "__main__":
    main()
