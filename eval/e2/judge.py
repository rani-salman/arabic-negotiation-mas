"""E2 judge: one call per pair returns both conversations' ratings and the winner.

python -m eval.e2.judge [--runs runs/e2] [--flip] [--ids ...]

Changes from the earlier run (eval/archive, llm_judge_evaluation_20260104_160245.json):
  - the conversations are labelled only A and B; the prompt no longer says which is human and which automatic;
  - the A/B side of the MAS conversation is drawn at random per pair (sets/judge_set_50.json, mas_is);
  (these two are the supervisor's changes; removing the source labels is what makes the random order blind)
  - both conversations use one identical format (the old run used different icons for human and bot turns,
    which revealed the source); the rest of the prompt text is unchanged;
  - rani (2026-12-08): the judge rates the seller only; buyer messages are context, and the buyer's
    decision to buy is not counted against or for the seller (one added paragraph);
  - pinned snapshot, temperature 0 and a fixed seed, so the flip check measures position, not sampling noise.
--flip reruns the flip-check pairs with A and B swapped.
"""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from openai import OpenAI

from eval.e1.config import ROOT

E2 = Path(__file__).resolve().parent
JUDGE_MODEL = "gpt-4o-2024-08-06"
SYSTEM = "أنت خبير في تقييم محادثات البيع. قدم ردودك بصيغة JSON فقط."
CRITERIA = ["relevance", "product_accuracy", "naturalness", "persuasiveness", "conversation_efficiency", "overall_quality"]


def fmt(transcript):
    return "\n".join(("العميل: " if t["role"] == "buyer" else "البائع: ") + " ".join(t["text"].split())
                     for t in transcript)


def judge_pair(client, human, mas, mas_is, seed):
    a, b = (mas, human) if mas_is == "A" else (human, mas)
    prompt = (E2 / "prompts" / "judge.txt").read_text(encoding="utf-8").format(conversation_a=fmt(a), conversation_b=fmt(b))
    resp = client.chat.completions.create(model=JUDGE_MODEL, temperature=0, seed=seed,
                                          response_format={"type": "json_object"},
                                          messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}])
    out = json.loads(resp.choices[0].message.content)
    side = {"A": "response_a_scores", "B": "response_b_scores"}
    other = "B" if mas_is == "A" else "A"
    scores = {"mas": out.get(side[mas_is], {}), "human": out.get(side[other], {})}
    winner = out.get("winner", "").strip().upper()[:1]
    return {"mas_is": mas_is, "raw": out, "scores": scores,
            "winner": "mas" if winner == mas_is else ("human" if winner == other else "invalid"),
            "judge_model": resp.model, "system_fingerprint": resp.system_fingerprint,
            "usage": {"in": resp.usage.prompt_tokens, "out": resp.usage.completion_tokens}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="runs/e2")
    ap.add_argument("--flip", action="store_true")
    ap.add_argument("--ids")
    ap.add_argument("--set", default="judge_set_50", help="judge_set_50 | judge_dev_15 | judge_test2_50")
    a = ap.parse_args()
    runs = ROOT / a.runs / a.set
    s = json.load(open(E2 / "sets" / f"{a.set}.json", encoding="utf-8"))
    pairs = s["pairs"]
    if a.flip:
        pairs = [p for p in pairs if p["id"] in set(s["flip_check_ids"])]
    if a.ids:
        pairs = [p for p in pairs if p["id"] in set(a.ids.split(","))]
    out = runs / ("judge_flip" if a.flip else "judge")
    out.mkdir(parents=True, exist_ok=True)
    client = OpenAI()
    for p in pairs:
        path = out / f"{p['id']}.json"
        if path.exists():
            continue
        mas = json.load(open(runs / "mas" / f"{p['id']}.json", encoding="utf-8"))
        mas_is = p["mas_is"] if not a.flip else ("B" if p["mas_is"] == "A" else "A")
        rec = judge_pair(client, p["human"], mas["transcript"], mas_is, p["seed"])
        rec.update(pair_id=p["id"], flipped=a.flip, judged_at=datetime.now(timezone.utc).isoformat())
        json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(p["id"], rec["mas_is"], rec["winner"], flush=True)


if __name__ == "__main__":
    main()
