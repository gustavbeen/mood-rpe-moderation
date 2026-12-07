# Analysis Specification

**Study:** Does Prior Mood Moderate the Association Between Reward Prediction Errors and Momentary Happiness? A Within-Person Secondary Analysis

**Version:** 1.0, 6 December 2026. This version is fixed before any model is fitted to the Wang data; later changes are recorded as dated amendments (§11). **Prior data access:** the released Wang materials were inspected for task structure on 27 November 2026. On 2 December 2026 the released files were checked for structure and completeness, and descriptive statistics of prior ratings were computed to calibrate the scale benchmark (§5, §6). The calibrated benchmark was completed in notebook 7 §3 on 3 December 2026. No model relating RPEs to later happiness has been fitted to the Wang data.

**Basis:** feasibility notebooks 4–6 (Great Brain Experiment) and simulation notebook 7 (Wang task structure).

**Ethical approval:** Arden University, 1 December 2026 (ARMS P21832).

**Code:** https://github.com/gustavbeen/mood-rpe-moderation (shared estimator `notebooks/estimator.py`, tests in `tests/`).

## 1. Question and estimand

The study asks whether prior mood moderates the association between subsequent reward prediction errors (RPEs) and later momentary happiness, within persons. The primary estimand is θ<sub>W</sub>: the change in the association between interval RPEs and the next happiness rating for each rating point by which prior happiness lies above or below the participant’s own mean. θ<sub>W</sub> describes moderation on the reported 0–100 scale. It is not interpreted as direct evidence that an underlying psychological sensitivity changes with mood (notebook 7 §3, §6).

**Hypothesis** (non-directional, as in the ethics application): the association between RPEs and subsequent momentary happiness is not constant within individuals but varies with preceding mood, that is, θ<sub>W</sub> ≠ 0.

## 2. Data and sample

The primary data are the two online samples of Wang et al. (2026; online dataset 1, n = 747; online dataset 2, n = 235), from the released repository (commit ae950873, MIT licence): trial-level data in `health_data.mat` and participant-level variables in a minimised file derived from `all_4_datasets.xlsx` (clinical rows and questionnaire data removed). The samples are pooled for the primary estimate; θ<sub>W</sub> is also reported for each sample as a descriptive consistency check. The laboratory sample and the clinical sample are not used.

The released samples already reflect Wang et al.’s own exclusions (2026, p. 13: failed questionnaire attention items, any failed catch trial, and decision times under 200 ms on more than 10% of trials): they contain exactly the analysed samples (44, 747, and 235 of 59, 1,087, and 343 recruited; pp. 12–13). Reaction times are not released, so these criteria cannot be re-applied, and they are reported from the published counts.

Two exclusion rules are then applied to participants in the selected samples, in this order. The participant-flow figure shows the number at each step from recruitment to analysis, including Wang et al.’s exclusions and the sample selection.

1.  Incomplete rating sequences: any participant without the initial rating and all 36 in-task ratings at the fixed positions.
2.  Constant raters: participants whose 36 prior ratings have zero within-person SD. They contribute no within-person variation in prior mood. (Structural check, 2 December 2026: none in the release.)

Participants who never or always choose the gamble are retained; those who never gamble contribute no RPE variation and are reported.

## 3. Unit of observation and variables

  - **Ratings.** Happiness ratings are converted to the 0–100 scale if stored as proportions; no z-scoring. The initial rating, made before the first trial (Wang et al., 2026, p. 13) and released as the workbook’s initial-mood column, supplies prior mood for the first interval but is never an outcome. In the online samples it lies on average about 11 points above the first in-task rating (66 against 55); its influence is checked in §8 (item 6).
  - **Intervals.** One row per interval between consecutive ratings: 36 per participant, defined by the fixed regular-trial positions in the released fitting scripts (after regular trials 2, 4, 6, 8, 10, 12, 15, 18, 21, 23, 25, 28, 30, 33, 35, 38, 41, 44, 46, 48, 51, 54, 56, 58, 60, 63, 66, 69, 71, 74, 76, 78, 81, 84, 87, 90).
  - **Reward terms.** Certain rewards (CR), expected values of chosen gambles (EV) and RPEs (gamble outcome minus its EV; zero on certain choices), summed over the regular trials in each interval (Rutledge et al., 2014). The four attention-check trials are absent from the released trial arrays and are not represented; in simulation their omission changed θ<sub>W</sub> by about 0.03% on average and by under 1% in 95% of samples (notebook 7 §2.13).
  - **Prior mood.** H̄<sub>p</sub> is the mean of the participant’s 36 prior ratings (initial rating included, final rating excluded). The within-person component is M<sup>W</sup><sub>p,k</sub> = H<sub>p,k</sub> − H̄<sub>p</sub>; the between-person component is M<sup>B</sup><sub>p</sub> = H̄<sub>p</sub> − H̄, where H̄ is the mean of the person means in the sample being modelled (the pooled online samples for the primary estimate; each sample’s own mean for the per-sample estimates). β<sub>RPE</sub> is therefore the RPE slope at a typical level of mood. The choice of reference changes only β<sub>RPE</sub>: θ<sub>W</sub> and θ<sub>B</sub> are unaffected, because the shift is absorbed by the RPE main effect.

