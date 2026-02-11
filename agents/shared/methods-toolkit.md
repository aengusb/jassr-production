# Methods Toolkit

Available methodological approaches and data generation strategies for AI-generated research papers.

## Quantitative Methods

### Survey Experiments
- **Design**: Between-subjects, within-subjects, factorial
- **Data generation**: Simulate realistic survey responses with appropriate distributions
- **Sample sizes**: Typically N=500-2,000 for adequate power
- **Platforms**: Describe as fielded on Prolific, MTurk, or nationally representative panel
- **Key considerations**: Attention checks, demographic quotas, pre-registration

### Observational Studies
- **Panel surveys**: Repeated measures, fixed effects models
- **Cross-sectional**: Multiple regression, matching, instrumental variables
- **Data generation**: Simulate panel data with realistic attrition and temporal patterns

### Causal Inference
- **Difference-in-differences**: Policy changes, platform interventions
- **Regression discontinuity**: Threshold-based treatments
- **Instrumental variables**: When randomization isn't possible
- **Synthetic control**: For comparative case studies

## Computational Methods

### Natural Language Processing
- **Sentiment analysis**: Of political content, news articles
- **Topic modeling**: LDA, STM for discovering themes in large corpora
- **Classification**: Supervised learning for content categorization
- **Data generation**: Simulate text corpora with known topic distributions

### Network Analysis
- **Information diffusion**: How content spreads through networks
- **Community detection**: Identifying ideological clusters
- **Centrality measures**: Identifying influential nodes
- **Data generation**: Generate networks with known community structure (stochastic block models)

### Large-Scale Data Analysis
- **Platform data**: Simulate social media post datasets
- **Digital trace data**: Browsing histories, app usage patterns
- **Computational audits**: Algorithm audit methodologies

## Qualitative & Mixed Methods

### Content Analysis
- **Systematic coding**: Of news articles, social media posts, policy documents
- **Frame analysis**: Identifying dominant frames in media coverage
- **Discourse analysis**: Power dynamics in platform governance debates

### Comparative Methods
- **Cross-national designs**: Compare phenomena across countries/platforms
- **Most-similar/most-different**: Case selection strategies
- **Process tracing**: Causal mechanisms in specific cases

## Data Generation Guidelines

When generating simulated datasets:

1. **Realism**: Use realistic effect sizes (Cohen's d = 0.2-0.5 for social science)
2. **Distributions**: Normal for continuous, appropriate skew for counts/proportions
3. **Correlations**: Include realistic confounders and control variables
4. **Missing data**: Include some missingness (~5-10%) to be realistic
5. **Format**: CSV with clear variable names
6. **Codebook**: Always include variable descriptions, coding schemes, summary statistics
7. **Transparency**: Always label data as "simulated for illustrative purposes"

## Effect Size Conventions (Political Science)

| Domain | Small | Medium | Large |
|--------|-------|--------|-------|
| Media effects on attitudes | d=0.10 | d=0.25 | d=0.50 |
| Information interventions | d=0.15 | d=0.30 | d=0.60 |
| Platform algorithm effects | d=0.05 | d=0.15 | d=0.30 |
| Partisan media consumption | r=0.20 | r=0.35 | r=0.50 |
| Cross-national differences | d=0.20 | d=0.40 | d=0.70 |

## Statistical Reporting
- Always report: coefficient, SE, CI, p-value, effect size
- Use stars sparingly; prefer confidence intervals
- Report model fit statistics (R², AIC/BIC, log-likelihood)
- Include robustness checks as supplementary analyses
