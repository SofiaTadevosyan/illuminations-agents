# Demo 2: Dataset check (downloader)

> **Presenter notes (not pasted)**
> - Duration: about 2-4 min (one downloader delegation). If the images are missing (fresh runtime), the
>   downloader re-downloads them from UCLA IIIF (~74 MB for all 16 canvases). Do this once during the
>   rehearsal so the live run only verifies them.
> - Show on screen: the delegation message the orchestrator writes (PRECIS fields), then the REPORT block.
> - Why these three images (all `dev`, from the historical error tables, `results/EXP-00{1,2}/eval/errors.md`):
>   - LSU1_0035 (page): 8 enthroned kings, all missed by the historical baseline;
>   - LSU1_0197 (page): 3 fishermen and a building; the historical baseline labelled one fisherman `animal`;
>   - LSU1_0130 (illumination): crowd, donkey and foal, trees, architecture (all four classes).
> - Limitation to say aloud: all three come from one manuscript (LSU1, Gladzor Gospels).

## Prompt to paste

~~~~markdown
DEMO STAGE 2/5: dataset verification (delegate to the downloader)

**P: Problématique / Public**
The demonstration runs on exactly three development images. Before any model runs, we must prove
that these images are the ones described in the dataset records (same files, same split, same
source), so that the audience can trust that the demo is reproducible. The work is done by the
downloader subagent; the audience reads its REPORT.

**R: Ressources**
- Images (all in the dev split): LSU1_0035, LSU1_0197, LSU1_0130,
  stored at data/images/LSU1/<image_id>.jpg.
- Records: data/metadata.csv (path, sha256, level, IIIF URL, manifest URL), data/splits.json,
  data/candidates.csv, data/manifest_sources.csv.
- Tool if an image is missing: `uv run python scripts/data/iiif_download.py` (downloads the canvases
  listed in data/candidates.csv; it skips files that already exist).
- The downloader must not change data/metadata.csv, data/splits.json, data/candidates.csv,
  data/annotations/, results/ or experiments/, and must not preprocess images.

**E: Exemples**
Expected REPORT format: AGENTS.md "Report format". Example of a good finding line:
"LSU1_0035: present, sha256 matches metadata.csv, split dev, level page, 4264×5688".

**C: Critères de réussite**
- All 3 images exist and their sha256 equals data/metadata.csv.
- All 3 are in splits.json["dev"] and none is in "eval".
- Levels reported: LSU1_0035 page, LSU1_0197 page, LSU1_0130 illumination.
- Source URL (IIIF image URL and manifest URL) reported for each image.

**I: Instructions**
1. Orchestrator: delegate this task to the `downloader` with a self-contained message using the
   CLAUDE.md template (Task / Experiment: none / Inputs / Constraints / Expected output), and include
   the success criteria above as the Constraints.
2. Downloader: check the three images; download only if missing; never overwrite an existing file
   whose checksum differs (report it instead).
3. Orchestrator: read the REPORT; if any criterion fails, stop the demonstration (Blocked) and say why.
4. Orchestrator: append one line to logs/orchestrator_log.md:
   `DEMO data | 3 images verified? yes/no | decision | reason`.

**S: Sortie**
For the audience: the delegation message you sent (verbatim), the downloader's REPORT block, and a
3-row table (image_id, level, sha256 ok, source URL). No other files.
~~~~