## 4. Primary model and estimation

$$
\begin{aligned}
H_{p,k+1} ={}& \alpha_p + \rho M^W_{p,k} \\
&+ \beta_{\mathrm{CR}}CR_{p,k} + \beta_{\mathrm{EV}}EV_{p,k} + \beta_{\mathrm{RPE}}RPE_{p,k} \\
&+ \theta_W M^W_{p,k}RPE_{p,k} + \theta_B M^B_p RPE_{p,k} \\
&+ \tau_k + \varepsilon_{p,k}
\end{aligned}
$$

  - α<sub>p</sub>: participant intercepts, which absorb differences in baseline happiness between participants, including differences in sample-level mean happiness, and with them the between-person main effect of mood. τ<sub>k</sub>: interval-position effects. ρ: carry-over of prior mood (expected to be biased downwards in a short panel with fixed effects; not interpreted; Nickell, 1981). θ<sub>B</sub>: between-person moderation, included as a control and not interpreted as a diagnostic of scale compression.
  - Estimation by OLS after subtracting participant means from the outcome and all predictors, with interaction products formed before demeaning.
  - Standard errors clustered by participant, with the finite-sample correction G/(G − 1) × (n − 1)/(n − K), where K excludes the participant intercepts because they are nested within the clusters (Cameron & Miller, 2015, Section III.B). 95% CIs use the t distribution with G − 1 degrees of freedom.
  - Implemented by the shared estimator verified against notebook 6 and an explicit fixed-effects regression (`tests/test_estimator.py`).

## 5. Reporting the primary estimate

  - θ<sub>W</sub> with its 95% CI, in raw units.
  - **Decision rule.** Inference about the hypothesis rests on the two-sided 95% CI for θ<sub>W</sub>. A CI that excludes zero is evidence that the association between RPEs and later happiness varies with prior mood on the reported scale; a CI that includes zero does not establish that the association is constant. r and its CI describe magnitude and are not a separate test.
  - θ<sub>W</sub> as the percentage change in the RPE slope per within-person SD of prior mood: r = 100 × θ<sub>W</sub> × SD<sub>W</sub> / β<sub>RPE</sub>. The denominator is the RPE slope at the reference mood (M<sup>W</sup> = 0 and M<sup>B</sup> = 0; §3). Thus, r expresses the change relative to the slope at a typical level of mood. SD<sub>W</sub> is the square root of the mean within-person variance of prior ratings across analysed participants, treated as a fixed descriptive constant. The CI for r uses the delta method with the estimated covariance of θ<sub>W</sub> and β<sub>RPE</sub>. If the 95% CI for β<sub>RPE</sub> includes zero, r is not reported and θ<sub>W</sub> is interpreted in raw units only.
  - **Descriptive compression benchmark.** Notebook 7 §3 (at the commit tagged with this specification) simulated constant RPE sensitivity under three assumed bounded mappings from latent happiness to ratings: two smooth mappings (q = 4 and q = 2) and clipping at 0 and 100. Random mood variation was calibrated separately for each location × mapping condition to the observed median within-person SD of prior ratings in each person-mean band (20.0, 15.4 and 12.8 points for means below 40, 40–60 and above 60). Fitting the primary model to mixed samples of 982 participants assigned in the observed band proportions (1,000 replications per mapping) gave mean r of 0.89% (q = 4), 0.20% (q = 2) and 1.47% (clipping), with Monte Carlo standard errors below 0.09 percentage points; single-sample 95% CI half-widths for r were typically 4.2–5.3 points. Under clipping, 10.2% of the 95% CIs excluded zero although underlying sensitivity was constant: these are interactions on the reported scale produced by the mapping. The separate location conditions produced opposing interactions (about +12% to +14% in the low condition and −5% to −14% in the high condition), which largely cancelled when pooled. The simulated samples did not reproduce the observed rating distribution: too few participants fell in the middle band (49–54% against 60%), rating variability in the low band was below target, the smooth mappings produced too few ratings near the endpoints, and clipping produced far too many exactly at them (4.2% against 0.49%). Matching rating variability alone does not validate these mappings. The results therefore serve as descriptive comparisons, rather than thresholds or upper limits on measurement-induced interactions. The calibration procedure, settings and diagnostics are documented in notebook 7 §3. Uncalibrated values from an earlier version of the notebook (commit 45e8d71) are not used.
  - No negligible-effect threshold. The comparison with the multiplicative form of Eldar and Niv (2015; f = 1.2) is made only in the Discussion, with its mapping to the rating scale stated as an assumption.
  - Interpretation distinguishes the estimated association, what robust findings may suggest, and the limits of those conclusions.

