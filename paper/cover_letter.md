<!-- Draft cover letter for Solar Energy (Editorial Manager: https://www.editorialmanager.com/SEJ/). Fill the bracketed
items, check the suggested reviewers (no collaboration in the last three years, not on the Solar Energy editorial
board, institutional e-mail from their latest paper), then paste into the submission system. -->

[Date]

The Editor-in-Chief
*Solar Energy*

Dear Editor,

We submit the manuscript "Which photovoltaic power forecasters stay accurate when the weather changes? A comparison of
deep models, hybrids and a foundation model in regime transitions, with transfer to three plants in China" for
consideration as a Regular Paper in *Solar Energy*.

**Novelty.** New PV forecasting architectures are usually proposed one at a time, tested at one site against
baselines of the authors' choice and compared without a test of significance. We compare 29 forecasters (eight recent
deep models including xLSTM, Mamba and TimeXer, their averages and a static ensemble, five learned combinations, a
network that gates three experts by a predicted risk of a weather-regime change, LightGBM, the zero-shot foundation
model Chronos-2 and two persistence baselines) inside weather-regime transitions, where forecast errors are largest,
under one protocol whose rules were recorded with their dates: model settings were fixed on validation data before the
test split was opened, and the comparison of all forecasters, defined afterwards, is reported as exploratory. A model
confidence set identifies which forecasters can actually be told apart, every two-model hybrid is tested
against both of its components, and the models are applied without retraining to three plants in another climate.

**Why it matters and why *Solar Energy*.** The results qualify claims that are common in the PV forecasting literature.
Inside the transitions of the DKASC test period, the recent deep models, their simple averages and LightGBM could not be
told apart; no hybrid was significantly better than both of its components; and a network that gates the experts by a
predicted risk of a regime change did not beat its strongest component. We trace this to the experts' errors, which were highly correlated and
had the same sign on about three quarters of the transition windows. At three State Grid plants, no DKASC-trained model
beat smart persistence one hour ahead, while the zero-shot Chronos-2 was the most accurate in four of six cases, and
the ranking changed when the mean absolute error was used instead of the RMSE. These findings bear directly on how
solar forecasting methods are developed, evaluated and transferred to new plants, the core readership of *Solar
Energy*, and they report negative results in full rather than only the configurations that worked.

**Significance.** The study offers practitioners a clear recommendation (a well-trained recent model or a simple average
at a site with history; a pretrained or persistence model at a new site) and researchers a reusable evaluation design:
a dated decision log, a day-level paired-seed bootstrap, a single scoring of the test split and a provenance record
for every result. The code and records are available to the editors and reviewers on request.

**Suggested reviewers** (none has collaborated with the authors):
1. [Name, affiliation, country, institutional e-mail] -- e.g. an author of the weather-regime-conditioned evaluation of
   Hathat et al. (Energies, 2026).
2. [Name, affiliation, country, institutional e-mail] -- e.g. an author of the meta-learning forecaster of Sarmas et
   al. (Renewable Energy, 2023).
3. [Name, affiliation, country, institutional e-mail] -- e.g. an author of the foundation-model comparison of Guarino
   et al. (Energy Conversion and Management, 2026).

The manuscript is original, has not been published and is not under consideration elsewhere. All authors approved the
submission. The use of generative AI tools is declared in the manuscript. The authors declare no competing interests.

Sincerely,

Alireza Souri (corresponding author), on behalf of both authors
Department of Computer Engineering, Haliç University, Istanbul, Türkiye
[e-mail]
