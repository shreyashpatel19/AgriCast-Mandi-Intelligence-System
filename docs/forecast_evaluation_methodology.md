# Forecast evaluation methodology

## Forecast targets

AgriCast evaluates one-week and four-week-ahead weekly median modal prices. Models predict log price change relative to the latest observed weekly price.

## Models and baseline

- Ridge Regression
- HistGradientBoosting Regressor
- Persistence baseline: the latest observed price is used as the forecast for the target week.

Models are fitted separately for each crop. District is retained as a categorical feature.

## Time-ordered validation

The evaluation uses two historical folds. For each fold, a training observation is eligible only when its target week is strictly earlier than the fold's training cutoff. Test observations are selected from the stated test period. This prevents training labels from reaching into the evaluation period.

A fold is evaluated only when it has at least 80 training examples and 15 test examples for that crop and horizon. Insufficient folds are reported as insufficient rather than silently treated as successful.

## Metrics

- MAE and RMSE are reported in rupees per quintal.
- sMAPE is reported as a percentage.
- Skill versus persistence is `100 * (1 - model MAE / baseline MAE)`. Positive values mean the model has lower MAE than persistence; negative values mean it performs worse.

## Trust rule

A crop/horizon is marked trusted only when the selected model has sufficient test observations in both historical folds and beats the persistence baseline on MAE in both folds. This is a conservative project-specific screening rule, not a guarantee of future accuracy.

## Limitations

Historical backtests are limited by the available time span, reporting frequency, selected districts and crop coverage. Structural changes, missing reports, weather, arrivals, policy changes and quality differences may affect future prices. A model estimate is not a selling recommendation. If a crop fails the trust rule, the dashboard labels its forecast experimental.
