# Methods Toolkit

Available methodological approaches and data collection strategies for JASSR research papers. All papers use **real empirical data** — not simulated.

## Data Sources

### Survey Archives (Secondary Data)
- **ANES** (American National Election Studies): Panel and cross-section data on political attitudes, media use, voting behavior
- **CES** (Canadian Election Study): Canadian political behaviour, media consumption, democratic attitudes
- **ESS** (European Social Survey): Cross-national survey covering trust, media, political engagement across 30+ countries
- **World Values Survey (WVS)**: Global values, beliefs, norms — 120+ societies, longitudinal
- **Pew Research Center**: Regular surveys on technology, politics, media trust, demographics
- **Eurobarometer**: EU-wide opinion polling on institutions, media, trust
- **Latinobarómetro / Afrobarometer / Arab Barometer**: Regional survey programs for non-Western contexts
- **CSES** (Comparative Study of Electoral Systems): Election surveys embedded in national studies
- **Reuters Digital News Report**: Annual cross-national survey on news consumption and trust

### Platform & Digital Trace Data
- **Meta Ad Library**: Political advertising data (spend, targeting, creative)
- **Google Ads Transparency Center**: Political ad data across Google properties
- **Meta Content Library** (formerly CrowdTangle): Public page/group content metrics
- **Reddit** (via Pushshift or API): Subreddit posts and comments, community dynamics
- **GDELT** (Global Database of Events, Tone, Language): Real-time news event monitoring
- **MediaCloud**: Open-source media analysis platform, news coverage tracking
- **Internet Archive / Wayback Machine**: Historical web content

### Government & Institutional Data
- **Parliamentary records**: Hansard (Canada/UK), Congressional Record (US), European Parliament
- **Election results**: National electoral commissions, IDEA voter turnout database
- **Regulatory filings**: FCC, CRTC, EU Digital Services Act reports
- **FOIA / ATI responses**: Government transparency records

### Original Data Collection
- **Web scraping**: Systematic collection from public websites (news, platforms, government)
- **API harvesting**: Structured data collection from platform APIs within terms of service
- **Computational audits**: Sock-puppet or algorithm audit methodologies for recommendation systems
- **Crowdsourced annotation**: Using platforms like Prolific, MTurk, or Appen for human coding tasks

## Quantitative Methods

### Survey Analysis
- **Design**: Secondary analysis of existing survey data; original survey fielding where feasible
- **Sample sizes**: Varies by source — nationally representative surveys typically N=1,000-30,000
- **Platforms for original surveys**: Prolific, Lucid, Qualtrics panels
- **Key considerations**: Weighting, stratification, response rates, measurement validity

### Observational Studies
- **Panel surveys**: Repeated measures using ANES/CES panels, fixed effects models
- **Cross-sectional**: Multiple regression, matching, instrumental variables
- **Time series**: GDELT or MediaCloud data for longitudinal media analysis

### Causal Inference
- **Difference-in-differences**: Policy changes, platform interventions (e.g., Twitter algorithmic feed rollout)
- **Regression discontinuity**: Threshold-based treatments (e.g., content moderation thresholds)
- **Instrumental variables**: When randomization isn't possible
- **Synthetic control**: For comparative case studies of platform/policy changes
- **Natural experiments**: Exploit real-world variation (platform shutdowns, policy changes, elections)

## Computational Methods

### Natural Language Processing
- **Sentiment analysis**: Of political content, news articles, parliamentary speeches
- **Topic modeling**: LDA, STM for discovering themes in large corpora (news, Reddit, parliamentary records)
- **Classification**: Supervised learning for content categorization (misinformation, toxicity, framing)
- **Word embeddings**: Tracking semantic change in political language over time

### Network Analysis
- **Information diffusion**: How content spreads through social networks (Reddit, Twitter/X)
- **Community detection**: Identifying ideological clusters in online spaces
- **Centrality measures**: Identifying influential accounts or media outlets
- **Bipartite networks**: Audience overlap between media sources

### Large-Scale Data Analysis
- **Platform data**: Social media posts from Meta Content Library, Reddit archives, GDELT
- **Digital trace data**: Aggregated browsing data (where available), app usage patterns
- **Computational audits**: Algorithm audit methodologies (ad targeting, recommendations)
- **Ad library analysis**: Political advertising patterns from Meta/Google transparency data

## Qualitative & Mixed Methods

### Content Analysis
- **Systematic coding**: Of news articles, social media posts, policy documents
- **Frame analysis**: Identifying dominant frames in media coverage
- **Discourse analysis**: Power dynamics in platform governance debates, parliamentary records

### Comparative Methods
- **Cross-national designs**: Compare phenomena across countries/platforms using ESS, WVS, or Reuters DNR
- **Most-similar/most-different**: Case selection strategies
- **Process tracing**: Causal mechanisms in specific cases (e.g., regulatory responses to platforms)

## Data Collection Guidelines

When collecting and preparing real datasets:

1. **Source documentation**: Cite the exact data source, version, access date, and any subsetting criteria
2. **Reproducibility**: Provide all collection scripts, API queries, and processing code
3. **Ethics**: Only use publicly available data; respect platform terms of service; anonymize individual-level social media data
4. **Format**: CSV with clear variable names (primary), Parquet for large datasets
5. **Codebook**: Always include variable descriptions, coding schemes, summary statistics
6. **Missing data**: Document and explain patterns of missingness
7. **Weighting**: Apply and document survey weights where applicable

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