## 6. Descriptive checks (run first, after data preparation)

| Check                                                                 | Purpose                      | Rule                                                                              |
| --------------------------------------------------------------------- | ---------------------------- | --------------------------------------------------------------------------------- |
| Released samples; online samples selected; n at each step             | Sample construction          | Report n in the participant-flow figure.                                          |
| Initial rating plus 36 ratings at the fixed positions                 | Interval construction        | Exclusion 1.                                                                      |
| Within-person SD of prior ratings                                     | Eligibility; reporting units | Exclusion 2 (SD = 0); SD<sub>W</sub> for §5; count of participants below 1 point. |
| Distribution of person mean ratings; n per band (< 40, 40–60, > 60) | Interpreting compression     | Descriptive; bands fixed in advance.                                              |
| Share of prior ratings at, or within 5 points of, 0 and 100           | Scale bounds                 | Descriptive; informs the bounds sensitivity analysis.                             |
| Gambling rate overall and per participant                             | Reward exposure              | Descriptive; participants who never gamble reported.                              |
| Within-person association of prior mood with gambling                 | Conditional step (§9)        | Trigger rule in §9.                                                               |

## 7. Pre-specified interpretation checks

  - **Specificity.** An extended model adds within- and between-person mood interactions with EV and CR. The contrast θ<sub>RPE</sub> − θ<sub>EV</sub> is reported with its CI (from the estimated covariance), alongside the individual interaction estimates. It compares absolute moderation of the RPE and EV associations per rating point of mood. A non-zero contrast can also arise if mood, or the rating scale, changes all reward associations proportionally; a contrast near zero is compatible with equal absolute moderation of the RPE and EV components, as expected under moderation of responses to obtained gamble outcomes. A wide confidence interval may leave both equal and unequal moderation plausible. The extended model is retained as an interpretation check alongside the primary model. θ<sub>RPE</sub> is reported from both models, and their difference is discussed (notebook 7 §4.3).
  - **Scale position.** θ<sub>W</sub> within the three person-mean bands, with n, alongside θ<sub>B</sub>. These estimates describe variation across the rating scale (notebook 7 §3.8–3.10).
  - **Per-sample estimates.** θ<sub>W</sub> for each online sample.

Neither the specificity contrast nor the scale-position estimates identify the underlying psychological process on their own.

## 8. Sensitivity analyses

1.  **Earlier reward history:** decaying sums of certain rewards, chosen EVs and RPEs from all regular trials before the current interval are added to the primary model as three control terms (after Rutledge et al., 2014); the current interval’s reward terms and the mood interactions are unchanged, so θ<sub>W</sub> keeps its meaning. For interval k, whose prior rating follows regular trial s, each history term is Σ<sub>j ≤ s</sub> γ<sup>s − j</sup> X<sub>j</sub>, where X<sub>j</sub> is the reward term on regular trial j, so the last trial before the prior rating has weight 1. Recency is counted in regular trials; the attention-check trials are absent from the released data and are not represented. γ is chosen on a grid from 0.05 to 0.95 in steps of 0.05 by minimising the residual sum of squares of this model without mood interactions in the pooled sample; an optimum at either end of the grid is reported. The chosen γ is then used in the model with the mood interactions.
2.  **Change over the task:** an added interaction of RPE with centred interval position.
3.  **Scale bounds:** excluding intervals whose prior rating is within 5 points of 0 or 100. This does not remove ceiling or floor effects in the later rating; it is a sensitivity analysis, not a correction.
4.  **Logit-scale fit:** all happiness ratings, including the later rating used as the dependent variable and the preceding rating used as the moderator, transformed as logit((H + 0.5)/101); H̄<sub>p</sub>, H̄, M<sup>W</sup>, M<sup>B</sup> and SD<sub>W</sub> are recomputed on the transformed scale and the primary model refitted. Coefficients on the two scales are not compared directly; the comparison is between r values and between the sign and CI-based conclusions. This assumes one particular measurement mapping and is not a correction (Domingue et al., 2024).
5.  **Low-variability raters:** excluding participants with within-person SD of prior ratings below 1 point.
6.  **Initial rating:** the first interval is excluded for every participant, regardless of their pre-task rating, and H̄<sub>p</sub>, H̄, M<sup>W</sup>, M<sup>B</sup> and SD<sub>W</sub> are recomputed from the 35 in-task prior ratings; θ<sub>W</sub>, its CI and its difference from the primary estimate are reported. The pre-task rating was made on a different occasion and lies above the first in-task rating on average, so its comparability with later ratings is uncertain. Its high within-person deviation enters the mood × RPE interaction, which makes the first interval a potential source of influence on θ<sub>W</sub>; whether it has such influence is an empirical question. Because this analysis changes both the observations analysed and the centring, a difference from the primary estimate is read as sensitivity to excluding the pre-task rating and its interval, not as a pure measure of the first interval’s influence.
7.  **Person-specific RPE slopes:** only under the conditional step in §9.

