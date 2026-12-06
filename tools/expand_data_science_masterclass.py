import os
import sys
import tempfile
import time
import re
import html as html_lib

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def atomic_write(filepath, content):
    d = os.path.dirname(os.path.abspath(filepath))
    with tempfile.NamedTemporaryFile('w', dir=d, delete=False, encoding='utf-8', newline='\n') as tf:
        tf.write(content)
        temp_name = tf.name
    for attempt in range(4):
        try:
            os.replace(temp_name, filepath)
            break
        except OSError:
            if attempt == 3:
                raise
            time.sleep(0.1 * (attempt + 1))
    if os.path.exists(temp_name):
        try:
            os.unlink(temp_name)
        except OSError:
            pass


# 55 Concepts across 11 Subsections (3.1.1 to 3.11.5)
DS_SUBSECTIONS = [
    {
        "num": "3.1",
        "title": "Exploratory Data Analysis (EDA), Feature Insights & Data Quality",
        "desc": "Univariate distribution diagnostics (skewness, kurtosis, Q-Q plots, Box-Cox/Yeo-Johnson), parametric & rank correlation metrics, missingness mechanisms (MCAR/MAR/MNAR), robust outlier detection, and high-dimensional PCA/t-SNE/UMAP projections.",
        "concepts": [
            ("3.1.1", "Univariate Distributions: Skewness, Kurtosis, Heavy Tails, Box-Cox/Yeo-Johnson & Q-Q Plots",
             "Quantifying distribution asymmetry and tail weight, variance-stabilizing power transforms (log, Box-Cox, Yeo-Johnson), ECDF curves, and visual normality checks via Quantile-Quantile plots.",
             "https://www.youtube.com/watch?v=okjYjClSjOg", "00:00", "StatQuest with Josh Starmer", "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.probplot.html"),
            ("3.1.2", "Bivariate & Multivariate Correlation: Pearson, Spearman Rank, Kendall Tau & Distance Correlation",
             "Linear covariance vs monotonic rank correlation, Kendall concordance for small/tied samples, detecting non-linear dependence via Distance Correlation & Mutual Information, and spurious correlation traps.",
             "https://www.youtube.com/watch?v=xZ_z8KWkhXE", "00:00", "StatQuest with Josh Starmer", "https://docs.scipy.org/doc/scipy/reference/stats.html#association-correlation-tests"),
            ("3.1.3", "Data Cleaning, Deduplication & Missingness Diagnostics: MCAR/MAR/MNAR & Automated Profiling",
             "Distinguishing Missing Completely at Random (MCAR), Missing at Random (MAR), and Missing Not at Random (MNAR); Little's MCAR test, MICE multiple imputation, record linkage, and ydata-profiling.",
             "https://www.youtube.com/watch?v=XnnA9z7lv4Q", "00:00", "ritvikmath", "https://docs.ydata.ai/"),
            ("3.1.4", "Outlier & Anomaly Detection for Analytics: IQR/MAD Robust Z-Scores, Isolation Forests & LOF",
             "Why mean/std z-scores fail under extreme outliers vs Median Absolute Deviation (MAD) and Tukey IQR fences; multivariate anomaly isolation via Isolation Forests and Local Outlier Factor (LOF).",
             "https://www.youtube.com/watch?v=f-Vdi8D6NNA", "00:00", "Rajistics", "https://scikit-learn.org/stable/modules/outlier_detection.html"),
            ("3.1.5", "High-Dimensional EDA & Structure Discovery: PCA Biplots, Factor Analysis, t-SNE & UMAP Projections",
             "Projecting high-dimensional survey and behavioral tables with PCA variance biplots, latent Exploratory Factor Analysis (EFA), and preserving local/global cluster topology with t-SNE and UMAP.",
             "https://www.youtube.com/watch?v=o_cAOa5fMhE", "00:00", "Deepia", "https://umap-learn.readthedocs.io/en/latest/"),
        ],
    },
    {
        "num": "3.2",
        "title": "Probability Theory, Distributions & Stochastic Processes",
        "desc": "Kolmogorov probability axioms & Simpson's paradox, discrete count processes (Binomial/Poisson/Negative Binomial), continuous lifetime & tail models (Gamma/Beta/Weibull/Pareto), multivariate copulas, and Markov chain steady states.",
        "concepts": [
            ("3.2.1", "Probability Axioms, Conditional Independence, Law of Total Probability & Simpson's Paradox",
             "Sample spaces, inclusion-exclusion, conditioning chains, conditional vs marginal independence, base-rate fallacy traps, and why aggregated cohort trends reverse inside subgroups (Simpson's Paradox).",
             "https://www.youtube.com/watch?v=ikpstE4UwLc", "00:00", "The Probability Lab", "https://numpy.org/doc/stable/reference/random/index.html"),
            ("3.2.2", "Discrete Distributions: Bernoulli, Binomial, Geometric, Negative Binomial & Poisson Arrival Processes",
             "Modeling binary trials, count arrivals per unit interval (Poisson), overdispersed count heterogeneity (Negative Binomial / Gamma-Poisson mixture), and waiting-time trials until first success.",
             "https://www.youtube.com/watch?v=J8jNoF-K8E8", "00:00", "StatQuest with Josh Starmer", "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.poisson.html"),
            ("3.2.3", "Continuous Distributions: Normal, Exponential, Gamma, Beta, Weibull & Power-Law / Pareto Tails",
             "Memoryless Exponential inter-arrival times, Gamma wait times for k events, Beta bounded [0,1] proportions, Weibull hazard rates in reliability engineering, and heavy-tailed Pareto 80/20 phenomena.",
             "https://www.youtube.com/watch?v=BQXnKpP2lrI", "00:00", "CQE Academy", "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.weibull_min.html"),
            ("3.2.4", "Multivariate Distributions, Covariance Matrices, Joint/Marginal/Conditional Densities & Copulas",
             "Multivariate Gaussian geometry, positive-definite covariance matrices, Mahalanobis distance, conditioning & marginalization properties, and Sklar's theorem separating marginals from tail dependence via Copulas.",
             "https://www.youtube.com/watch?v=UVvuwv-ne1I", "00:00", "DataMListic", "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.multivariate_normal.html"),
            ("3.2.5", "Stochastic Processes: Markov Chains, Stationary Distributions, Poisson Processes & Renewal Theory",
             "Discrete/continuous-time Markov transition matrices, irreducibility & ergodicity, solving pi*P = pi steady-state distributions, absorbing states for customer funnels, and non-homogeneous Poisson processes.",
             "https://www.youtube.com/watch?v=i3AkTO9HLXo", "00:00", "Normalized Nerd", "https://quantecon.org/"),
        ],
    },
    {
        "num": "3.3",
        "title": "Sampling Theory, Estimation & Asymptotic Statistics",
        "desc": "Probability & survey sampling designs, Central Limit Theorem & asymptotic convergence, Fisher information & Cramér-Rao efficiency bounds, Maximum Likelihood / EM estimation, and bootstrap/permutation resampling.",
        "concepts": [
            ("3.3.1", "Sampling Designs: Simple Random, Stratified, Cluster, Systematic & Post-Stratification Weighting",
             "Variance reduction via proportional/Neyman stratified sampling, cost-efficient cluster designs with design effects (DEFF), selection/survivorship bias, and inverse propensity raking weights.",
             "https://www.youtube.com/watch?v=9PaR1TsvnJs", "00:00", "Whats Up Dude", "https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedShuffleSplit.html"),
            ("3.3.2", "Sampling Distributions, Central Limit Theorem (CLT), Law of Large Numbers & Standard Errors",
             "Weak vs Strong Law of Large Numbers, Lindeberg-Lévy CLT convergence of sample means, standard error vs sample standard deviation, finite population correction, and heavy-tail CLT failure modes.",
             "https://www.youtube.com/watch?v=YAlJCEDH2uY", "00:00", "StatQuest with Josh Starmer", "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.sem.html"),
            ("3.3.3", "Point Estimation Properties: Unbiasedness, Consistency, Efficiency, Cramér-Rao Bound & Fisher Information",
             "Bias-variance of estimators, asymptotic consistency, sufficient statistics (Neyman-Fisher factorization), Fisher Information curvature, and the Cramér-Rao Lower Bound (CRLB) for minimum-variance unbiased estimators.",
             "https://www.youtube.com/watch?v=VnJy6i10k8Y", "00:00", "DataMListic", "https://docs.scipy.org/doc/scipy/tutorial/stats.html"),
            ("3.3.4", "Maximum Likelihood Estimation (MLE) & Method of Moments (MoM): Score Equations & EM Algorithm",
             "Deriving log-likelihood score functions, Observed vs Expected Fisher Information standard errors, Method of Moments estimators, and Expectation-Maximization (EM) for incomplete/latent data likelihoods.",
             "https://www.youtube.com/watch?v=XepXtl9YKwc", "00:00", "StatQuest with Josh Starmer", "https://www.statsmodels.org/stable/examples/notebooks/generated/generic_mle.html"),
            ("3.3.5", "Resampling Methods: Non-Parametric Bootstrap, Jackknife, Permutation Tests & Confidence Intervals",
             "Empirical bootstrap standard errors & BCa confidence intervals for complex statistics (medians, ratios, quantiles), cluster/block bootstrap for dependent data, and exact/Monte Carlo permutation tests.",
             "https://www.youtube.com/watch?v=Xz0x-8-cgaQ", "00:00", "StatQuest with Josh Starmer", "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html"),
        ],
    },
    {
        "num": "3.4",
        "title": "Inferential Statistics & Parametric/Non-Parametric Hypothesis Testing",
        "desc": "Frequentist null hypothesis significance testing (NHST), parametric t-tests & Cohen's d, multi-group ANOVA & post-hoc corrections, rank/contingency non-parametric tests, and Family-Wise vs False Discovery Rate control.",
        "concepts": [
            ("3.4.1", "Hypothesis Testing Framework: Null/Alternative, p-Values, Type I/II Errors, Power & Confidence Intervals",
             "Exact p-value definition under H0 (and common misinterpretations), alpha/beta trade-offs, statistical vs practical significance, one-sided vs two-sided tests, and frequentist coverage of confidence intervals.",
             "https://www.youtube.com/watch?v=vemZtEM63GY", "00:00", "StatQuest with Josh Starmer", "https://www.statsmodels.org/stable/stats.html#power-and-sample-size-calculations"),
            ("3.4.2", "Parametric Mean Tests: One-Sample, Two-Sample Student's vs Welch's t-Test, Paired t-Test & Cohen's d",
             "Choosing Welch's unequal-variance t-test by default over Student's t-test, Satterthwaite degrees of freedom, paired within-subject difference testing, and standardized effect size reporting (Cohen's d / Hedges' g).",
             "https://www.youtube.com/watch?v=nnBJeb_I-q8", "00:00", "StatQuest with Josh Starmer", "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_ind.html"),
            ("3.4.3", "Variance & Multi-Group Testing: One-Way/Two-Way ANOVA, F-Test, Tukey's HSD & Levene's Test",
             "Partitioning SSB/SSW sum of squares, F-distribution variance ratios, interaction effects in two-way factorial ANOVA, Levene's homoscedasticity check, and Tukey's HSD pairwise post-hoc comparisons.",
             "https://www.youtube.com/watch?v=R7xd624pR1A", "00:00", "StatQuest with Josh Starmer", "https://www.statsmodels.org/stable/anova.html"),
            ("3.4.4", "Non-Parametric Tests: Chi-Square Goodness/Independence, Fisher's Exact, Mann-Whitney U, Wilcoxon & Kruskal-Wallis",
             "Categorical contingency testing (Pearson Chi-Square vs Fisher's Exact for sparse cells), stochastic dominance in Mann-Whitney U, Wilcoxon signed-rank paired test, and Kruskal-Wallis multi-group rank ANOVA.",
             "https://www.youtube.com/watch?v=LcxB56PzylA", "00:00", "numiqo", "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.mannwhitneyu.html"),
            ("3.4.5", "Multiple Hypothesis Testing & FDR Control: Family-Wise Error Rate (Bonferroni/Holm) vs Benjamini-Hochberg",
             "Why running 20 tests at alpha=0.05 produces false positives by chance; controlling FWER via Bonferroni & Holm-Bonferroni vs scaling discovery power via Benjamini-Hochberg False Discovery Rate (FDR) q-values.",
             "https://www.youtube.com/watch?v=K8LQSvtjcEo", "00:00", "StatQuest with Josh Starmer", "https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html"),
        ],
    },
    {
        "num": "3.5",
        "title": "Regression Modeling, Econometrics & Generalized Linear Models",
        "desc": "Gauss-Markov OLS guarantees & heteroscedasticity-robust standard errors, VIF multicollinearity & AIC/BIC selection, exponential-family GLMs, zero-inflated/hurdle count models, and panel Fixed/Random Effects.",
        "concepts": [
            ("3.5.1", "Ordinary Least Squares (OLS) Assumptions: Gauss-Markov Theorem, Residual Diagnostics, Heteroscedasticity & Robust SEs",
             "BLUE optimality under linearity/exogeneity/homoscedasticity, Breusch-Pagan & White heteroscedasticity tests, Cook's distance leverage points, and Huber-White HC0-HC3 sandwich robust standard errors.",
             "https://www.youtube.com/watch?v=19qesernTC4", "00:00", "Dr. Bob Wen", "https://www.statsmodels.org/stable/regression.html"),
            ("3.5.2", "Multicollinearity & Model Selection: VIF, Adjusted R², AIC/BIC, Mallows' Cp & Stepwise Pitfalls",
             "Diagnosing unstable regression coefficients via Variance Inflation Factor (VIF), penalizing complexity with AIC vs BIC, why naive stepwise selection invalidates p-values, and quantile regression for conditional medians.",
             "https://www.youtube.com/watch?v=0SBIXgPVex8", "00:00", "Ben Lambert", "https://www.statsmodels.org/stable/generated/statsmodels.stats.outliers_influence.variance_inflation_factor.html"),
            ("3.5.3", "Generalized Linear Models (GLMs): Exponential Family, Link Functions, Logistic, Poisson & Negative Binomial Regression",
             "Unifying regression across non-Gaussian targets via canonical link functions (logit, log, inverse), Iteratively Reweighted Least Squares (IRLS), deviance goodness-of-fit, exposure offsets, and overdispersion handling.",
             "https://www.youtube.com/watch?v=SqN-qlQOM5A", "00:00", "Simplistics (QuantPsych)", "https://www.statsmodels.org/stable/glm.html"),
            ("3.5.4", "Count, Zero-Inflated & Ordinal Models: Hurdle Models, Zero-Inflated Poisson (ZIP) & Proportional Odds",
             "Separating structural zeros from count generation with Zero-Inflated Poisson/NB and two-stage Hurdle models (e.g., spend conditional on purchase), plus ordered logit/probit models for Likert ratings.",
             "https://www.youtube.com/watch?v=ztNQvAabgtU", "00:00", "TileStats", "https://www.statsmodels.org/stable/discretemod.html"),
            ("3.5.5", "Panel Data & Mixed-Effects Models: Fixed Effects, Random Effects, Hausman Test & Clustered Standard Errors",
             "Controlling unobserved time-invariant entity heterogeneity with Two-Way Fixed Effects (TWFE), Random Effects vs Fixed Effects via Hausman test, hierarchical linear mixed models (LMM), and entity-clustered SEs.",
             "https://www.youtube.com/watch?v=weylnmScboA", "00:00", "Ben Lambert", "https://bashtage.github.io/linearmodels/panel/index.html"),
        ],
    },
    {
        "num": "3.6",
        "title": "Bayesian Statistics, Probabilistic Programming & Decision Theory",
        "desc": "Bayesian updating & credible intervals, analytical conjugate priors, MCMC/HMC/NUTS sampling mechanics, PyMC/Stan convergence diagnostics (R-hat/ESS/LOO), and hierarchical partial pooling & decision loss minimization.",
        "concepts": [
            ("3.6.1", "Bayesian Foundations: Prior, Likelihood, Posterior, Credible Intervals vs Frequentist Confidence Intervals",
             "Interpreting probability as epistemic degree of belief, Highest Density Intervals (HDI) vs frequentist long-run intervals, Bayes Factors for hypothesis comparison, and prior sensitivity checks.",
             "https://www.youtube.com/watch?v=HZGCoVF3YvM", "00:00", "3Blue1Brown", "https://www.pymc.io/projects/docs/en/stable/learn/core_notebooks/pymc_overview.html"),
            ("3.6.2", "Conjugate Priors & Analytical Posteriors: Beta-Binomial, Gamma-Poisson & Normal-Normal Updating",
             "Closed-form sequential Bayesian updating when prior and posterior share the same parametric family, effective prior sample size intuition, and Jeffreys/weakly-informative priors.",
             "https://www.youtube.com/watch?v=QZQvCk-B_7c", "00:00", "DataMListic", "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.beta.html"),
            ("3.6.3", "Markov Chain Monte Carlo (MCMC): Metropolis-Hastings, Gibbs Sampling, HMC & No-U-Turn Sampler (NUTS)",
             "Why high-dimensional posterior integrals require sampling: random-walk Metropolis-Hastings rejection, conditional Gibbs updates, and gradient-guided Hamiltonian Monte Carlo (HMC/NUTS) avoiding random-walk behavior.",
             "https://www.youtube.com/watch?v=yApmR-c_hKU", "00:00", "ritvikmath", "https://mc-stan.org/docs/reference-manual/mcmc.html"),
            ("3.6.4", "Probabilistic Programming & Diagnostics: PyMC/Stan, R-hat Convergence, ESS, Posterior Predictive Checks & WAIC/LOO",
             "Building generative models in PyMC/Stan, auditing chain mixing with Gelman-Rubin R-hat (<1.01), Bulk/Tail Effective Sample Size (ESS), divergent transitions, Posterior Predictive Checks (PPC), and PSIS-LOO model comparison.",
             "https://www.youtube.com/watch?v=1mx4BEYzVHU", "00:00", "Super Data Science", "https://python.arviz.org/en/stable/"),
            ("3.6.5", "Hierarchical Bayesian Models & Empirical Bayes: Partial Pooling, Shrinkage & Bayesian Decision Theory",
             "Borrowing statistical strength across sparse groups (e.g., low-traffic segments or stores) via multilevel partial pooling, James-Stein shrinkage, non-centered parameterization, and minimizing expected posterior business loss.",
             "https://www.youtube.com/watch?v=GUx5sOIAlCg", "00:00", "Very Normal", "https://www.pymc.io/projects/examples/en/latest/"),
        ],
    },
    {
        "num": "3.7",
        "title": "Online Experimentation, A/B Testing & Variance Reduction",
        "desc": "Power & MDE sizing, randomization hashing & Sample Ratio Mismatch (SRM) forensics, CUPED/CUPAC variance reduction, always-valid sequential testing, and Multi-Armed Bandits / network switchback designs.",
        "concepts": [
            ("3.7.1", "A/B Test Design & Sizing: Minimum Detectable Effect (MDE), Statistical Power, Triggering & Novelty Effects",
             "Calculating runtime & sample size from baseline variance and MDE, counterfactual triggering to isolate exposed users, ratio-metric Delta-method variance, and guarding against novelty/primacy bias.",
             "https://www.youtube.com/watch?v=FKPec6RoJOg", "00:00", "Emma Ding", "https://docs.statsig.com/stats-engine/"),
            ("3.7.2", "Randomization Units, Consistent Hashing, Carryover & Sample Ratio Mismatch (SRM) Diagnostics",
             "Deterministic salted MurmurHash/SHA bucketing, choosing user vs session vs geo randomization units, detecting telemetry loss or bot skew with Chi-Square SRM checks (p < 0.001), and A/A validation tests.",
             "https://www.youtube.com/watch?v=CJ9KinpJplg", "00:00", "TLC - Test & Learn Community", "https://docs.statsig.com/stats-engine/methodologies/srm-checks"),
            ("3.7.3", "Variance Reduction Techniques: CUPED (Pre-Experiment Covariates), Stratification & CUPAC",
             "Using pre-experiment user history (Y_pre) to regress out baseline noise (Y_cuped = Y - theta*(Y_pre - E[Y_pre])), achieving 30-50% sample size savings, and ML-predicted control variates (DoorDash CUPAC).",
             "https://www.youtube.com/watch?v=KlPYmPwVpyU", "00:00", "Eppo by Datadog", "https://docs.statsig.com/stats-engine/methodologies/cuped"),
            ("3.7.4", "Sequential Testing & Always-Valid Inference: Peeking Problem, Alpha Spending, mSPRT & Group Sequential Designs",
             "Why continuous daily peeking inflates false positives past 30%; fixing error rates with Pocock/O'Brien-Fleming alpha-spending boundaries and mixture Sequential Probability Ratio Tests (mSPRT) with always-valid p-values.",
             "https://www.youtube.com/watch?v=4rWOx5fOJbg", "00:00", "Uber Engineering", "https://docs.statsig.com/experiments-plus/sequential-testing"),
            ("3.7.5", "Multi-Armed Bandits & Network Interference: Thompson Sampling, UCB, Cluster Randomization & Switchback Tests",
             "Minimizing regret during live campaigns with Thompson Sampling & contextual bandits, plus solving marketplace network spillovers (rideshare/ads) via ego-cluster randomization and time-split Switchback designs.",
             "https://www.youtube.com/watch?v=Zgwfw3bzSmQ", "00:00", "ritvikmath", "https://vowpalwabbit.org/"),
        ],
    },
    {
        "num": "3.8",
        "title": "Causal Inference, Quasi-Experiments & Uplift Modeling",
        "desc": "Rubin potential outcomes & identifiability assumptions, Pearl DAGs & collider bias, propensity score matching & Doubly Robust AIPW, Difference-in-Differences / Synthetic Control / RDD, and Instrumental Variables / Causal Forests.",
        "concepts": [
            ("3.8.1", "Potential Outcomes Framework (Rubin Causal Model): ATE, ATT, SUTVA, Ignorability & Positivity",
             "Fundamental problem of causal inference (missing counterfactuals), Average Treatment Effect (ATE) vs Treated (ATT), Stable Unit Treatment Value Assumption (SUTVA), conditional ignorability, and overlap positivity.",
             "https://www.youtube.com/watch?v=q8x9aetyok0", "00:00", "Brady Neal - Causal Inference", "https://www.pywhy.org/dowhy/v0.11.1/"),
            ("3.8.2", "Structural Causal Models (DAGs): Confounders, Mediators, Colliders & Backdoor/Frontdoor Criteria (Pearl)",
             "Mapping causal graphs with d-separation, blocking backdoor confounding paths, avoiding overcontrol bias on mediators, and why conditioning on a collider induces spurious Berkson's bias.",
             "https://www.youtube.com/watch?v=w8tZrzn7N9w", "00:00", "statsandscience", "https://dagitty.net/"),
            ("3.8.3", "Observational Adjustment: Propensity Score Matching, Inverse Probability Weighting (IPW) & Doubly Robust (AIPW)",
             "Estimating treatment propensity P(T=1|X), caliper matching & standardized mean difference (SMD) balance checks, stabilized IPW weights, and Doubly Robust (AIPW) estimators combining outcome + propensity models.",
             "https://www.youtube.com/watch?v=YQDMlNIQSA8", "00:00", "Brady Neal - Causal Inference", "https://www.pywhy.org/dowhy/v0.11.1/user_guide/causal_tasks/estimating_causal_effects/effect_estimation_with_backdoor/propensity_based_methods.html"),
            ("3.8.4", "Quasi-Experimental Designs: Difference-in-Differences (DiD), Parallel Trends, Synthetic Control & Regression Discontinuity (RDD)",
             "Leveraging natural policy cutoffs: DiD pre-trend validation & staggered adoption (Callaway-Sant'Anna), convex-weighted Synthetic Control donor pools, and Sharp/Fuzzy Regression Discontinuity local linear bandwidths.",
             "https://www.youtube.com/watch?v=KgfPTLqjUEE", "00:00", "Emma Ding", "https://causalpy.readthedocs.io/en/latest/"),
            ("3.8.5", "Instrumental Variables (IV / 2SLS) & Heterogeneous Treatment Effects: CATE, Causal Forests & Uplift Modeling",
             "Isolating Local Average Treatment Effects (LATE) with valid instruments (relevance + exclusion restriction) via Two-Stage Least Squares, Double Machine Learning (DML), and targeting persuadable cohorts via Causal Forests.",
             "https://www.youtube.com/watch?v=4xF_DMbL14w", "00:00", "ModU", "https://econml.azurewebsites.net/"),
        ],
    },
    {
        "num": "3.9",
        "title": "Time Series Analysis, Forecasting & Survival Analytics",
        "desc": "STL decomposition & stationarity testing, state-space ETS & ARIMA/SARIMAX modeling, Prophet/TBATS & hierarchical reconciliation, changepoint/EWMA anomaly detection, and Kaplan-Meier/Cox survival modeling.",
        "concepts": [
            ("3.9.1", "Time Series Decomposition & Stationarity: Trend, Seasonality, STL Decomposition, ACF/PACF & ADF/KPSS Tests",
             "LOESS-based STL decomposition for multi-seasonal series, weak vs strict stationarity, reading ACF/PACF lag signatures, Augmented Dickey-Fuller unit-root tests vs KPSS, and Box-Cox stabilization.",
             "https://www.youtube.com/watch?v=oY-j2Wof51c", "00:00", "ritvikmath", "https://www.statsmodels.org/stable/tsa.html"),
            ("3.9.2", "Classical Forecasting Models: Exponential Smoothing (Holt-Winters ETS), ARIMA, SARIMA & SARIMAX",
             "Error-Trend-Seasonality (ETS) state-space models vs Box-Jenkins AR(p), I(d), MA(q) differencing, seasonal SARIMA(p,d,q)(P,D,Q,s), exogenous regressors (SARIMAX), and Ljung-Box residual white-noise checks.",
             "https://www.youtube.com/watch?v=WjeGUs6mzXg", "00:00", "ritvikmath", "https://www.statsmodels.org/stable/statespace.html"),
            ("3.9.3", "Modern & Hierarchical Forecasting: Meta Prophet, TBATS, Temporal Cross-Validation & Hierarchical Reconciliation",
             "Piecewise growth + Fourier seasonal modeling in Prophet, expanding/sliding-window rolling-origin CV without future leakage, MASE/RMSSE/pinball quantile scoring, and MinT bottom-up/optimal reconciliation.",
             "https://www.youtube.com/watch?v=j0eioK5edqg", "00:00", "Rob Mulla", "https://facebook.github.io/prophet/docs/quick_start.html"),
            ("3.9.4", "Time Series Anomaly Detection & Changepoints: PELT Changepoints, CUSUM, EWMA Control Charts & Residual Z-Scores",
             "Detecting structural mean/variance regime shifts offline via Pruned Exact Linear Time (PELT) in ruptures and monitoring streaming KPI shifts online via CUSUM and Exponentially Weighted Moving Average (EWMA).",
             "https://www.youtube.com/watch?v=F9DvpHK3Kec", "00:00", "NSF Unidata", "https://centre-borelli.github.io/ruptures-docs/"),
            ("3.9.5", "Survival & Reliability Analysis: Censoring, Kaplan-Meier Curves, Log-Rank Test & Cox Proportional Hazards",
             "Handling right-censored & truncated event times without survivorship bias, non-parametric Kaplan-Meier survival curves, Log-Rank group comparisons, and semi-parametric Cox Proportional Hazards covariate modeling.",
             "https://www.youtube.com/watch?v=2qMWQ0NWEbc", "00:00", "Sticky Med", "https://lifelines.readthedocs.io/en/latest/"),
        ],
    },
    {
        "num": "3.10",
        "title": "Product Analytics, Customer Metrics & Operations Research",
        "desc": "North Star & guardrail metric trees, probabilistic BG/NBD + Gamma-Gamma CLV, RFM & market basket association rules, price elasticity & conjoint analysis, and Linear Programming / Monte Carlo / queuing optimization.",
        "concepts": [
            ("3.10.1", "Product Metric Frameworks: North Star Metrics, Guardrail Metrics, Funnel Conversion & Retention Cohorts",
             "Decomposing North Star KPIs into driver metric trees, pairing growth metrics with latency/churn guardrails, drop-off funnel attribution, and N-day vs unbounded retention cohort heatmaps.",
             "https://www.youtube.com/watch?v=Pq1ZH9nMX8Y", "00:00", "U2xAI.Academy", "https://amplitude.com/docs/analytics/charts/funnel-analysis"),
            ("3.10.2", "Customer Lifetime Value (CLV) & Churn Modeling: BG/NBD, Gamma-Gamma Monetary Models & Hazard Rates",
             "Non-contractual buy-till-you-die probability models (Pareto/NBD & BG/NBD) estimating alive probability P(alive) and expected repeat purchases alongside Gamma-Gamma spend estimation and LTV/CAC payback.",
             "https://www.youtube.com/watch?v=486x8ccQThE", "00:00", "Rabbitmetrics", "https://lifetimes.readthedocs.io/en/latest/"),
            ("3.10.3", "RFM Segmentation, Market Basket Analysis (Apriori/FP-Growth) & Recommendation Attribution",
             "Recency-Frequency-Monetary quantile segmentation, frequent itemset mining (Support, Confidence, Lift, Conviction) via Apriori vs FP-Growth, and multi-touch Markov/Shapley marketing attribution.",
             "https://www.youtube.com/watch?v=WIlLZnYUzcw", "00:00", "Median Pulse", "https://rasbt.github.io/mlxtend/user_guide/frequent_patterns/apriori/"),
            ("3.10.4", "Pricing Elasticity, Demand Modeling & Price Optimization: Log-Log Elasticity & Conjoint Analysis",
             "Estimating own-price and cross-price demand elasticity via log-log regressions (handling price endogeneity), choice-based conjoint part-worth utilities, and willingness-to-pay margin maximization.",
             "https://www.youtube.com/watch?v=dAucTNXEzhU", "00:00", "Choice Based Market Insights", "https://www.statsmodels.org/stable/example_formulas.html"),
            ("3.10.5", "Operations Research & Optimization: Linear Programming (Simplex), MILP, Monte Carlo Simulation & Queuing Theory",
             "Formulating objective functions & linear/integer constraints (Simplex, MILP routing/staffing in CVXPY/OR-Tools), risk modeling with correlated Monte Carlo simulations, and M/M/c Little's Law queuing bottlenecks.",
             "https://www.youtube.com/watch?v=h5o1n1QMcmM", "00:00", "StatQuest with Josh Starmer", "https://www.cvxpy.org/"),
        ],
    },
    {
        "num": "3.11",
        "title": "Python/SQL Analytics Stack, Visualization & Decision Storytelling",
        "desc": "Vectorized & lazy tabular engines (Pandas 2.x/Polars/DuckDB), analytical window & sessionization SQL, SciPy/Statsmodels/Pingouin workflows, Grammar of Graphics visualization, and executive decision communication.",
        "concepts": [
            ("3.11.1", "Vectorized Data Manipulation at Scale: Pandas 2.x (PyArrow), Polars LazyFrames & DuckDB In-Process Analytics",
             "Eliminating row-wise Python loops via SIMD vectorization, Copy-on-Write & Arrow-backed Pandas 2.x, Polars query-optimized LazyFrames & expressions, and zero-copy Parquet/Arrow analytics with DuckDB.",
             "https://www.youtube.com/watch?v=QlgFV_av9AE", "00:00", "Analytics Vidhya", "https://docs.pola.rs/"),
            ("3.11.2", "Analytical SQL Mastery: Window Functions (LAG/LEAD/RANK), CTEs, Rollups, Funnel Queries & Sessionization",
             "Partitioned window frames (ROWS vs RANGE BETWEEN), gap-and-island sessionization, rolling retention cohorts, GROUPING SETS / CUBE / ROLLUP aggregations, and funnel conversion queries in modern SQL.",
             "https://www.youtube.com/watch?v=Ww71knvhQ-s", "00:00", "techTFQ", "https://duckdb.org/docs/stable/sql/functions/window_functions"),
            ("3.11.3", "Statistical Computing Libraries: SciPy.stats, Statsmodels Formula API, Pingouin & Scikit-Learn Transformers",
             "Choosing the right Python stats tool: scipy.stats exact tests & distributions, statsmodels R-style Patsy formulas (y ~ C(group)*x), Pingouin tidy ANOVA/effect-size tables, and sklearn PowerTransformer.",
             "https://www.youtube.com/watch?v=Jb9sxlnhZMo", "00:00", "Ryan & Matt Data Science", "https://pingouin-stats.org/"),
            ("3.11.4", "Effective Data Visualization & Grammar of Graphics: Matplotlib, Seaborn, Plotly & Altair/Vega-Lite",
             "Matching visual encodings (position, length, colorblind-safe palettes) to data types, statistical uncertainty ribbons & violin/ridge plots in Seaborn, interactive Plotly dashboards, and declarative Vega-Lite in Altair.",
             "https://www.youtube.com/watch?v=UZDP9IPMqcs", "00:00", "Pivotalstats", "https://seaborn.pydata.org/tutorial.html"),
            ("3.11.5", "Executive Communication & Data Storytelling: Avoiding Misleading Charts, Uncertainty Framing & Decision Memos",
             "Eliminating chartjunk, truncated-axis distortions & dual-axis traps; framing confidence intervals and business sensitivity scenarios for non-technical stakeholders, and writing crisp BLUF decision memos.",
             "https://www.youtube.com/watch?v=8EMW7io4rSI", "00:00", "Talks at Google", "https://altair-viz.github.io/"),
        ],
    },
]

