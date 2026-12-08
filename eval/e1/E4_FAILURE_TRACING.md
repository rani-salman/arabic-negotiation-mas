# E4 failure tracing (MAS, tag e1-frozen-2, E1 runs)

Failure = a satisfiable scenario that ends without agreement, or an incorrect recommendation.
Over the 200 E1 conversations (170 satisfiable): 29 failures; 1 is a metric artifact (hl_051: buyer accepted
"MacBook Air (Retina) - option 1", the suffix defeats the product lookup; hl set is not scored for task success),
leaving 28. Method: walk each per-turn trace to the first turn whose state no longer matches the scenario's
requirements (slots, merged requirements, candidates vs. correct set, action, reply) and assign one cause.

| First failure | TS set (10) | Extra set (18) | Total (28) |
|---|---|---|---|
| No failing agent: buyer insists on a discount the catalogue does not have (phones carry no discount; the MAS states the price is final or offers a cheaper match) | 5 | 11 | 16 |
| Catalogue / scenario data: tablets listed as phones (3), concatenated RAM values (2), colour names ("champagne gold" counts as gold in the ground truth, the buyer rejects it) (1) | 3 | 3 | 6 |
| User Intent Generator: Arabic brand spelling not normalised -> 0 candidates (2); a question stored as the price slot (1); "no colour preference" stored as a colour (1) | 2 | 2 | 4 |
| Dialogue Planning Agent: TERMINATE when the buyer asks for another option | 0 | 1 | 1 |
| Response Generation Agent: says a $150 phone is over a $150 budget and that a black phone is not black | 0 | 1 | 1 |
| Product Matching / Persona Tracker / Image | 0 | 0 | 0 |

Per conversation:
- no concession: ts_012, ts_028, ts_065, ts_080, ts_096, hl_000, hl_020, hl_032, hl_044, hl_052, hl_056, hl_061, hl_076, hl_081, hl_089, hl_092
- data: ts_011 (gold shades), ts_089 (Fonepad RAM "12" = 1/2 GB), ts_098 (only silver Apple items with 8 MP are iPads; ground truth itself), hl_040 (Redmi Note RAM "12"), hl_068, hl_077 (tablets)
- intent: ts_035 (زتيه -> no ZTE match, terminate; the one incorrect TS outcome), ts_092 (turn 4 "سعر vivo xplay6" became the price slot, rematch drops the budget), hl_012 (أيسوس -> no Asus laptop), hl_014 ("ليس لدي تفضيل معين للون" stored as Colour)
- planner: hl_043; response: hl_016

Not causal but seen: the tracker sometimes replaces Brand with a product line the buyer named ("Sony Xperia L", "xiaomi redmi"); matching still uses the canonical brand.

Examples for the paper:
1. ts_035 (agent failure): buyer writes ZTE as زتيه; intent keeps the spelling, the brand map has no entry, matcher returns 0, planner terminates after one clarification. First failing agent: User Intent Generator (turn 1).
2. ts_096 (no agent failure): every turn's state matches the requirements (P8 Lite 2017, black, $200, 3 GB); the buyer asks for a discount, the catalogue has none for phones, the seller states the price is final, the buyer leaves.
