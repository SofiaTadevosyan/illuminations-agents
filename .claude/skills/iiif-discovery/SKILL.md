---
name: iiif-discovery
description: Find IIIF manifests and canvases of Armenian manuscripts (UCLA collection) that contain illuminations, and record them as candidates for download. Used by the downloader.
---

# IIIF discovery

## Purpose
Turn a request ("10 illuminated pages from UCLA Armenian manuscripts") into a
list of IIIF canvases with their image service URLs.

## Permitted operations
- Fetch pages and JSON (WebFetch, or `requests` in a script).
- Write `data/manifests/*.json` (cached manifests) and `data/candidates.csv`.
- Write/modify `scripts/data/iiif_discover.py`.
- Not permitted: downloading full images (that is image-download), inventing URLs.

## Required inputs
- One or more manifest URLs, collection URLs, or a pointer to
  https://www.armenian-manuscripts-index.com/ / UCLA Library Digital Collections pages.
- Target number of images (default 10).

## Instructions
1. Locate manifest URLs (index pages and UCLA item pages link to the IIIF manifest).
2. Fetch and cache each manifest in `data/manifests/<shelfmark_or_id>.json`.
3. Support both Presentation API v2 (`sequences[0].canvases[].images[0].resource.service['@id']`)
   and v3 (`items[].items[0].items[0].body.service[0].id`).
4. For each canvas keep: manifest URL, canvas id, label, width, height, image
   service id, rights/attribution (`license`/`rights`, `attribution`/`requiredStatement`).
5. Select illuminated pages: prefer canvases whose label or structures/ranges
   mention miniature, illumination, portrait, khoran/canon table, headpiece;
   otherwise fetch a thumbnail (`/full/200,/0/default.jpg`) and look at it with Read.
6. Write `data/candidates.csv` (columns above + `reason`).

## Expected outputs
`data/manifests/`, `data/candidates.csv`, `scripts/data/iiif_discover.py`,
and in the REPORT: number of manifests, canvases, selected candidates.
