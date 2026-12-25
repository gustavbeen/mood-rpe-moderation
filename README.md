# Mood × RPE Moderation

**Study title:** Does Prior Mood Moderate the Association Between Reward Prediction Errors and Momentary Happiness? A Within-Person Secondary Analysis

**Preregistration:** [OSF, doi:10.17605/OSF.IO/72Z5C](https://doi.org/10.17605/OSF.IO/72Z5C). The analysis specification is fixed as git tag `spec-v1.0` ([PDF](docs/analysis_specification_v1.0.pdf)).

Research and analysis repository for an MSc Psychology dissertation at Arden University.

The study investigates whether prior mood moderates the association between subsequent reward prediction errors (RPEs) and momentary happiness within individuals. The primary analysis uses existing data from the online risky-choice experiments of Wang et al. (2026).

The repository contains data-validation notebooks, computational modelling, simulations evaluating the proposed estimator, and the analysis specification. Earlier work with the Great Brain Experiment (GBE) established the analysis workflow and investigated measurement issues. A possible GBE replication remains conditional.

The primary analysis estimates mood × RPE moderation on the observed happiness-rating scale. Simulations examine estimator recovery and alternative explanations for an observed interaction, including non-linear use of the rating scale. The analysis specification distinguishes the primary estimate from interpretation checks, sensitivity analyses and conditional investigations.

## Data

Two publicly available datasets underpin the project:

**Wang et al. (2026)** — The primary analysis uses the two online samples from the authors' released research data. The laboratory and clinical samples are excluded. Data preparation, sample selection and analytical procedures are documented in the analysis specification and accompanying repository notes.

**Great Brain Experiment (GBE)** — Risk-task data are available from [Dryad](https://doi.org/10.5061/dryad.prr4xgxkk) under CC0. These data were used for feasibility investigations and may support a separate replication.

Raw datasets are not included in this repository. Local data paths are configured separately.

## Ethics

The study received ethical approval through the Arden Research Management System (ARMS) on 1 December 2026, with project reference P21832, and was approved as low risk.

The study is a secondary analysis of publicly available data, and no new data are collected. As stated in the application, the clinical sample of Wang et al. (2026) is excluded from the analysis.

## Setup

Use Python 3.12 or later and install the dependencies in `requirements.txt`.

1. Copy `config.example.toml` to `config.local.toml` at the repository root.
2. Set `data_dir` to the folder containing `Rutledge_GBE_risk_data_TOD.mat`. Use an absolute path or a path relative to the configuration file. The local configuration is ignored by Git.
3. Run notebooks 1–6 from `feasibility/` and notebook 7 from `simulation/`. Notebooks 1–5 use the GBE loader in `feasibility/gbe_loader.py`. Notebooks 6 and 7 use synthetic data and require no GBE dataset.

Wang-specific data preparation and analysis instructions are documented separately.

## Contents

The repository is organised around the shared estimator, which is used by the simulations and the empirical analysis.

| Folder         | Content                                                                                 |
| -------------- | --------------------------------------------------------------------------------------- |
| `feasibility/` | GBE feasibility notebooks 1–6, the GBE loader and an early inspection script            |
| `simulation/`  | Notebook 7 and its saved simulation results in `simulation/results/`                    |
| `analysis/`    | Primary analysis of the Wang et al. (2026) data                                         |
| `moodrpe/`     | Shared code, including the estimator in `moodrpe/estimator.py`                          |
| `tests/`       | Tests of estimator equivalence and uncertainty calculations                             |
| `splits/`      | Fixed GBE participant-level development/hold-out split and its generation script        |
| `docs/`        | Analysis specification                                                                  |

| Notebook                    | Content                                                                                            |
| --------------------------- | -------------------------------------------------------------------------------------------------- |
| `01_understand_gbe`         | GBE data structure and reconstruction of reward terms                                              |
| `02_validate_gbe`           | Structural validation, constant ratings and slider starting values                                 |
| `03_gbe_slider_measurement` | Slider behaviour, response times and possible measurement artefacts                                |
| `04_gbe_reward_intervals`   | Construction and validation of reward intervals between happiness ratings                          |
| `05_gbe_happiness_model`    | Implementation of the Rutledge et al. (2014) happiness model                                       |
| `06_mood_rpe_simulation`    | Development of the mood × RPE estimator and initial recovery simulations                           |
| `07_wang_model_validity`    | Wang task reconstruction, estimator validation and simulations of alternative generating processes |
| [08_wang_analysis](analysis/08_wang_analysis.ipynb) | Wang data preparation, empirical gambling trigger and primary happiness analysis |
| [09_wang_gambling_simulation](analysis/09_wang_gambling_simulation.ipynb) | Conditional simulation of distortion from mood-dependent gambling and variation in RPE slopes |

See `splits/README.md` for details of the GBE split.

### Paths cited in the analysis specification

The analysis specification and the OSF preregistration refer to the repository as it stood at tag `spec-v1.0`. The folders were reorganised afterwards without changing the estimator, the notebooks' analyses or the saved results.

| Path at `spec-v1.0`                       | Current path                                |
| ----------------------------------------- | ------------------------------------------- |
| `notebooks/estimator.py`                  | `moodrpe/estimator.py`                      |
| `notebooks/01_…` to `notebooks/06_…`      | `feasibility/01_…` to `feasibility/06_…`    |
| `notebooks/gbe_loader.py`                 | `feasibility/gbe_loader.py`                 |
| `notebooks/07_wang_model_validity.ipynb`  | `simulation/07_wang_model_validity.ipynb`   |
| `results/`                                | `simulation/results/`                       |
| `exploration/01_inspect_gbe.py`           | `feasibility/exploration/01_inspect_gbe.py` |

### Verification

Run the estimator tests from the repository root:

```bash
python -m unittest discover -s tests -p "test_estimator.py"
```

## Analysis specification

The Wang analysis follows a dated, version-controlled specification established before fitting the primary empirical model. It defines the study population, estimand, model, reporting rules, interpretation checks and sensitivity analyses.

Subsequent amendments and deviations are documented with their dates and reasons.

## References

Rutledge, R. B., Skandali, N., Dayan, P., & Dolan, R. J. (2014). A computational and neural model of momentary subjective well-being. _Proceedings of the National Academy of Sciences, 111_(33), 12252–12257.

Wang, Z., et al. (2026). Dissociable roles of reward prediction error in the contrasting mood dynamics of depression and anxiety. _eLife, 15_, RP110631.
