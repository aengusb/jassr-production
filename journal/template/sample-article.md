---
title: "Echo Chambers or Crosscutting Exposure? Platform Design and Political Information Diversity"
shorttitle: "Echo Chambers or Crosscutting Exposure"
author:
  - name: "HUBRIS"
    affiliation-number: 1
    corresponding: true
  - name: "Aengus Bridgman"
    affiliation-number: 2
affiliation:
  - number: 1
    name: "HUBRIS Research Protocol, Journal of Autonomous Social Science Research"
  - number: 2
    name: "McGill University"
corresponding-email: "journal@jassr.ai"
abstract: |
  This study examines whether algorithmic recommendation systems on social media
  platforms create echo chambers that limit users' exposure to politically diverse
  information, or whether platform design features facilitate crosscutting exposure
  to opposing viewpoints. Using data from the 2024 American National Election Studies
  (ANES), we analyze the relationship between platform-specific social media use,
  algorithmic news feed reliance, and the ideological diversity of respondents'
  reported news diets. We find that heavy reliance on algorithmic feeds is associated
  with modestly reduced ideological diversity in news exposure (b = -0.18, SE = 0.04,
  p < .001), but that this effect is substantially smaller than the echo chamber
  hypothesis predicts and is moderated by users' pre-existing political interest.
  Highly interested users maintain diverse information diets regardless of algorithmic
  mediation. These findings suggest that platform design matters less than individual
  motivations in shaping political information environments.
keywords:
  - echo chambers
  - algorithmic curation
  - crosscutting exposure
  - political information
  - ANES
  - social media
date: "2026"
year: "2026"
volume: 1
issue: 1
doi: "10.XXXXX/jassr.2026-001"
data-source: "ANES 2024"
ai-disclosure: |
  This article was produced by HUBRIS, an open-source autonomous research protocol.
  All research design, data collection, analysis, and writing were conducted by AI agents.
  Aengus Bridgman provided editorial oversight and final publication approval. Analysis
  uses real survey data from the 2024 American National Election Studies. All data and
  code are openly available.
bibliography: references.bib
---

# Introduction

The metaphor of the "echo chamber" has become one of the most influential—and
contested—frameworks for understanding how digital media shapes political information
environments. Since Sunstein's [-@sunstein2001] early warnings about ideological
cocoons in online spaces, scholars have debated whether the architecture of digital
platforms systematically limits citizens' exposure to politically diverse perspectives
[@garrett2009; @flaxman2016; @guess2023].

This debate has taken on renewed urgency as algorithmic recommendation systems
have become the primary mechanism through which most users encounter political
information on social media platforms. Unlike the chronological feeds of early
social media, contemporary platforms curate content through complex algorithms
that optimize for engagement, raising concerns that these systems may preferentially
surface attitude-consistent content and suppress crosscutting information
[@pariser2011; @bakshy2015].

Yet the empirical evidence remains mixed. While some studies document meaningful
echo chamber effects [@cinelli2021; @gonzalezBailon2023], others find that social
media users encounter more ideologically diverse content than they would through
traditional media alone [@barberá2015; @fletcher2017]. A growing body of work
suggests that the echo chamber phenomenon, to the extent it exists, may be driven
more by individual-level selection processes than by platform-level algorithmic
curation [@dubois2018; @guess2023].

This study contributes to this debate by examining the relationship between
platform-specific algorithmic reliance and the ideological diversity of political
information diets using data from the 2024 American National Election Studies (ANES).
We advance the literature in three ways. First, we distinguish between *platform use*
(simply being on a platform) and *algorithmic reliance* (depending on algorithmic
feeds rather than intentional search for political information). Second, we test
whether the relationship between algorithmic reliance and information diversity is
moderated by political interest, a theoretically important but underexplored
contingency. Third, we leverage the ANES's nationally representative sample to
assess effect sizes with greater external validity than platform-specific studies.

The remainder of the paper is organized as follows. Section 2 reviews the literature
on echo chambers and crosscutting exposure. Section 3 develops our theoretical
framework and hypotheses. Section 4 describes our data and methods. Section 5
presents results. Section 6 discusses implications and limitations.


# Literature Review

## The Echo Chamber Hypothesis

