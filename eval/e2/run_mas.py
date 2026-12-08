"""Generate the MAS side of each E2 pair from the frozen code: runs/e2/mas/{id}.json

python -m eval.e2.run_mas [--ids e2_000,e2_001] [--allow-untagged]

The buyer is played by the same model snapshot, told to be the customer of the paired human conversation
(prompts/buyer_ref.txt, which sees only that customer's own messages). Same stopping rule as E1.
Refuses to run unless HEAD is the e1-frozen tag (eval/e1/config.py code_state).
"""
import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from config.settings import MODEL_CONFIG
from eval.e1.config import MODEL, TEMPERATURE, MAX_BUYER_TURNS, ROOT, code_state
from eval.e1.llm import MeteredClient
from eval.e1.systems import MASSeller

E2 = Path(__file__).resolve().parent
SET = E2 / "sets" / "judge_set_50.json"
DEVICE = {"phone": "a mobile phone", "laptop": "a laptop", "camera": "a camera"}


def buyer_prompt(pair):
    msgs = "\n".join(f"{i}. {t['text']}" for i, t in enumerate((t for t in pair["human"] if t["role"] == "buyer"), 1))
    return (E2 / "prompts" / "buyer_ref.txt").read_text(encoding="utf-8").format(
        reference_messages=msgs, device=DEVICE[pair["device_type"]])


def buyer_turn(client, pair, transcript):
    messages = [{"role": "system", "content": buyer_prompt(pair)}]
    for t in transcript:
        messages.append({"role": "assistant" if t["role"] == "buyer" else "user", "content": t["text"]})
    if not transcript:
        messages.append({"role": "user", "content": "(The chat opens. Write your first message to the seller.)"})
    raw = None
    for attempt in range(3):  # an empty or missing buyer message is drawn again (seed + attempt)
        if attempt:
            client.seed = (client.seed or 0) + 1
        raw = client.create(model=MODEL, temperature=TEMPERATURE, max_tokens=200,
                            response_format={"type": "json_object"}, messages=messages).choices[0].message.content
        if raw and '"message": ""' not in raw.replace(" ", " "):
            break
    raw = raw or "{}"
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", raw, re.S)
        obj = json.loads(m.group(0)) if m else {"message": raw}
    status = obj.get("status") if obj.get("status") in ("continue", "accept", "leave") else "continue"
    return str(obj.get("message", "")).strip(), status, obj.get("accepted_product")


def run_pair(pair, state):
    seller_client, buyer_client = MeteredClient(), MeteredClient()
    seller = MASSeller(seller_client)
    scen = {"id": pair["id"]}
    transcript, turns = [], []
    outcome = {"agreement": False, "status": "max_turns", "accepted_product": None, "buyer_turns": 0}
    for t in range(MAX_BUYER_TURNS):
        buyer_client.start_turn(pair["seed"] * 100 + 2 * t)
        msg, status, accepted = buyer_turn(buyer_client, pair, transcript)
        transcript.append({"role": "buyer", "text": msg})
        outcome["buyer_turns"] = t + 1
        turn = {"turn": t + 1, "buyer": msg, "buyer_status": status, "buyer_accepted_product": accepted}
        if status in ("accept", "leave"):
            outcome.update(status=status, agreement=status == "accept", accepted_product=accepted)
            turns.append(turn)
            break
        seller_client.start_turn(pair["seed"] * 100 + 2 * t + 1)
        reply, extra = seller.reply(transcript, scen)
        transcript.append({"role": "seller", "text": reply})
        turn.update(seller=reply, seller_extra=extra, seller_llm=seller_client.turn_summary())
        turns.append(turn)
    return {"pair_id": pair["id"], "ppd_conversation": pair["ppd_conversation"], "code": state, "model": MODEL,
            "buyer_temperature": TEMPERATURE, "mas_model_config": MODEL_CONFIG, "max_buyer_turns": MAX_BUYER_TURNS,
            "run_at": datetime.now(timezone.utc).isoformat(), "outcome": outcome, "transcript": transcript,
            "turns": turns}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids")
    ap.add_argument("--set", default="judge_set_50", help="judge_set_50 | judge_dev_15 | judge_test2_50")
    ap.add_argument("--allow-untagged", action="store_true")
    a = ap.parse_args()
    state = code_state()
    if not state["on_tag"] and not a.allow_untagged:
        raise SystemExit(f"Not on tag {state['tag']} with a clean tree: {state}")
    out = ROOT / ("runs" if state["on_tag"] else "runs_smoke") / "e2" / a.set / "mas"
    out.mkdir(parents=True, exist_ok=True)
    pairs = json.load(open(E2 / "sets" / f"{a.set}.json", encoding="utf-8"))["pairs"]
    if a.ids:
        keep = set(a.ids.split(","))
        pairs = [p for p in pairs if p["id"] in keep]
    for p in pairs:
        path = out / f"{p['id']}.json"
        if path.exists():
            continue
        rec = run_pair(p, state)
        json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(p["id"], rec["outcome"]["status"], rec["outcome"]["buyer_turns"], flush=True)


if __name__ == "__main__":
    main()