# Verify uniqueness invariants at import/build time
all_cids = [c[0] for sub in DS_SUBSECTIONS for c in sub["concepts"]]
all_vids = [c[3] for sub in DS_SUBSECTIONS for c in sub["concepts"]]
all_docs = [c[6] for sub in DS_SUBSECTIONS for c in sub["concepts"]]
assert len(all_cids) == 55 and len(set(all_cids)) == 55, "Duplicate or missing CIDs!"
assert len(all_vids) == 55 and len(set(all_vids)) == 55, "Duplicate YouTube URLs!"
assert len(all_docs) == 55 and len(set(all_docs)) == 55, "Duplicate Doc URLs!"

DS_RESOURCES_HTML = '''<div class="resources-section">
<div class="head" onclick="this.parentElement.classList.toggle('open')">
<h4>📚 Learn this domain</h4>
<div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
</div>
<div class="resources-body">
<div class="res-grid">
<a class="res-link" href="https://docs.scipy.org/doc/scipy/tutorial/stats.html" rel="noopener" target="_blank"><span class="res-icon">📐</span><span class="res-title">SciPy Statistical Functions Tutorial</span><span class="res-source">SciPy</span></a>
<a class="res-link" href="https://www.statsmodels.org/stable/user-guide.html" rel="noopener" target="_blank"><span class="res-icon">📊</span><span class="res-title">Statsmodels Econometrics &amp; GLM Guide</span><span class="res-source">Statsmodels</span></a>
<a class="res-link" href="https://www.pymc.io/projects/docs/en/stable/" rel="noopener" target="_blank"><span class="res-icon">🎲</span><span class="res-title">PyMC Probabilistic Programming Docs</span><span class="res-source">PyMC</span></a>
<a class="res-link" href="https://docs.statsig.com/stats-engine/" rel="noopener" target="_blank"><span class="res-icon">🧪</span><span class="res-title">Statsig Experimentation Stats Engine</span><span class="res-source">Statsig</span></a>
<a class="res-link" href="https://www.pywhy.org/dowhy/v0.11.1/" rel="noopener" target="_blank"><span class="res-icon">🔗</span><span class="res-title">DoWhy Causal Inference Documentation</span><span class="res-source">PyWhy</span></a>
<a class="res-link" href="https://www.youtube.com/watch?v=ua-CiDNNj30" rel="noopener" target="_blank"><span class="res-icon">🎥</span><span class="res-title">Learn Data Science – Full Course</span><span class="res-source">freeCodeCamp.org</span></a>
</div>
</div>
</div>'''


