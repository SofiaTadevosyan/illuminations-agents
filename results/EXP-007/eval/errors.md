# EXP-007 errors (dev, 11 images: 5 illumination + 6 page), compared with EXP-004 / EXP-005 / EXP-006

**Accuracy not measurable: no ground truth** (`data/annotations/` is empty).
"Indicators" are computed. "Visual judgement" is one reviewer's reading of each original and overlay, not a measurement.
Numbered outlines are in `viz/`. Numbers are annotation ids in `results/EXP-007/predictions.json`.
Prediction-vs-prediction matching (mask IoU, not accuracy) is in `compare_EXP-004.json` and `compare_EXP-005.json`.

## Verdict on the plan's success criterion: NOT met (2 of 6 parts fail)
| part | result | evidence |
|---|---|---|
| architecture and animal each found on a listed element | **met** | donkey 39 and foal 40 (LSU1_0130); buildings and columns 22, 42, 54, 74 |
| correct new non-figure detections outnumber wrong or merged ones | **not met** (borderline) | 14 correct vs 16 wrong or duplicate, plus 4 unclear |
| no box covers most of the page or a text block | **met** | largest box is 16% of the page (59, canon-table headpiece). Id 78 is a 33 px strip along the top scan edge: wrong, but it does not cover the page |
| human figures identical to EXP-004/005 | **met** | 34/34 and 10/10 identical (score and bbox). Image ids also match |
| time ≤ 30 s/img | **not met** | max 36.9 s, 5 of 11 images over 30 s |
| peak ≤ 4000 MB | **met** | 3002 MB |

## Checking the detector's claims
- Donkey and foal on LSU1_0130 found: **confirmed** (39, 40). The foal comes from the phrase `bird`, so the label is right but the phrase is wrong.
- Architecture about 6/8 correct: **confirmed**, 6/8. Ids 9, 42 and 59 are partial: the dome only, the tower only, and the headpiece without the columns. Wrong: 30 (Christ's mandorla) and 78 (top strip).
- Animal about 4-5/16: **confirmed**, 4 correct (39, 40, 75 ink creature, 55 magpie with a sliver mask) and 2 unclear (52 fish on the plate, 76 zoomorphic initial). There are 10 wrong. Six are "donkey"/"horse" boxes on human figures (7, 19, 26, 51, 71, 72) and four are "bird" boxes on objects or ornaments (8, 20, 27, 28).
- Plant about 4-5/10: **confirmed**, 4 correct (29 tree, 41 palm, 56 tree, 57 tree spray). There is 1 duplicate (58 is the top of tree 56), 2 unclear ornaments (73, 77) and 3 wrong (21 fragment, 53 chalice, 67 crown).
- No page-covering boxes, apart from the thin top strip on LSU36_0009: **confirmed**. The `max_box_area_frac` filter dropped 0 boxes (`florence_dropped_large` = 0 everywhere), so Florence-2 did not propose large boxes in this run.

## Per image (non-figure detections only)
| image | correct | wrong / dup | unclear | still missed |
|---|---|---|---|---|
| LSU1_0030 | 9 (dome, partial) | 7 (evangelist as donkey), 8 (desk object as bird) | - | building body |
| LSU1_0096 | 22 (arched building) | 19 (executioner as donkey), 20 (vessel as bird), 21 | - | - |
| LSU1_0110 | 29 (left tree) | 26 (apostle as donkey), 27, 28 (corner flowers as bird), 30 (mandorla as arch) | - | right tree |
| LSU1_0130 | 39 donkey, 40 foal, 41 palm, 42 tower | - | - | city walls and gate |
| LSU1_0160 | 54 (tower) | 51 (Christ as donkey), 53 (chalice as plant) | 52 (fish) | colonnade, roof |
| LSU1_0010 | 55 (magpie, poor mask), 56, 57 (trees), 59 (headpiece) | 58 (dup of 56) | - | **peacock (found in EXP-005)**, 4 partridges, heron, bird at right, columns |
| LSU1_0035 | - | 67 (crown as plant) | - | - |
| LSU1_0197 | 74 (red building) | 71 (Christ as donkey), 72 (fisherman as horse) | 73 (ornament) | boat (not in vocabulary) |
| LSU17_0004 | 75 (ink creature, new) | - | - | - |
| LSU29_0007 | - | - | 76 (zoomorphic initial) | 2 headpiece birds, second initial |
| LSU36_0009 | - | 78 (top strip) | 77 (floral headpiece) | - |

## Error types (ranked by count)
1. **Animal phrase fires on human figures** (6 of 16 animals). Five of these (7, 19, 51, 71, 72) duplicate a YOLOE figure with mask IoU 0.63 to 0.91. The sixth (26) is on a crouching apostle that YOLOE missed. The mandorla (30) also overlaps figure 24 with IoU 0.61. Florence-2 gives no confidence score (fixed 0.5), so a threshold cannot remove these.
2. **`bird` on non-animals** (8, 20, 27, 28): small objects and corner flowers. It also produces the correct foal (40), so dropping `bird` alone would cost a correct detection.
3. **Plant on objects** (53 chalice, 67 crown, 21) and a duplicate tree (58 `flower` vs 56 `tree`): per-label NMS 0.5 did not merge them because the boxes differ in size.
4. **Partial architecture**: the masks cover the dome, the tower or the headpiece, not the whole building.
5. **Lost vs EXP-004/005**: the peacock (EXP-005 id 1, correct animal) is gone. Two EXP-004 corner flowers (plant) are now labelled animal (27, 28), and the third is gone. This follows from removing YOLOE for the non-figure classes.

## Mask quality
Box prompts to MobileSAM give clean masks on large compact objects: the donkey, foal, trees, buildings and the ink creature. Masks are poor on thin objects (55 is a sliver along the magpie) and on hatched or ornamental areas (77 and 59 include background). Validation flags 42 multi-polygon masks. The worst are id 7 (17 parts) and id 72 (8 parts), both wrong detections.

## Time and memory
| | EXP-004 (illum.) | EXP-005 (page) | EXP-006 | EXP-007 (both) |
|---|---|---|---|---|
| mean s/img | 1.82 | 3.65 | 4.46 | **29.35** |
| max s/img (limit 30) | 2.15 | 5.61 | 5.34 | **36.87, not met** |
| images over 30 s | 0 | 0 | 0 | 5 of 11 |
| peak MB (limit 4000) | 1280 | 1303 | 1280 | 3002, met |

- `seconds` equals yoloe + florence + sam exactly, and excludes model loading and overlay writing. Stage means: Florence-2 18.8 s (64%), MobileSAM 6.6 s, YOLOE 4.0 s.
- **How robust the failure is.** YOLOE took 2.8 to 5.0 s here, against about 1.8 s in EXP-004, so this session was slower. Even with YOLOE set back to 1.8 s, the max stays at 35.7 s. LSU1_0035 (36.9 s, of which Florence takes 30 s for a single box) and LSU1_0197 (33.5 s) fail by margins larger than the session noise seen before. The three images at 30.1 to 31.0 s could pass in a faster session. The mean (29.35 s) sits at the limit. Conclusion: under the current Florence settings (3 beams, 1024 max tokens) the time criterion fails, and that conclusion is robust. Florence-2 dominates the time, and its time depends on decoding length, not only on session load.

## Limitations
- One reviewer, no ground truth. The scope of `plant` / `animal` / `architecture` for marginal ornaments, headpieces and zoomorphic initials is still undefined in `configs/labels.txt`, so 4 detections are "unclear".
- The figure-overlap numbers are prediction-vs-prediction mask IoU at 1/4 scale.
