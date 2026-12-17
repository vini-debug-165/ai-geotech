# AI in Geotechnical Engineering
## Companion for the illustrated edition
All data are synthetic. Rescore the archived OCR and vision outputs offline, without credentials. Only an optional new vision run requires funded API access.

Use Python 3.12. Run the following commands from the directory containing this file in a clean virtual environment.

    python -m pip install -r requirements.txt
    python score.py
    python score_vision.py
    python fixture.py
    python check_cpt.py

These commands rescore the archived data, verify six workbook cases and recompute six classification results. Work on a copy before regenerating results. To rebuild the data use

    python generate.py
    python ocr.py
    python score.py
    python cpt.py
    python check_cpt.py

## Chapter 3
The OCR command requires Tesseract 5.5.0 on PATH with the English trained data. Reference eng.traineddata SHA-256 is 7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2. Changes in fonts, rasterization, language data or engine can change results.

Seed 3927 generates four separate three-row logs and an intentionally fragile positional join. The twelve PDFs and 144 dpi examples in inputs/ show three presentations of each log. Page retains the grid. Ordered uses lists in source order. Stream presents lists with blow order perturbed in C and D. Compare ordered with stream for the ordering effect. Comparing page and ordered also changes typography and parser. Templates are known. The three presentations per log and ten resolutions are paired views, not independent sites.

Run ocr.py in a copy containing only inputs/ and the script to isolate it from key.json. It receives no reference values. It rasterizes each PDF at 120, 140, ..., 300 dpi, shuffles the jobs with seed 3927 and runs PSM 6 and 11 with one OpenMP thread per job. raw/ stores unedited TSV; ocr.json contains the raster hashes and parsed records. The parser uses word center coordinates in PDF points measured down from the top. It requires one token per cell or three values per list. Unresolved slots remain null. A numeric match alone does not authorize a release.

score.py generates schema.json and metrics.csv. Each field has 120 expected cells per mode and condition. Wrong and abstained rates both use all expected cells. N is b2+b3 when available, scored separately. Scores use physical slots, including when identifiers are absent. Error and abstention totals in the book describe the OCR plus parser. Positional control totals are printed separately.

### Blind vision trial and matched OCR
The book compares two distinct experiments. The resolution sweep above tests raster sensitivity. The fixed-image trial tests repeated model calls. After the sweep, a supplemental Tesseract run used the very same PNG bytes as the vision models (matched_ocr.py, matched_ocr.json, raw/*-144-*.tsv). Run python matched_ocr.py to repeat that baseline.

GPT-5.4 (2026-03-05) and GPT-5.4 mini (2026-03-17) each received one PNG per fresh request, high detail, temperature 0, reasoning effort none, JSON object mode, 400 completion tokens maximum. See vision.py for the exact user prompt. No key, filenames, examples, context from other responses or instruction to pair by position were supplied. A letter identifying each log remains printed on the sheet. The first successful call for each model was retained as its pilot. A pre-funding rejection returned no answer and contributes no observations. Job labels use seed 3927 for scheduling, with concurrent calls. Trial numbers identify replicates, not clock order.

Four logs × three presentations × ten trials × two models = 240 responses. Within A and B the ordered and stream PNGs are byte-identical, giving ten unique images across twelve slots. Compare C and D to isolate damage. The answer key is the original log. A faithful transcription can still be wrong against that key. Repeats measure stability on four small, synthetic examples. They do not establish field accuracy.

vision_answers.jsonl preserves each original model answer string with job, usage and image metadata. score_vision.py checks membership, completeness, hashes, finish state, schema and row count. Every archived answer passed. A malformed future response stops the audit for inspection rather than silently reducing a denominator. In vision_metrics.csv, each model has 600 direct cells per presentation (120 per field), versus 60 for each matched OCR setting (12 per field). The N rows use b2 + b3, calculated offline. They are excluded from all-field totals. Null and error rates use all expected slots.

To repeat the paid trial, use a fresh copy with no vision_runs directory. Set OPENAI_API_KEY outside this folder. Review current prices and model availability before running. The local budget ledger uses historical price assumptions and is not a provider spending limit.

    python vision.py --run --pilot
    python vision.py --run
    python score_vision.py --local

The last command replaces the archive and metrics in your working copy after validation. Keep the originals for comparison. A clean rescore uses python score_vision.py alone. Model outputs can vary at temperature zero.

## Chapter 4
Import fixture.csv with rev as text. Use formulas.txt for the three output fields. NULL denotes unavailable data. fixture.py checks the stipulated exercise rules.

## Chapter 9
cpt.py uses numpy seed 603, split seed 39 and six folds. base.csv and shifted.csv hold 1,800 rows in identical order. cpt.csv duplicates base for convenience. Per-block shifts are [0, 2, -1, 3, -2, 1] MPa. Each prediction file has one label per source row, no header. scores.txt contains the original matrices (true rows, predicted columns) and fold scores. The shifted stress test was added after seeing the base case. No field calibration or project performance is implied.
