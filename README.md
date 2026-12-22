# Medicaid Fraud Intelligence Platform

**Python · Unsupervised learning · Investigative analytics**

A research portfolio project by Waynewright Solomon, demonstrating how healthcare utilization data can be transformed into interpretable anomaly signals and a human-led investigation queue.

> Research demonstration only. The modern demo uses entirely synthetic claims and fictional providers. An anomaly score is not a probability of fraud, a verified finding, or a basis for adverse action.

## Explore the project

| Original research | Modernized demonstration |
|---|---|
| [Original PCA & K-Means notebook](PCA_%26_KMC_final.ipynb) | [Interactive investigation dashboard (HTML)](index.html) |
| [Original project documentation](LEGACY_README.md) | [Modern analytical notebook](Modern_Analysis.ipynb) |
| Member-level utilization segmentation | Provider-level scoring and evidence review |

The dashboard is a standalone HTML file: download it from GitHub and open it in a browser, or run the local server below. It does not need an API key, external CDN or backend.

## Results at a glance

The original notebook recorded 52,193 claim lines, 9,263 member records, three behavioral clusters, and 82.01% explained PCA variance. These are historical notebook outputs, not verified fraud outcomes.

The modern seeded simulation (seed 42) produces:

| Candidate claims | Fictional providers | Reference providers | PCA variance |
|:---:|:---:|:---:|:---:|
| **15,690** | **72** | **90** | **79.95%** |

Seven of eight injected patterns appear in the top ten ranked providers (70% precision@10 in this artificial experiment). Eleven providers receive high priority under the illustrative scoring thresholds. These are simulation metrics only, not real-world effectiveness estimates.

## Analytics workflow

```mermaid
flowchart LR
    A["Synthetic reference<br/>and candidate claims"] --> B["Provider feature<br/>aggregation"]
    B --> C["Standardization<br/>reference fit"]
    C --> D["PCA + K-Means<br/>centroid distance"]
    C --> E["Isolation Forest<br/>anomaly score"]
    D --> F["Reference-relative<br/>balanced score"]
    E --> F
    F --> G["Evidence &<br/>investigation queue"]
    G --> H["Human review"]
    classDef stage fill:#e7f4f2,stroke:#207c78,color:#123b40
    class D,E,F,G stage
```

- **Feature engineering:** claims per member, mean simulated payment, same-day repeat share, and procedure category shares.
- **Consistent fitting:** the scaler, PCA, K-Means and Isolation Forest are trained only on separate reference providers and reused for candidate scoring.
- **Interpretability:** standardized feature deviations, centroid and isolation percentiles, cluster visualization, and evidence summary.
- **Review:** search and filter cases, inspect underlying aggregates, record a local session disposition and export the filtered queue.
- **Evaluation:** the synthetic generator's injected-pattern labels are used only for aggregate simulation evaluation, never for model fitting or scoring.

## Run locally

Python 3.10+ recommended.

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m modern.build
python -m http.server 8000
```

Open http://localhost:8000. The build writes synthetic claim lines and provider scores to `modern/` and regenerates `index.html`. The CSV files are generated rather than maintained manually. The prebuilt HTML can be used without Python.

To use the modern notebook, optionally install `jupyter matplotlib` and start Jupyter from the repository root.

## Repository structure

```text
PCA_&_KMC_final.ipynb     Original notebook (unchanged)
LEGACY_README.md          Original documentation (unchanged copy)
Modern_Analysis.ipynb    New reproducible analytic walkthrough
modern/engine.py         Synthetic generator and analytical pipeline
modern/build.py          CSV and standalone dashboard builder
modern/dashboard.template.html  Frontend source
index.html                Generated interactive dashboard
tests/test_engine.py      Reproducibility and analytical checks
```

## Responsible use and limitations

- Scores are relative reference percentiles with equal weighting, not calibrated fraud probabilities. Priority bands are demonstration thresholds.
- Reference and candidate populations are synthetic; no independent real-world validation, claims adjudication or clinical appropriateness assessment has been performed. Simulated patterns are intentionally simple.
- PCA may discard useful information; cluster assumptions and sensitivity to provider specialization require testing. The simulation does not implement real peer group adjustments, longitudinal analysis or network detection.
- The deterministic evidence summary is not an LLM or autonomous agent. Review dispositions persist only for the current browser session; the CSV export can capture them.
- The original notebook is preserved for historical context. Its saved claim-level outputs should be checked for appropriate data provenance and de-identification before broader promotion.
- A production implementation would require authorized data access, privacy and security controls, independent evaluation, peer group calibration, monitoring, audit trails and investigator oversight.

## Future roadmap

1. Specialty-aware peer cohorts and longitudinal change detection.
2. Provider/member graph analytics and validated billing controls.
3. Evidence-retrieval and reporting agents with source citations and human approval.
4. Offline evaluation against adjudicated cases; monitored release gates and case-management integration.

**Author:** Waynewright Solomon · Healthcare analytics and enterprise AI delivery