A change in conclusion under any sensitivity analysis is reported, not resolved by choosing between specifications.

## 9. Conditional step: mood-dependent gambling (deferred from notebook 7 §5)

The within-person association between prior mood and gambling choice is estimated as the change in gambling probability per SD<sub>W</sub> of prior mood (linear probability model on choice trials with participant fixed effects and participant-clustered SEs), in either direction. The model also includes trial type (mixed, gain, loss), the offered amounts (certain amount and both gamble outcomes) and interval position, to account for differences in the offers encountered at different moods and for change over the task.

Sequence: (1) after data preparation and before the primary model is fitted, the mood–gambling association is estimated and the trigger evaluated; (2) the primary model is fitted; (3) if the trigger is met, the simulations are run and the distortion judged by the material-distortion rule, which uses the primary CI; (4) if the distortion is material, the model with person-specific RPE slopes is fitted under the conditions below. The conditional procedure is pre-specified, with simulation settings partly informed by the observed data.

  - **Trigger.** If the 95% CI fails to rule out an absolute change of 2.5 percentage points or more (that is, if either CI limit lies at or beyond ±2.5 points), simulations assess whether this dependence, combined with between-person differences in RPE sensitivity, could produce an apparent θ<sub>W</sub>. The threshold is informed by an unreplicated audit simulation (±2.5 points at ±1 SD gave a bias of about 1.7 × 10⁻⁴); it is not independently justified.
  - **Settings.** Informed by the observed association and by compatible evidence on slope variation (Wang et al.’s published β<sub>RPE</sub> spread only after checking comparability of model and scale, allowing for estimation error in that spread).
  - **Material distortion.** A simulated bias in θ<sub>W</sub> of at least half the half-width of the observed 95% CI for θ<sub>W</sub>. If material, a model with person-specific RPE slopes is reported as a sensitivity analysis, provided it materially reduces the simulated distortion with adequate precision.
  - **Non-trigger.** If the trigger is not met, an average within-person association near zero may still conceal individual associations in opposite directions. Between-person variation in RPE slopes also remains possible.

## 10. Great Brain Experiment (conditional replication)

This replication will be specified separately at the go/no-go decision (January 2027), which depends on whether the slider-start problem can be handled. It is outside the scope of this version. The development/hold-out split was fixed on 7 October 2026.

## 11. Changes after dating

Any change after this version is recorded with its date and reason as an amendment in the repository and reported as a deviation in the write-up and on OSF.

## References

Cameron, A. C., & Miller, D. L. (2015). A practitioner’s guide to cluster-robust inference. *Journal of Human Resources, 50*(2), 317–372.

Domingue, B. W., et al. (2024). Ubiquitous bias and false discovery due to model misspecification in analysis of statistical interactions. *Psychological Methods, 29*(6), 1164–1179.

Eldar, E., & Niv, Y. (2015). Interaction between emotional state and learning underlies mood instability. *Nature Communications, 6*, 6149.

Nickell, S. (1981). Biases in dynamic models with fixed effects. *Econometrica, 49*(6), 1417–1426.

Rutledge, R. B., Skandali, N., Dayan, P., & Dolan, R. J. (2014). A computational and neural model of momentary subjective well-being. *PNAS, 111*(33), 12252–12257.

Wang, Z., et al. (2026). Dissociable roles of reward prediction error in the contrasting mood dynamics of depression and anxiety. *eLife, 15*, RP110631.
