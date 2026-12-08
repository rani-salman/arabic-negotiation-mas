"""A second held-out E2 test set: 50 PPD conversations disjoint from judge_set_50 and judge_dev_15.

The first 50 were judged once (2026-12-08) and their failure reasons were read before the MAS was revised,
so they are no longer held out. This set is drawn before any revised run and used once.
python -m eval.e2.build_test2 PATH/TO/ppd_ready.csv
"""
import json
import random
import sys
from pathlib import Path

from eval.e2.build_set import conversations, eligible

SEED = 20261211
SETS = Path(__file__).resolve().parent / "sets"
OUT = SETS / "judge_test2_50.json"


def main():
    if OUT.exists():
        raise SystemExit(f"{OUT} is frozen")
    used = {p["ppd_conversation"] for n in ("judge_set_50", "judge_dev_15")
            for p in json.load(open(SETS / f"{n}.json", encoding="utf-8"))["pairs"]}
    pool = []
    for ppd_id, rows in conversations(sys.argv[1]):
        dev = eligible(rows)
        if dev and ppd_id not in used:
            turns = []
            for r in rows:
                turns += [{"role": "buyer", "text": str(r["UserArabic"]).strip()},
                          {"role": "seller", "text": str(r["AgentArabic"]).strip()}]
            pool.append({"ppd_conversation": ppd_id, "device_type": dev, "human": turns})
    rng = random.Random(SEED)
    chosen = sorted(rng.sample(pool, 50), key=lambda p: p["ppd_conversation"])
    for i, p in enumerate(chosen):
        p.update(id=f"e2t2_{i:03d}", seed=SEED + i, mas_is=rng.choice(["A", "B"]))
    flip = sorted(rng.sample([p["id"] for p in chosen], 20))
    json.dump({"name": "judge_test2_50", "seed": SEED, "excludes": "judge_set_50 and judge_dev_15",
               "flip_check_ids": flip,
               "pairs": [{k: p[k] for k in ("id", "ppd_conversation", "device_type", "seed", "mas_is", "human")} for p in chosen]},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(pool), len(chosen))


if __name__ == "__main__":
    main()