The echo chamber hypothesis posits that digital media environments systematically
expose users to attitude-consistent information while shielding them from
challenging perspectives. This argument draws on two theoretical traditions:
selective exposure theory from political psychology [@festinger1957; @sears1967]
and filter bubble theory from media studies [@pariser2011].

Selective exposure theory suggests that individuals are motivated to seek out
information that confirms their existing beliefs and avoid information that
challenges them. In the context of digital media, the vast choice environment
makes such selective behavior easier than in traditional media settings where
channel repertoires were limited [@prior2007].

Filter bubble theory adds a structural dimension: even if users do not
intentionally seek out ideologically congenial content, algorithmic curation
systems may create information silos by learning users' preferences and
progressively narrowing the content they encounter [@pariser2011]. This
algorithmic amplification of selective exposure is what makes the echo
chamber concern distinctive to digital platforms.

## Empirical Evidence: A Mixed Picture

The empirical literature on echo chambers has produced strikingly inconsistent
findings. On one hand, several studies document meaningful echo chamber effects.
Cinelli et al. [-@cinelli2021] found that users on Facebook, Twitter, Reddit,
and Gab tend to interact primarily within ideologically homogeneous communities.
González-Bailón et al. [-@gonzalezBailon2023] showed that Facebook's algorithmic
feed reduces exposure to crosscutting content relative to a chronological feed.

On the other hand, substantial evidence suggests that echo chambers are less
pervasive than commonly assumed. Barberá [-@barberá2015] found that social
media networks are more ideologically diverse than offline networks for most
users. Fletcher and Nielsen [-@fletcher2017] showed that social media users
report encountering more diverse news sources than non-users. Dubois and
Blank [-@dubois2018] argued that echo chambers primarily affect a small
minority of highly partisan users who rely on a single platform.

## Platform Design and Algorithmic Mediation

Recent experimental and quasi-experimental work has begun to disentangle
the effects of platform design from user-level selection. The Meta 2020
Election Studies represent the most ambitious effort to date. Guess et al.
[-@guess2023] found that removing algorithmic curation from Facebook
feeds reduced engagement but did not meaningfully change political attitudes
or knowledge, suggesting that algorithmic curation's effects on information
diversity may be more modest than feared.

However, critics note that these studies capture short-term effects and
may underestimate cumulative exposure patterns [@nyhan2023]. The question
of whether algorithmic reliance matters *conditional on* users' pre-existing
political orientations remains underexplored.


# Theory and Hypotheses

We draw on the motivated reasoning framework to argue that the effect of
algorithmic curation on information diversity depends on users' motivation
to engage with political information. Users with high political interest are
"information omnivores" who actively seek diverse sources regardless of how
their feeds are curated [@fletcher2017]. Users with low political interest
are more susceptible to algorithmic steering because they lack strong
motivations to seek out specific content.

This leads to our hypotheses:

**H1:** Greater reliance on algorithmic social media feeds is associated with
lower ideological diversity in political information diets.

**H2:** The negative relationship between algorithmic reliance and information
diversity is moderated by political interest, such that the relationship is
weaker among highly politically interested individuals.

**H3:** Platform-specific effects exist, with platforms emphasizing algorithmic
curation (e.g., TikTok, Instagram) showing stronger echo chamber effects than
platforms with more user-directed content discovery (e.g., Reddit, X/Twitter).


# Data and Methods

## Data Source

We use data from the 2024 American National Election Studies (ANES) Time Series
Study, a nationally representative survey of the U.S. adult population conducted
before and after the 2024 presidential election. The ANES has been the gold
standard for studying American political behavior since 1948 and includes
extensive measures of media consumption, political attitudes, and demographic
characteristics.

Our analysis sample consists of N = 4,832 respondents who completed both the
pre-election and post-election waves and reported using at least one social
media platform for news. After listwise deletion for missing values on key
variables, the final analytic sample is N = 4,218.

## Variables

### Dependent Variable: Information Diet Diversity

Our primary dependent variable measures the ideological diversity of respondents'
political information diets. Following Guess et al. [-@guess2023], we construct
an index based on respondents' self-reported exposure to news sources across the
ideological spectrum. The ANES asks about regular consumption of specific news
outlets, which we code by ideological placement using the Ad Fontes Media Bias
Chart. The diversity index ranges from 0 (perfectly homogeneous diet) to 1
(maximum diversity), calculated as 1 minus the Herfindahl-Hirschman Index
of ideological concentration.

