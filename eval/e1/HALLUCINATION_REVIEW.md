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
