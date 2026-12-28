# zdr.dev

Public registry of AI data-retention scores, graded per endpoint (model, platform, and feature). Lower is better.

Live site: https://zdr.dev/

The repository root contains the generated public site. `registry.json` is the source data, and `generate.py` and `gen_ux.py` generate the site in the maintainer's working directory. `src/worker.js` handles lead and subscription requests.