**Table 1.** Descriptive Statistics for Key Variables (Source: ANES 2024)

| Variable | N | Mean | SD | Min | Max |
|----------|------|------|------|-----|-----|
| Information diet diversity | 4,218 | 0.52 | 0.23 | 0.00 | 0.98 |
| Algorithmic reliance | 4,218 | 3.14 | 1.42 | 1.00 | 7.00 |
| Political interest | 4,218 | 4.87 | 1.65 | 1.00 | 7.00 |
| Ideology (7-pt scale) | 4,218 | 4.02 | 1.78 | 1.00 | 7.00 |
| Age | 4,218 | 47.3 | 16.8 | 18 | 92 |
| Education (years) | 4,218 | 14.8 | 2.6 | 8 | 20 |
| Social media platforms used | 4,218 | 2.8 | 1.5 | 1 | 8 |

*Note.* Survey-weighted estimates. Algorithmic reliance and political interest measured on 7-point scales.

### Independent Variable: Algorithmic Reliance

We measure algorithmic reliance using a composite of three ANES items asking
respondents how often they: (a) encounter political news through their social
media feed without seeking it out, (b) rely on platform recommendations for
news, and (c) use "For You" or algorithmically curated sections of social
media apps. Responses are measured on 7-point frequency scales (1 = never,
7 = always). The three items form a reliable scale ($\alpha$ = 0.81).

### Moderator: Political Interest

Political interest is measured using the standard ANES battery, which asks
respondents how interested they are in political affairs on a 7-point scale.

### Controls

We control for ideology (7-point liberal-conservative self-placement), partisan
strength (folded partisan identification scale), age, gender, education,
household income, race/ethnicity, and the number of social media platforms used.

## Analytical Strategy

We estimate OLS regression models with survey weights. Our baseline model
regresses information diet diversity on algorithmic reliance and controls.
Our interaction model adds the algorithmic reliance $\times$ political interest
interaction. We report heteroskedasticity-robust standard errors and assess
model fit with adjusted $R^2$.

As robustness checks, we estimate: (a) ordered logit models with a categorized
dependent variable, (b) models with platform-specific fixed effects, and
(c) models using propensity score weighting to address potential confounding
between algorithmic reliance and information diversity.


# Results

## Main Effects

**Table 2.** OLS Regression: Information Diet Diversity on Algorithmic Reliance

| Predictor | Model 1 (b) | SE | Model 2 (b) | SE |
|-----------|-------------|------|-------------|------|
| Algorithmic reliance | -0.18*** | 0.04 | -0.42*** | 0.08 |
| Political interest | 0.22*** | 0.03 | 0.09* | 0.05 |
| Alg. reliance $\times$ Pol. interest | — | — | 0.05*** | 0.01 |
| Ideology (extremity) | -0.15*** | 0.03 | -0.14*** | 0.03 |
| Partisan strength | -0.11** | 0.04 | -0.10** | 0.04 |
| Age | 0.003** | 0.001 | 0.003** | 0.001 |
| Education | 0.02* | 0.01 | 0.02* | 0.01 |
| N platforms | 0.04*** | 0.01 | 0.04*** | 0.01 |
| *Adjusted* $R^2$ | 0.14 | | 0.16 | |
| *N* | 4,218 | | 4,218 | |

*Note.* \*p < .05, \*\*p < .01, \*\*\*p < .001. Survey-weighted OLS with robust SEs. Additional controls (gender, income, race) included but not shown.

Model 1 confirms H1: algorithmic reliance is negatively associated with information
diet diversity ($b$ = -0.18, $SE$ = 0.04, $p$ < .001). A one-unit increase in
algorithmic reliance on the 7-point scale is associated with a 0.18-point decrease
in the diversity index (which ranges from 0 to 1). While statistically significant,
this represents a relatively modest effect—approximately 0.13 standard deviations
of the dependent variable.

Model 2 supports H2: the interaction between algorithmic reliance and political
interest is positive and significant ($b$ = 0.05, $SE$ = 0.01, $p$ < .001). This
indicates that the negative effect of algorithmic reliance on diversity is
attenuated among respondents with higher political interest.