def render_subsections_html(subsections):
    out = []
    for sub in subsections:
        num = sub["num"]
        title = sub["title"]
        desc = sub["desc"]
        concepts = sub["concepts"]

        out.append('<div class="subsection">')
        out.append('<div class="subsection-head">')
        out.append(f'<span class="subsection-tag">{num}</span>')
        out.append(f'<h3>{html_lib.escape(title)}</h3>')
        out.append(f'<span style="font-size:11px;color:var(--text-faint);">{len(concepts)} concepts</span>')
        out.append('</div>')
        out.append(f'<div class="subsection-desc">{html_lib.escape(desc)}</div>')
        out.append('<ol class="concepts">')

        for cid, cname, cdesc, yurl, ytime, ychan, docurl in concepts:
            norm_name = re.sub(r'[^a-z0-9]+', ' ', cname.lower()).strip()

            start_s = "0"
            m = re.search(r'[?&]t=(\d+)s?', yurl)
            if m:
                start_s = m.group(1)

            out.append(f'<li data-cid="{cid}" data-name="{html_lib.escape(norm_name)}">')
            out.append('<div class="done-check" title="Mark as done"></div>')
            out.append('<div class="bookmark-star" title="Bookmark">☆</div>')
            out.append('<div>')
            out.append(f'<div class="cname">{html_lib.escape(cname)}</div>')
            out.append(f'<div style="font-size:11.5px;color:var(--text-faint);margin-top:2px">{html_lib.escape(cdesc)}</div>')
            out.append('</div>')
            out.append(
                f'<div class="res-links">'
                f'<a class="video" href="{html_lib.escape(yurl)}" data-vtitle="{html_lib.escape(cname)}" '
                f'data-vchannel="{html_lib.escape(ychan)}" data-start="{start_s}" data-vdur="" '
                f'target="_blank" rel="noopener" title="Watch walkthrough: {html_lib.escape(cname)}">🎬YT</a>'
                f'<a href="{html_lib.escape(docurl)}" target="_blank" rel="noopener" title="Official Documentation">🌐Doc</a>'
                f'</div>'
            )
            out.append('</li>')

        out.append('</ol>')
        out.append('</div>')
    return '\n'.join(out)


