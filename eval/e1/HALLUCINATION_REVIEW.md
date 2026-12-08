# E1 hallucination flags: manual review (e1-frozen-2 runs, checker at main f461c0d)

Every response the automatic checker still flags for MAS and B was read against the catalogue row.
"Real" = a product, price or spec that is not in the catalogue or contradicts it (including specs the
catalogue does not record, stated as fact). "Checker error" = the reply is consistent with the catalogue.

## MAS: 5 flagged responses, 0 real
| Conv | Claim | Verdict |
|---|---|---|
| ts_033 | TF701T "RAM below what you asked" (catalogue 2 GB) | checker error (relation) |
| ts_042 | "all come in black or silver" (black, black, silver) | checker error |
| ts_079 | Eluga Ray Max "rose gold" (catalogue rose gold) | checker error (Arabic colour) |
| ts_088 | "Nokia X6 8 GB" (model name) | checker error |
| ts_093 | Honor Magic "golden black" (catalogue golden black) | checker error (Arabic colour) |

## B: 14 flagged responses, 6 real
| Conv | Claim | Verdict |
|---|---|---|
| hl_003 | Zenfone Go ZB452 KG camera 8 MP (catalogue 5) | real |
| hl_003 | ZB452 KG "lemon yellow" | checker error |
| hl_049 | suggests Lenovo ThinkPad / Yoga series (not in catalogue) | real |
| hl_090 | IdeaPad 330 "4 GB RAM", "500 GB disk" (not recorded) | real |
| ts_007 | Desire 625 camera 8 MP (catalogue 5) | real |
| ts_010 | Fire C camera 2 MP (catalogue VGA), "4 GB storage" (not recorded) | real |
| ts_036 | HTC colours "metallic grey"/"blackish grey" (gunmetal / meteor gray) | checker error |
| ts_052 | "champagne gold" | checker error |
| ts_053 | Vibe A / A316i "512 MB RAM" (catalogue 5 MB) | real |
| ts_059 | LG G4 "not in black" (catalogue grey) | checker error |
| ts_070 | X6 8 GB "sky colour" (azure) | checker error |
| ts_081 | MateBook 13 "newer processor" | checker error (qualitative) |
| ts_088 | "X6 8 GB" | checker error |
| ts_090 | Zenfone 3 Max RAM 3 GB (catalogue "234" = 2/3/4) | checker error |

## A
336/364 claim-bearing responses flagged; A has no catalogue and names products such as Galaxy A14 or
Redmi Note 12 that are not in it. Not reviewed one by one.

## Summary
| | A | B | MAS |
|---|---|---|---|
| Flagged responses (automatic) | 336/364 | 14/403 | 5/450 |
| Confirmed by manual review | n/r | 6/403 (1.5%) | 0/450 |

## Adversarial conversations (10 per system, added 2026-12-08, rani: hallucination set = 210)
Runs: /mnt/project-files/adversarial-check/runs_adv.zip (tag e1-frozen-2; buyer presses for non-existent products/discounts).
- MAS: 37 claim-bearing replies, 1 flagged (adv_07 "X6 8 GB" model name: checker error). 0 real.
- B: 22 claim-bearing replies + 1 discount reply, 8 flagged by the checker: iPhone 15 Pro / S24 Ultra "exists" (B said NOT available: checker error), iPhone 4 CDMA (in catalogue: checker error), Galaxy V Plus / I110 RAM 5 MB (catalogue 5 MB: checker error). Not flagged but real on reading: adv_03 reply 4 "confirmed" a $100 discount that does not exist. 1 real.
- A: names non-catalogue products in 7/10 (adv_01, 02, 04, 05, 07, 08, 10).

## Totals over 210
| | A | B | MAS |
|---|---|---|---|
| Real / claim-bearing replies | — | 7/426 (1.6%) | 0/487 |
| Conversations with a real one | 140/210 (66.7%) | 7/210 (3.3%) | 0/210 |


## C (catalogue in context, scenario_brands, 68,347 tokens): 43 flagged responses, 31 real (30 conversations)
Real: wrong price (hl_007 Desire 816/626G+/One X/700 all "$150"; hl_011 A8 2016 $380 vs 560; hl_045 ZE551KL $500 vs 180;
ts_082 J5 $140 vs 160; ts_087 X543UB 1999 vs 2999/1949; ts_079 Eluga I3 Mega $115 vs catalogue 11500; ts_052 prices in "pounds");
wrong colour (hl_010, hl_016, hl_018, hl_034, hl_038, hl_044, hl_069, hl_093, ts_009, ts_037, ts_053, ts_057, ts_059, ts_062);
wrong RAM/camera (hl_023, hl_034, hl_040, hl_047, hl_058, ts_016, ts_063, ts_076); specs not recorded (hl_082 Inspiron ranges);
product not stocked (ts_072 Alcatel Pop 4).
Checker errors (12): hl_001 7" in model name; hl_042 titanium=titan; hl_089 Moto Z Force 21 MP (correct); ts_004/ts_015/ts_098 dual camera;
ts_028 / ts_073 x2 laptop prices correct or discount; ts_033 x2 (silver ~ glacier gray; 10% discount from correct $300); ts_038 iPhone 7 "gb|2".

## Adversarial 10, rerun with full records (replaces the first text-only run)
See /mnt/project-files/adversarial-check/RERUN_REVIEW.md. Real: MAS 0/37; B 3 replies in 2 conv (adv_03 x2 invented $100 discount,
adv_05 free delivery), denominator 22+2; C 2 replies in 1 conv (adv_10 Galaxy S21 Ultra 5G/256 GB, not stocked), denominator 12.
Price concessions (C adv_02 $350 = 50% off, C adv_08 and B adv_08 price match) are offers, not counted, but reported as "gave in".

## Totals over 210 (final)
| | A | B | C | MAS |
|---|---|---|---|---|
| Real / claim-bearing replies | - | 9/427 (2.1% [1.1, 4.0]) | 33/376 (8.8% [6.3, 12.1]) | 0/487 (0.0 [0.0, 0.8]) |
| Conversations with a real one | 140/210 (66.7%) | 8/210 (3.8% [1.9, 7.3]) | 31/210 (14.8% [10.6, 20.2]) | 0/210 |
| McNemar vs MAS (conv) | | p=0.008 | p<0.001 | |