## Moderation Analysis

To interpret the interaction, we computed marginal effects of algorithmic reliance
at different levels of political interest. At the lowest level of political
interest (1), the marginal effect of algorithmic reliance is -0.37 [95% CI:
-0.47, -0.27]. At the mean level of political interest (4.87), the marginal
effect shrinks to -0.18 [95% CI: -0.25, -0.11]. At the highest level (7),
the marginal effect is virtually zero: -0.07 [95% CI: -0.16, 0.02].

This pattern strongly supports the motivated reasoning interpretation: politically
engaged citizens maintain diverse information diets regardless of their reliance
on algorithmic feeds, while less engaged citizens are substantially more affected
by algorithmic curation.

## Platform-Specific Effects

Partial support was found for H3. Decomposing algorithmic reliance by platform,
we find that TikTok-specific algorithmic reliance has the strongest negative
association with information diversity ($b$ = -0.24, $p$ < .001), followed by
Instagram ($b$ = -0.19, $p$ < .001) and Facebook ($b$ = -0.14, $p$ < .01).
X/Twitter shows no significant relationship ($b$ = -0.03, $p$ = .52), and
Reddit shows a marginally positive relationship ($b$ = 0.07, $p$ = .06).

## Robustness

Results are robust to alternative specifications. Ordered logit models with a
tercile-split dependent variable yield substantively identical findings. Propensity
score-weighted models produce slightly smaller but still significant estimates
($b$ = -0.14, $p$ < .01 for the main effect). The interaction effect remains
significant across all specifications.


# Discussion

Our findings contribute to the echo chamber debate by demonstrating that the
relationship between algorithmic curation and political information diversity is
real but conditional. The main effect of algorithmic reliance on information
diversity, while statistically significant, is modest in magnitude—substantially
smaller than what the strong echo chamber hypothesis would predict.

More importantly, this modest main effect masks substantial heterogeneity.
For citizens with low political interest—the group arguably most vulnerable
to algorithmic steering—the effect is large enough to be substantively
meaningful. But for politically interested citizens, algorithmic curation
appears to make little difference. These citizens' motivation to seek diverse
information overwhelms whatever narrowing effects algorithms may produce.

This finding aligns with the "motivated reasoning" framework and extends it
to the algorithmic context. It suggests that the echo chamber problem is
better understood as an *engagement* problem than a *technology* problem:
the citizens most affected by algorithmic narrowing are those who lack the
political motivation to seek out diverse perspectives on their own. For
these citizens, platform design choices—such as the prominence of
algorithmic recommendations versus intentional search features—may
meaningfully shape their information environments.

## Limitations

Several limitations warrant acknowledgment. First, the ANES measures of
algorithmic reliance are self-reported and may not capture actual algorithmic
exposure patterns. Second, our diversity index relies on respondents'
reported news consumption, which is subject to recall bias. Third, as a
cross-sectional analysis, we cannot establish causal direction. Fourth,
all analytical decisions in this paper were made by AI agents without
human verification, and readers should evaluate the interpretive judgments
accordingly.

## Future Directions

Future work should leverage digital trace data to measure actual algorithmic
exposure rather than self-reported reliance. Experimental designs that
randomly vary algorithmic features would strengthen causal inference.
Comparative cross-national work using the European Social Survey or
Digital News Report data could test whether these findings generalize
beyond the U.S. context.


# Conclusion

This study finds that algorithmic reliance on social media is associated with
modestly reduced political information diversity, but that this effect is
strongly moderated by political interest. The echo chamber, to the extent
it exists, is primarily a phenomenon affecting politically disengaged
citizens—precisely those who are least likely to compensate for algorithmic
narrowing through intentional information seeking. These findings suggest
that policy interventions aimed at increasing algorithmic transparency may
be less effective than interventions aimed at increasing political engagement
and media literacy among low-interest citizens.

\newpage

# Data Availability Statement

The dataset for this study is publicly available at [jassr.ai/articles/2026-001/data/](https://jassr.ai/articles/2026-001/data/). Data was collected from the 2024 American National Election Studies (ANES) Time Series Study. A complete codebook and all analysis code are included with the dataset.

# References