def build_section_3_inner(include_focus_bar=False):
    focus_bar = ""
    if include_focus_bar:
        focus_bar = '''<div class="domain-focus-bar">
<div class="domain-focus-badge">📊 Track 3 of 4</div>
<div class="domain-focus-title">Data Science &amp; Applied Analytics</div>
<div class="domain-focus-nav">
<button class="domain-focus-btn" onclick="navigateDomain(-1)" title="Previous Track">← Prev Track</button>
<button class="domain-focus-btn" onclick="switchDomain('all')" title="View All Tracks">View All (4)</button>
<button class="domain-focus-btn" onclick="navigateDomain(1)" title="Next Track">Next Track →</button>
<a class="domain-focus-link" href="tech_data_science.html">Open Full Masterclass ↗</a>
</div>
</div>
'''

    banner = '''<div id="data-science"></div>
<div class="section-banner" style="background:linear-gradient(135deg, hsl(20, 82%, 44%), hsl(345, 74%, 38%))">
<div class="num">3</div>
<div class="info">
<div class="label">Track 3 of 4</div>
<h2>3. Data Science &amp; Applied Analytics</h2>
<div class="meta">11 subsections · 55 concepts</div>
</div>
<div class="ppg">
<div class="pct-text" data-pp-text="3">0 / 55</div>
<div class="pp-track"><div class="pp-fill" data-pp-fill="3"></div></div>
</div>
</div>
<div class="section-desc">
<div class="tagline">End-to-end applied data science &amp; statistical rigor: exploratory distribution &amp; missingness diagnostics, probability &amp; Markov processes, sampling &amp; bootstrap estimation, parametric/non-parametric testing &amp; FDR control, OLS/GLM/panel econometrics, Bayesian MCMC/PyMC modeling, online A/B experimentation with CUPED &amp; sequential testing, causal inference (DAGs/DiD/RDD/IV), time series &amp; survival analysis, product CLV/OR optimization, and Polars/DuckDB/SQL visualization &amp; executive storytelling.</div>
<div class="row"><b>Core Focus:</b> Welch vs Student t-test &amp; Benjamini-Hochberg FDR, Gauss-Markov robust SEs &amp; Zero-Inflated/Panel GLMs, PyMC NUTS diagnostics (R-hat/ESS), SRM/CUPED/mSPRT online experiments, Pearl DAG colliders &amp; DiD/Synthetic Control/IV, and STL/SARIMAX/Cox survival models.</div>
<div class="row"><b>Decision Trade-offs:</b> Fixed-horizon vs always-valid sequential A/B tests, Multi-Armed Bandits regret vs causal inference precision, Frequentist confidence intervals vs Bayesian HDI credible intervals, and observational IPW/AIPW vs quasi-experimental RDD/DiD assumptions.</div>
</div>'''

    subs_html = render_subsections_html(DS_SUBSECTIONS)
    return f"{focus_bar}{banner}\n{DS_RESOURCES_HTML}\n{subs_html}\n"


