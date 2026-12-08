"""Code check on a generated seller reply: every product, price and spec it states must come from the
products the Response Generation Agent was given. No LLM call.

check_reply(reply, allowed, catalogue_models, extra_numbers) -> list of problems (empty = passes)
  allowed           the candidate dicts given to the agent (and the offered product, with _offer_price)
  catalogue_models  normalised model names of the current catalogue, to spot products not in `allowed`
  extra_numbers     prices the reply may repeat without a product (the buyer's budget, the old price)
"""
import re
from typing import Dict, Iterable, List, Optional, Set

AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
NUM = r"(\d+(?:[.,]\d+)?)"
PRICE_RE = [re.compile(r"\$" + NUM), re.compile(NUM + r"\s*(?:\$|دولار|usd|dollars?|يورو|euros?|€)", re.I),
            re.compile(r"(?:السعر|سعره|سعرها|بسعر|price)\s*(?:بالدولار|باليورو)?\s*(?:هو|is|:)?\s*" + NUM + r"(?!\s*%)", re.I)]
# (field(s) to check, pattern): a number followed by its unit
SPEC_RE = [
    (("p_camera", "s_camera", "pixel"), re.compile(NUM + r"\s*(?:ميجا ?بكسل|ميغا ?بكسل|ميجابيكسل|ميغابيكسل|mp\b|megapixels?)", re.I)),
    (("weight",), re.compile(NUM + r"\s*(?:غرام|غراماً|غرامًا|جرام|جراماً|grams?\b|g\b)", re.I)),
    (("battery",), re.compile(NUM + r"\s*(?:مللي ?أمبير|ملي ?أمبير|مللي أمبير في الساعة|mah\b)", re.I)),
    (("ram",), re.compile(r"(?:ram|رام|الذاكرة العشوائية|ذاكرة الوصول العشوائي|الذاكرة)\s*(?:بسعة|سعة|سعتها|:)?\s*" + NUM
                         + r"|" + NUM + r"\s*(?:جيجا ?بايت|غيغا ?بايت|جيجا|gb)\s*(?:من\s*)?(?:ram|رام|ذاكرة|الذاكرة)", re.I)),
]


def norm(s) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(s or "").lower())


def _core(model) -> str:
    """Model name without a trailing variant in brackets: "galaxy a9 pro ( 2016 )" -> "galaxya9pro"."""
    return norm(re.sub(r"\(.*?\)", "", str(model or "")))


def _nums(text: str) -> List[float]:
    return [float(x.replace(",", ".")) for x in re.findall(r"\d+(?:[.,]\d+)?", str(text).translate(AR_DIGITS))]


def _values(p: Dict, field: str) -> Set[float]:
    v = p.get(field)
    if v is None or str(v).strip().lower() in ("", "nan", "none"):
        return set()
    if str(v).strip().lower() == "no":
        return {0.0}
    vals = set(_nums(v))
    if field == "ram":  # catalogue quirk: "3/4 GB" variants stored as 34
        vals |= {float(d) for x in list(vals) if x >= 10 and x == int(x) and len(str(int(x))) == 2 for d in str(int(x))}
        vals |= {round(x * 1024) for x in list(vals) if x < 1}  # 0.5 GB written as 512 MB
    return vals


def _latin_runs(text: str) -> List[str]:
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9 .\-()+]*", text)


def _keys(p: Dict) -> Set[str]:
    return {k for k in (_core(p.get("model")), norm(p.get("model"))) if len(k) >= 2}


def mentions(text: str, products: List[Dict]):
    """(position, product) for every candidate named in the text; the most specific name wins."""
    out = []
    for m in re.finditer(r"[A-Za-z0-9][A-Za-z0-9 .\-()+'/]*", text):
        run = norm(m.group(0))
        best = None
        for p in products:
            hit = max((k for k in _keys(p) if k in run), key=len, default=None)
            if hit and (best is None or len(hit) > best[0]):
                best = (len(hit), p)
        if best:
            out.append((m.start(), best[1]))
    return out


def check_reply(reply: str, allowed: List[Dict], catalogue_models: Optional[Iterable[str]] = None,
                extra_numbers: Iterable[float] = ()) -> List[str]:
    text = str(reply or "").translate(AR_DIGITS)
    problems = []
    allowed = [p for p in allowed if p]
    allowed_keys = set().union(*(_keys(p) for p in allowed)) if allowed else set()
    colours = norm(" ".join(str(p.get("colour", "")) for p in allowed))

    # 1) products that were not given to the agent
    if catalogue_models:
        for run in _latin_runs(text):
            words = run.split()
            for i in range(len(words)):
                for j in range(i + 1, min(len(words), i + 5) + 1):
                    k = norm(" ".join(words[i:j]))
                    if (len(k) >= 5 and k in catalogue_models and k not in colours
                            and not any(k in a or a in k for a in allowed_keys)):
                        problems.append(f"product not among the candidates: {' '.join(words[i:j])}")
    # 2) prices
    prices = {float(p["_offer_price"]) for p in allowed if isinstance(p.get("_offer_price"), (int, float))}
    prices |= {float(p["_previous_price"]) for p in allowed if isinstance(p.get("_previous_price"), (int, float))}
    prices |= {float(p["price"]) for p in allowed if isinstance(p.get("price"), (int, float))}
    prices |= {float(p["discount"]) for p in allowed if isinstance(p.get("discount"), (int, float))}
    prices |= {float(x) for x in extra_numbers}
    base = sorted(prices)
    prices |= {abs(a - b) for a in base for b in base if a != b}  # "saves you 325$"
    for rx in PRICE_RE:
        for m in rx.finditer(text):
            v = float(m.group(1).replace(",", "."))
            if not any(abs(v - p) <= 0.5 for p in prices):
                problems.append(f"price {m.group(1)}$ is not a price of the candidates")
    # 3) specs: each number with a unit belongs to the candidate named most recently before it
    named = mentions(text, allowed)
    for fields, rx in SPEC_RE:
        for m in rx.finditer(text):
            before = [p for pos, p in named if pos < m.start()]
            if not before:
                continue
            p = before[-1]
            v = float(next(g for g in m.groups() if g).replace(",", "."))
            if v in set(_nums(p.get("model"))):
                continue
            # "it has ..." may refer to another product named in this or the previous sentence
            starts = [0] + [x.end() for x in re.finditer(r"[.!؟?\n]+", text[:m.start()])]
            window = starts[-2] if len(starts) > 1 else 0
            near = {id(q): q for pos, q in named if window <= pos < m.start()}
            if any(any(abs(v - h) <= 0.05 * max(h, 1) for h in set().union(*(_values(q, f) for f in fields)))
                   for q in near.values()):
                continue
            have = set().union(*(_values(p, f) for f in fields))
            if not have:
                problems.append(f"{p.get('model')}: {fields[0]} {v:g} stated, but the catalogue has no value")
            elif not any(abs(v - h) <= 0.05 * max(h, 1) for h in have):
                problems.append(f"{p.get('model')}: {fields[0]} {v:g} stated, catalogue has {sorted(have)}")
    return list(dict.fromkeys(problems))
