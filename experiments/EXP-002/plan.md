# EXP-002: illumination-level baseline

- level: illumination (folios where one miniature fills most of the page)
- split: dev, `level == illumination` in data/metadata.csv (5 images, all from LSU1)
- hypothesis: the same YOLOE baseline works better here than on pages, because the elements are larger.
- change vs previous: none (baseline). Same pipeline and settings as EXP-001, different image set.
- feedback_source: none (first experiment)
- pipeline: YOLOE text prompts only, defaults from configs/models.yaml
- ground truth: none. Qualitative assessment and annotation-free indicators only.