def wire_progress_and_theme(html):
    if "querySelector('[data-pp-text]')" not in html:
        html = re.sub(
            r"(const txt = document\.getElementById\('overall-pct'\);\s*if \(txt\) txt\.textContent = done \+ ' / ' \+ total \+ ' \(' \+ pct \+ '%\)';)",
            r"""\1
    document.querySelectorAll('.section.domain-section').forEach(sec => {
      const items = sec.querySelectorAll('li[data-cid]');
      if (!items.length) return;
      let sDone = 0;
      items.forEach(li => { if (doneSet.has(li.getAttribute('data-cid'))) sDone++; });
      const sPct = Math.round((sDone / items.length) * 100);
      const pTxt = sec.querySelector('[data-pp-text]');
      if (pTxt) pTxt.textContent = sDone + ' / ' + items.length;
      const pFill = sec.querySelector('[data-pp-fill]');
      if (pFill) pFill.style.width = sPct + '%';
    });""",
            html,
            count=1
        )
    if "getElementById('theme-toggle')" not in html:
        html = html.replace(
            "  updateProgress();\n})();",
            """  const themeBtn = document.getElementById('theme-toggle');
  if (themeBtn) themeBtn.addEventListener('click', () => {
    const navBtn = document.querySelector('[data-hub-theme]');
    if (navBtn) { navBtn.click(); return; }
  });

  updateProgress();
})();""",
            1
        )
    return html


