# EXP-001: page-level baseline

- level: page (folios where decoration shares the page with text)
- split: dev, `level == page` in data/metadata.csv (6 images)
- hypothesis: YOLOE with text prompts from configs/labels.txt finds some of the labelled elements on whole pages, with no training. Small marginal elements are the expected weak point.
- change vs previous: none (baseline)
- feedback_source: none (first experiment)
- pipeline: YOLOE text prompts only, defaults from configs/models.yaml
- ground truth: none. Qualitative assessment and annotation-free indicators only.
