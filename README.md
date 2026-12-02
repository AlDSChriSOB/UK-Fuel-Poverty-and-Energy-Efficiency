# Fuel poverty and energy efficiency in England

**Question:** Compare modelled fuel poverty rates across English authorities and test how their descriptive association with EPC median depends on the EPC population selected.

**Sources:** [DESNZ sub-regional fuel poverty 2024, Table 2](https://www.gov.uk/government/statistics/sub-regional-fuel-poverty-data-2026-2024-data), May 2026 release; [MHCLG annual EPC live table LT_4.1](https://www.gov.uk/government/statistical-data-sets/live-tables-on-energy-performance-of-new-and-existing-dwellings-in-england-and-wales-annual), Oct 2026 release with certificates Apr 2016–Mar 2026. Link aggregate English local authorities by GSS code. No building records or postcodes are retained. Audit source counts, duplicates, denominator reconciliation, selected score range and unmatched areas.

**Measured:** 296 of 296 matched for both EPC medians. Spearman rank correlation is −0.442 for all dwellings and −0.332 for existing houses only; corresponding Pearson values −0.488 and −0.407. Correlation weighs councils equally, not households. Tied ranks are averaged. This is a sensitivity comparison, not a model of household deprivation.

**Limits:** LILEE explicitly includes an energy efficiency criterion, so these metrics are not independent. The EPC register is selected by building construction, sale and letting, has potentially old certificates, and is not representative of all dwellings. Fuel poverty rates are modelled, not direct administrative counts, and the vintages differ. Do not use the analysis to infer causation, household eligibility, or programme treatment effects.

## Reproduction

Python 3.10+. Run `python run.py` to rebuild the dashboard and summary offline from the included CSV extract. Open `index.html` in a browser. Run `python -m unittest discover -v` for unit checks. To re-fetch and re-extract pinned provider files, install `pip install -r requirements.txt` and run `python run.py --refresh`. Source URLs and SHA-256 expectations are in `run.py`; a changed provider file fails closed. Provider files themselves were not bundled. Source statistics are credited to the relevant UK government data publisher under the Open Government Licence v3.0 where applicable.
