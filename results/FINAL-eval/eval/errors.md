# FINAL-eval errors (held-out eval split, manuscript LSU170-766, 5 images)

Pipeline: `scripts/segment.py` with `scripts/segment_config.yaml` (EXP-004/EXP-005 settings: `yoloe-26s-seg.pt`, synonym prompts, per-label NMS 0.5, conf 0.15, imgsz 1024).

**Accuracy not measurable: no ground truth.** `data/annotations/` is empty, so mask AP50, recall and F1 cannot be computed and the three accuracy acceptance criteria are neither met nor failed. Everything below comes from annotation-free indicators and from one reviewer looking at the overlays. It is a judgement, not a measurement.
Numbered outlines are in `viz/` (ids = annotation ids in `predictions.json`).

## Validation and cost
- `validation.json`: valid, 0 errors. 14 masks are split into 2 to 6 polygons (warning only). Category order matches `configs/labels.txt`, and all 5 images are in the `eval` split. The run_log counts match the predictions.
- Time: mean 3.55 s/img, max 4.32 s (limit 30): **met**. Peak memory 1275 MB (limit 4000): **met**. Model loading time is not included.
- Detections: 23 in total (human figure 15, animal 5, plant 3, architecture 0). Mean score 0.50 (range 0.16 to 0.80). Every image has at least one detection.

## Visual judgement per image
| image (level) | id | label | score | judgement |
|---|---|---|---|---|
| 0006 (illum., Resurrection) | 2 | human figure | 0.66 | correct (Christ; banner excluded, small stray fragment in the cloud) |
| | 3, 1 | human figure | 0.58, 0.80 | correct (the two angels, wings included) |
| | missed | human figure | - | the 3 small myrrhbearers on the right horizon |
| 0007 (page, Matthew) | 4, 5 | human figure | 0.66, 0.53 | correct (evangelist, angel) |
| | 6 | animal | 0.46 | correct: bird-shaped (zoomorphic) initial |
| | 7 | plant | 0.42 | marginal floral ornament: correct only if ornaments count as `plant` (labels policy still undecided) |
| | missed | architecture | - | the large **column** and room in the miniature, plus the small town at the left |
| | missed | plant | - | the landscape tree at the left |
| 0016 (illum., Ascension/sermon) | 10 | human figure | 0.66 | correct (Christ), with 6 parts; small fragments bleed onto the apostles |
| | 8, 11 | human figure | 0.71, 0.66 | correct (orange and pink apostles) |
| | 9 | human figure | 0.70 | **merged**: front apostle together with the 2 or 3 apostles behind him |
| | 12 | human figure | 0.31 | partial: green apostle, head and shoulders only |
| | missed | human figure | - | about 5 apostles in the crowded left group (mostly heads only) |
| 0020 (illum., John 21) | 13, 15 | human figure | 0.72, 0.42 | correct (Christ, Peter in the water) |
| | 14, 18 | human figure | 0.64, 0.21 | correct (two small disciples in the boat) |
| | 16 | animal | 0.24 | **merged**: the fish on the coals is a real animal, but the mask also covers the large brown net or sack |
| | 19 | animal | 0.16 | **wrong**: the boat hull and net (there is no boat class) |
| | 17 | animal | 0.23 | **wrong**: dark rock or bush on the far shore |
| 0021 (page, John) | 20 | human figure | 0.80 | correct (evangelist) |
| | 22 | animal | 0.37 | correct: the eagle, John's symbol |
| | 23 | plant | 0.19 | correct (tree; trunk cut off) |
| | 21 | plant | 0.39 | marginal floral ornament (same policy question as id 7) |
| | missed | plant / animal | - | palm tree at the left; zoomorphic initial (two bird heads) |

## Per class summary (visual)
| class | detections | correct | merged / partial | wrong | obvious misses |
|---|---|---|---|---|---|
| human figure | 15 | 13 | 2 (ids 9 merged, 12 partial) | 0 | about 8 (3 small myrrhbearers, about 5 crowd apostles) |
| animal | 5 | 2 (6, 22) | 1 (16) | 2 (17, 19) | 1 (zoomorphic initial, 0021) |
| plant | 3 | 1 (23) + 2 ornaments (policy) | 0 | 0 | 2 trees (0007, 0021) |
| architecture | 0 | - | - | - | the column/room in 0007 (the only clear architecture in eval) |

A rough visual estimate of figure recall is about 15 of 23 (0.6), but it is not a metric. No detection falls on text, a headpiece or the gold frame.

## Consistency with dev
- **Human figures are reliable**, as in dev. Every figure detection is a real figure. The failure modes are the same as in dev: dense crowds get merged or partly missed (compare LSU1_0130 and LSU1_0160 in EXP-004), and very small background figures are missed.
- **Architecture: still 0**, as in every dev experiment. The prominent column in 0007 is missed, which confirms that YOLOE with these prompts does not detect architecture in this style.
- **Plant**: same behaviour as dev. Marginal floral ornaments are labelled `plant` (dev: corner flowers in LSU1_0110). The one real tree found (0021) is new.
- **Animals: new behaviour.** Dev found at most 1 animal per experiment. Here there are 5, but on inspection only 2 are clean, both large and isolated (eagle, bird initial). The 3 low-score detections (0.16 to 0.24, all in 0020) are 1 merged and 2 wrong. Animal precision on eval is therefore about 2.5 of 5. The higher count does not mean animals are solved: this later, naturalistic watercolour style simply gives YOLOE clearer animal shapes than the dev manuscripts.
- **New on this manuscript**: object classes outside the vocabulary are absorbed into `animal` (boat id 19, net id 16). Dev never showed this. Below 0.25 the `animal` label is unreliable here.
- Cost matches dev (dev EXP-005 3.65 s/img, 1303 MB; eval 3.55 s/img, 1275 MB).
