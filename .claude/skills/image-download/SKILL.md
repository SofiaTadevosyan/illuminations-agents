---
name: image-download
description: Download selected IIIF canvases as image files through the IIIF Image API, with retries and checksums, without any preprocessing. Used by the downloader.
---

# Image download

## Purpose
Retrieve the images listed in `data/candidates.csv` reliably and reproducibly.

## Permitted operations
- HTTP GET on IIIF Image API URLs; write into `data/images/<manuscript_id>/`.
- Write/modify `scripts/data/iiif_download.py`.
- Not permitted: cropping, resizing after download, colour changes, any
  preprocessing; overwriting existing files with different content.

## Required inputs
- `data/candidates.csv` (from iiif-discovery).
- Size: default `full/max` (v3) or `full/full` (v2); allowed fallback
  `full/!2048,2048` when the server refuses max size — this is a server request
  size, not preprocessing, and must be recorded.

## Instructions
1. Build URL: `{service_id}/full/{size}/0/default.jpg`.
2. Skip files already present with the same SHA-256.
3. Download with timeout 60 s, 3 retries, exponential back-off, ≤ 2 requests/s.
4. Verify the file opens with Pillow; record width, height, bytes, sha256.
5. File name: `<manuscript_id>_<canvas_index:04d>.jpg`.
6. Append results to `data/download_log.csv` (url, path, status, sha256, size_requested).

## Expected outputs
Images in `data/images/`, `data/download_log.csv`, the script, and in the
REPORT: downloaded / skipped / failed counts with reasons for failures.
