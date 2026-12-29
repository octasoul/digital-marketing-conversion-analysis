# Digital Marketing Conversion Analysis

> **The Manhattan Project · Data Science & EDA Portfolio — EDA Project 10**

Multi-channel attribution & prospect funnel EDA on **4,000 digital campaign touchpoints**, benchmarking conversion rate and `ROAS` by channel/objective, diminishing returns across ad-spend quartiles, and session engagement thresholds.

## Verified Key Findings & Metrics

| Metric | Value |
|---|---|
| Rows | `4000` |
| Columns | `15` |
| Missing Values | `0` |
| Overall Conversion Rate Pct | `68.0` |
| Best Channel | `Referral` |
| Best Channel Conversion Pct | `77.21` |
| Best Campaign Type | `Conversion` |
| Best Type Conversion Pct | `87.07` |
| Overall Roas | `1.34` |
| Converted Median Dwell Mins | `5.29` |
| Non Converted Median Dwell Mins | `3.75` |
| Channel Chi2 P | `1.07e-15` |
| Dwell Mannwhitney P | `1.34e-66` |

## Visualizations

![Dm Channel Type Conversion](outputs/dm_channel_type_conversion.png)

![Dm Adspend Roas Diminishing](outputs/dm_adspend_roas_diminishing.png)

![Dm Engagement Lift](outputs/dm_engagement_lift.png)

## Project Structure

```text
├── data/digital_marketing_conversion.csv
├── notebooks/digital_marketing_conversion_eda.ipynb
├── outputs/
│   ├── campaign_type_conversion.csv
│   ├── channel_conversion_roas.csv
│   ├── dm_adspend_roas_diminishing.png
│   ├── dm_channel_type_conversion.png
│   ├── dm_engagement_lift.png
│   ├── spend_quartile_roas.csv
│   └── summary.json
├── src/
│   ├── __init__.py
│   ├── generate_data.py
│   └── analyze.py
├── tests/test_eda.py
├── requirements.txt
└── README.md
```

## Quickstart

```bash
pip install -r requirements.txt
python -m src.generate_data
python -m src.analyze
python -m pytest -v
```