def expand_tech_data_science():
    p = os.path.join(ROOT, 'tech_data_science.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Statistics, Bayesian, A/B Testing, Causal Inference &amp; Time Series &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">End-to-end data science &amp; applied analytics: EDA &amp; missingness diagnostics, probability &amp; Markov processes, sampling &amp; bootstrap estimation, hypothesis testing &amp; FDR control, OLS/GLM/panel econometrics, Bayesian MCMC/PyMC modeling, online A/B experimentation (CUPED, SRM, sequential, bandits), causal inference (DAGs, IPW, DiD, RDD, IV), time series &amp; survival analysis, product CLV/OR optimization, and Polars/DuckDB/SQL storytelling.</p>',
        html,
        count=1
    )
    html = re.sub(
        r'<div class="stats">[\s\S]*?</div>\s*(?=<div class="overall-progress">)',
        '''<div class="stats">
    <div class="stat"><div class="n">11</div><div class="l">Subsections</div></div>
    <div class="stat"><div class="n">55</div><div class="l">Concepts</div></div>
    <div class="stat"><div class="n">100%</div><div class="l">Curated</div></div>
    <div class="stat"><div class="n">60+</div><div class="l">Verified Docs &amp; Labs</div></div>
  </div>\n\n  ''',
        html,
        count=1
    )
    html = re.sub(
        r'<span class="pct" id="overall-pct">[^<]+</span>',
        '<span class="pct" id="overall-pct">0 / 55</span>',
        html,
        count=1
    )
    html = re.sub(
        r'placeholder="Search \d+ concepts…"',
        'placeholder="Search 55 concepts…"',
        html,
        count=1
    )

    sec3_match = re.search(r'(<section class="section domain-section"[^>]*id="section-3"[\s\S]*?</section>)', html)
    if not sec3_match:
        raise ValueError("Could not find section-3 in tech_data_science.html")
    sec3_open = re.match(r'<section class="section domain-section"[^>]*>', sec3_match.group(1)).group(0)
    sec3_new = f"{sec3_open}\n{build_section_3_inner(include_focus_bar=False)}</section>"
    html = html.replace(sec3_match.group(1), sec3_new, 1)

    html = wire_progress_and_theme(html)
    atomic_write(p, html)
    print("Saved tech_data_science.html successfully (11 subsections, 55 concepts)!")


