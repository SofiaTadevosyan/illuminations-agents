# FINAL-eval recommendation (final report, held-out eval split)

**Accuracy not measurable: no ground truth.** The pipeline meets the time limit (max 4.3 s against 30) and the memory limit (1275 MB against 4000). Whether it meets mask AP50 ≥ 0.40, recall ≥ 0.50 and F1 ≥ 0.45 is unknown on both dev and eval. Eval behaviour matches dev: figures are reliable, crowds get merged, and architecture is never found. This report does not start a new loop step.

## Main limitations of the final pipeline
1. **No architecture is ever detected** (0 in dev and in eval). The column and room in LSU170-766_0007 are missed.
2. **Crowds and small figures**: overlapping apostles get merged (id 9) or are only partly found (id 12, about 5 missed in 0016). Small background figures are missed (the myrrhbearers in 0006).
3. **The `animal` label is unreliable below about 0.25.** It absorbs objects outside the vocabulary (boat id 19, rock id 17, net merged into id 16). Correct animals (eagle, bird initial) score 0.37 or higher.
4. **The labels policy is ambiguous.** Marginal floral ornaments are labelled `plant` (ids 7 and 21), and the zoomorphic initials have no agreed class.
5. All quality statements are visual judgements on 16 images from 5 manuscripts (11 dev, 5 eval).

## Highest-value next steps (ranked)
1. **Turn pre-annotations into verified ground truth (human task).** First decide in `configs/labels.txt` whether marginal ornaments count as `plant`, headpieces as `architecture`, and zoomorphic initials as `animal`. Then correct `results/FINAL-eval/predictions.json` (copied to `data/pre_annotations/` by the detector) and the dev pre-annotations (`data/pre_annotations/EXP-005/`):
   - delete ids 17 and 19;
   - cut the net out of id 16;
   - split id 9;
   - complete id 12;
   - add the missed figures, the column/room (0007), the trees (0007 and 0021) and the zoomorphic initial (0021).

   Then copy the corrected files into `data/annotations/` and re-run `scripts/eval/evaluate.py` on dev and eval. Without this step none of the acceptance criteria can be checked.
2. **Add a box-proposal model for architecture, animal and plant**, keeping YOLOE for figures. Use Florence-2-base grounding ("column", "building", "tree", "bird", "boat") with `mobile_sam.pt` masks, both permitted in `configs/models.yaml`. Expected effect: the column in 0007 and the trees are found. A "boat" prompt would also catch boats as their own detection, so they stop being labelled animal (map it to no label, or log it).
3. **Add a per-label minimum score of 0.25 for `animal` only, or VLM verification of `animal` crops.** On eval this removes ids 17, 19 and 16 (all wrong or merged) and keeps 6 and 22. This is post-processing only. Check it on dev once ground truth exists, because EXP-006's global per-label minimum score was rejected there.
