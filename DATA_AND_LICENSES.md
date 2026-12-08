# Data and licenses

| Item | Source | Version | License | In this package |
|---|---|---|---|---|
| Our code (src/, scripts/, tests/, validate/, website/ source) | written for this study | this package | MIT (LICENSE) | yes |
| Gururangan et al. 2018, Annotation Artifacts in Natural Language Inference Data | https://arxiv.org/abs/1803.02324 and https://aclanthology.org/N18-2017/ | arXiv v2 | CC BY 4.0 | no; cited only, PDF kept outside the package |
| SNLI 1.0 (Bowman et al. 2015) | https://huggingface.co/datasets/stanfordnlp/snli | revision cdb5c3d5eed6ead6e5a341c8e56e669bb666725b | CC BY-SA 4.0 | parquet files no (shared cache, sha256 in SOURCES.md); 8 test hypotheses and premises appear in website/public/data.json and the built site, with attribution |
| Derived results (results/) | produced by this study from SNLI | 2026-12-05 runs | CC BY-SA 4.0, since predictions and word lists derive from SNLI | yes |
| numpy, pandas, pyarrow, scikit-learn, scipy, pytest | PyPI, pinned in environment/uv.lock | see uv.lock | BSD-3-Clause (numpy, pandas, scikit-learn, scipy), Apache-2.0 (pyarrow), MIT (pytest) | no; installed by uv |
| Vite, TypeScript | npm, pinned in website/package-lock.json | see package-lock.json | MIT (Vite), Apache-2.0 (TypeScript) | no; development dependencies, not shipped in website/dist |

No dependency requires a license other than MIT for our code. Share-alike applies to the SNLI-derived files in results/ and to the SNLI text shown on the site.