def expand_ai_data_hub():
    p = os.path.join(ROOT, 'ai_data.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update card-data-science in Command Deck
    card_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-data-science"[\s\S]*?)(?=<div class="domain-card")',
        html
    )
    if not card_match:
        raise ValueError("Could not find card-data-science in ai_data.html")
    old_card = card_match.group(1)
    new_card = re.sub(
        r'<p class="domain-card-desc">[\s\S]*?</p>',
        '<p class="domain-card-desc">EDA &amp; missingness, probability &amp; sampling, hypothesis testing &amp; FDR, OLS/GLM/panel models, Bayesian PyMC, A/B CUPED &amp; sequential testing, causal DAGs/DiD/IV, time series &amp; survival, CLV/OR &amp; Polars/SQL.</p>',
        old_card,
        count=1
    )
    new_card = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">Bayesian, CUPED, Causal &amp; Time Series</span>
</div>''',
        new_card,
        count=1
    )
    html = html.replace(old_card, new_card, 1)
    print("Updated card-data-science in ai_data.html")

    # 2. Update section-3 inside ai_data.html
    sec3_match = re.search(r'(<section class="section domain-section"[^>]*id="section-3"[\s\S]*?</section>)', html)
    if not sec3_match:
        raise ValueError("Could not find section-3 in ai_data.html")
    sec3_open = re.match(r'<section class="section domain-section"[^>]*>', sec3_match.group(1)).group(0)
    sec3_new = f"{sec3_open}\n{build_section_3_inner(include_focus_bar=True)}</section>"
    html = html.replace(sec3_match.group(1), sec3_new, 1)
    print("Updated section-3 in ai_data.html")

    # 3. Re-derive actual subsection and concept totals across ai_data.html
    total_subs = len(re.findall(r'<div class="subsection">', html))
    total_concepts = len(re.findall(r'<li[^>]*\bdata-cid="', html))
    print(f"Computed ai_data.html totals: {total_subs} subsections, {total_concepts} concepts")

    html = re.sub(
        r'<div class="edition">[^<]*AI &amp; Data Hub[^<]*</div>',
        f'<div class="edition">v4 · AI &amp; Data Hub · 4 Strategic Tracks · {total_subs} Subsections · {total_concepts} Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'(<div class="stat"><div class="n">)\d+(</div><div class="l">Subsections</div></div>)',
        rf'\g<1>{total_subs}\g<2>',
        html
    )
    html = re.sub(
        r'(<div class="stat"><div class="n">)\d+(</div><div class="l">Concepts</div></div>)',
        rf'\g<1>{total_concepts}\g<2>',
        html
    )
    html = re.sub(
        r'(<div class="stat"><div class="n">)\d+\+(</div><div class="l">Resources</div></div>)',
        r'\g<1>150+\g<2>',
        html
    )
    html = re.sub(
        r'<span class="pct" id="overall-pct">[^<]+</span>',
        f'<span class="pct" id="overall-pct">0 / {total_concepts}</span>',
        html
    )
    html = re.sub(
        r'placeholder="Search \d+ AI, ML, Data Science &amp; Data Engineering concepts…"',
        f'placeholder="Search {total_concepts} AI, ML, Data Science &amp; Data Engineering concepts…"',
        html
    )

    html = wire_progress_and_theme(html)
    atomic_write(p, html)
    print("Saved ai_data.html successfully!")


if __name__ == '__main__':
    expand_tech_data_science()
    expand_ai_data_hub()
    print("Finished expanding Data Science & Applied Analytics Masterclass!")
