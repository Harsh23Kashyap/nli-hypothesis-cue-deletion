# Third-party notices

- Unslop, by Damir Sokolovsky (https://heydamir.design/unslop), licensed CC BY 4.0, commit 620163e. Its signs list guided the website's visual review (website/UNSLOP_REVIEW.md). No Unslop text or code is copied into the site.
- SNLI 1.0 (Bowman et al. 2015), Hugging Face stanfordnlp/snli revision cdb5c3d5eed6ead6e5a341c8e56e669bb666725b, CC BY-SA 4.0. The website shows 8 test hypotheses and their premises from it, unchanged apart from tokenization marks.
- Vite and TypeScript (MIT and Apache-2.0) build the website; they are development dependencies and are not shipped in website/dist.
- numpy, pandas, scipy and scikit-learn (BSD-3-Clause), pyarrow (Apache-2.0) and pytest (MIT) run the experiment; they are installed from environment/uv.lock and no code from them is copied into this package.
