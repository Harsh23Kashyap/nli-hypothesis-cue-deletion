# website

A static Vite and TypeScript site that shows the study: 8 SNLI test hypotheses with the deleted PMI words and control words marked, the accuracy of each arm, and a case-sheet export.

- `build/project_data.py` writes `public/data.json` from the run outputs and checks every validation input hash; it needs `../environment/.venv` and the SNLI parquet files under `../../cache/datasets/snli-hf-cdb5c3d/`.
- `build/check_projection.py` compares the site data with the results and claims.
- `tools/check_export.py` checks an exported case sheet.

```
npm ci
npm run build
npm run check
npm run preview
```

`SITE_BASE` sets the path the site is served under (default `./`). `UI-SPEC.md` records the design and `UNSLOP_REVIEW.md` the visual review.
