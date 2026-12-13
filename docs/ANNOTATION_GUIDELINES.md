# Annotation guidelines: the four canonical classes

The segmentation vocabulary is defined **only** in [`configs/labels.txt`](../configs/labels.txt).
Class order is the COCO `category_id` (1-based). No script hard-codes labels, so every
annotation file must use exactly these names and ids:

| id | class | what it covers |
|---|---|---|
| 1 | `human figure` | Any depicted person: Christ, saints, evangelists, angels, kings, donors, crowds, small background figures. |
| 2 | `animal` | Any depicted creature: donkey/foal, horse, birds (incl. peacock, eagle, magpie), fish. |
| 3 | `plant` | Depicted vegetation: trees, shrubs, flowers, vines, when shown as part of a scene. |
| 4 | `architecture` | Depicted built structures: buildings, towers, columns, arches, arcades, rooms or interiors, city walls. |

Anything else (text, parchment, frames, gold ground, sea, rocks, boats, furniture, nets, tools) is
**background** and gets no annotation.

## Format

- COCO instance segmentation (`images`, `categories`, `annotations`), the same structure the
  pipeline writes (see `data/pre_annotations/*/predictions.json`).
- `images[].file_name` = repository-relative path (`data/images/<MS>/<image_id>.jpg`),
  `images[].image_id` = the string id used in `data/splits.json`, `width`/`height` = original pixels.
- `annotations[].segmentation` = polygon(s) in **original image pixels**; `bbox` = `[x, y, w, h]`
  tight around the polygon; `iscrowd: 0`; `area` = polygon area.
- `categories` = the four classes above, ids 1-4, in `configs/labels.txt` order.
- Model-only fields in pre-annotations (`score`, `prompt`, `model`, `grounding_box`) may stay;
  the evaluator ignores them in ground truth. Set `info.note` to say the file was verified by a human
  and by whom/when.

## Annotation rules

These rules restate the decisions the evaluator applied when judging overlays in
EXP-001..EXP-007 and FINAL-eval (`results/*/eval/errors.md`).

1. **One instance per object.** Each figure, animal, tree or building gets its own polygon.
   Split merged boxes or masks that cover several people (for example EXP-004 ids 27, 29, 36 and
   FINAL-eval id 9).
2. **Whole visible extent.** Include crowns, hands, robes, hems and feet
   for figures, and legs and tails for animals. Leave out the gold ground around the figure. The
   evaluator flagged cut crowns (EXP-005 ids 2, 3, 4, 6, 7) and a peacock missing its legs and tail
   (EXP-005 id 1) as errors.
3. **Occlusion.** Annotate only the visible part. Do not complete hidden parts.
4. **Small and faded objects count.** Background figures, small birds and faded figures are
   annotated if a human can identify them. Recall is scored against them.
5. **Crowds.** Annotate each figure whose head or body is distinguishable. Use `iscrowd: 0` only,
   because the evaluator does not handle crowd regions.
6. **Out-of-vocabulary objects are background.** Do not label a boat, rock, table, net or
   text block with the nearest class. The model did exactly that (FINAL-eval ids 17, 19 and the net in
   id 16; EXP-006 table-as-animal), and these count as false positives.
7. **Polygon accuracy.** Follow the painted outline to within a few pixels at original resolution.
   Do not trace a model box as a rectangle unless the object really is rectangular.
8. **No drawing by agents.** Polygons are drawn or corrected by a human only (AGENTS.md, global rule 2).

## Open labelling-policy questions (must be decided before ground truth is final)

The evaluator flagged these cases as ambiguous (FINAL-eval recommendation, limitation 4). **They have
not been decided.** No experiment result depends on a choice here, because none was scored. The
annotator or project lead must decide each one, write the decision in this section, and apply it
consistently:

| case | options | where it occurs |
|---|---|---|
| Marginal floral ornaments, decorative flowers in borders | `plant` / background | LSU36_0009, LSU1_0197; FINAL-eval ids 7, 21; EXP-004 corner flowers; EXP-007 ids 73, 77 |
| Headpieces and canon-table arcades (decorative architecture) | `architecture` / background | LSU1_0010 canon-table arcade, LSU29_0007 arched headpiece; EXP-007 id 59 |
| Haloes around heads (AGENTS.md lists halos as a visual element, but the vocabulary has no `halo` class) | part of `human figure` / background / new class | most figures; EXP-002 evangelist mask in LSU1_0030 includes part of the halo |
| Zoomorphic initials (letters formed by birds or animals), birds inside headpieces | `animal` / background | LSU29_0007 (EXP-007 id 76), LSU170-766_0007 (FINAL-eval id 6), LSU170-766_0021 |

If a new class is needed instead (for example `ornament`), add it to `configs/labels.txt` first.
That changes the category ids, so every earlier prediction file then has to be re-mapped by the
evaluator. Do not edit those files by hand.
