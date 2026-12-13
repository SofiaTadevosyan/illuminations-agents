---
name: dataset-management
description: Maintain the dataset metadata (data/metadata.csv, data/dataset_summary.json), check consistency between images, metadata and annotations, and report dataset status. Used by the downloader.
---

# Dataset management

## Purpose
Keep one trustworthy record of what is in `data/` and where it came from.

## Permitted operations
- Read anything in `data/`; write `data/metadata.csv`, `data/dataset_summary.json`.
- Write/modify `scripts/data/dataset_status.py`.
- Not permitted: deleting images, editing `data/annotations/` or `data/examples/`.

## Required inputs
`data/images/`, `data/candidates.csv`, `data/download_log.csv` (if present),
`data/annotations/` (read-only, only to list which images have references).

## Instructions
1. Rebuild `data/metadata.csv`: image_id, path, manuscript_id, canvas_id,
   manifest_url, iiif_url, width, height, sha256, rights, attribution,
   download_date, has_annotation.
2. Flag problems: images without metadata, metadata without file, duplicate
   sha256, annotations referring to missing images.
3. Write `data/dataset_summary.json`: counts (images, manuscripts, annotated
   images), problems list, last update time.
4. Write `data/splits.json` = `{"dev": [image_ids], "eval": [image_ids], "by": "manuscript"}`:
   assign whole manuscripts to one split (seed 42, about 70/30 by images). With a single
   manuscript, split by page and set `"by": "page"` with a warning. Never move files.

## Expected outputs
`data/metadata.csv`, `data/dataset_summary.json`, optional `data/splits.json`,
and in the REPORT: counts and the list of problems.
