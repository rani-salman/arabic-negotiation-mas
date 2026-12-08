"""E2 table: mean rating per criterion per system, winner counts, flip rate.

python -m eval.e2.metrics [--runs runs/e2]  -> runs/e2/e2_table.md, e2_metrics.json
Paired Wilcoxon signed-rank per criterion (MAS vs human, same pair); exact binomial test on wins.
"""
import argparse
import json
from math import comb
from pathlib import Path

from eval.e1.config import ROOT
from eval.e2.judge import CRITERIA


def binom_two_sided(k, n):
    p = sum(comb(n, i) for i in range(n + 1) if comb(n, i) <= comb(n, k)) / 2 ** n
    return min(1.0, p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="runs/e2")
    ap.add_argument("--set", default="judge_set_50")
    a = ap.parse_args()
    runs = ROOT / a.runs / a.set
    J = {f.stem: json.load(open(f, encoding="utf-8")) for f in sorted((runs / "judge").glob("*.json"))}
    F = {f.stem: json.load(open(f, encoding="utf-8")) for f in sorted((runs / "judge_flip").glob("*.json"))}
    F = {k: v for k, v in F.items() if k in J}
    try:
        from scipy.stats import wilcoxon
    except ImportError:
        wilcoxon = None
    rows, out = [], {"n_pairs": len(J), "criteria": {}}
    for c in CRITERIA:
        m = [float(r["scores"]["mas"][c]) for r in J.values()]
        h = [float(r["scores"]["human"][c]) for r in J.values()]
        p = wilcoxon(m, h).pvalue if wilcoxon and any(x != y for x, y in zip(m, h)) else None
        out["criteria"][c] = {"mas": sum(m) / len(m), "human": sum(h) / len(h), "wilcoxon_p": p}
        rows.append(f"| {c} | {sum(h)/len(h):.2f} | {sum(m)/len(m):.2f} | {p:.3g} |" if p is not None else
                    f"| {c} | {sum(h)/len(h):.2f} | {sum(m)/len(m):.2f} | n/a |")
    wins = {k: sum(r["winner"] == k for r in J.values()) for k in ("mas", "human", "invalid")}
    n = wins["mas"] + wins["human"]
    out["wins"] = wins
    out["wins_binomial_p"] = binom_two_sided(wins["mas"], n)
    changed = [k for k in F if F[k]["winner"] != J[k]["winner"]]
    out["flip"] = {"n": len(F), "winner_changed": len(changed), "ids": changed,
                   "first_position_wins_orig": sum(J[k]["raw"].get("winner", "")[:1] == "A" for k in F),
                   "first_position_wins_flip": sum(F[k]["raw"].get("winner", "")[:1] == "A" for k in F)}
    out["first_position_wins_all50"] = sum(r["raw"].get("winner", "").strip()[:1] == "A" for r in J.values())
    md = ["| Criterion | Human | MAS | Wilcoxon p |", "|---|---|---|---|", *rows, "",
          f"Winner: MAS {wins['mas']}, human {wins['human']}, invalid {wins['invalid']} of {len(J)} "
          f"(two-sided binomial p = {out['wins_binomial_p']:.3g}).",
          f"Flip check: winner changed in {len(changed)} of {len(F)} pairs when A and B were swapped.",
          f"Position A chosen in {out['first_position_wins_all50']} of {len(J)} main-run judgments."]
    (runs / "e2_table.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    json.dump(out, open(runs / "e2_metrics.json", "w"), indent=1)
    print("\n".join(md))


if __name__ == "__main__":
    main()
