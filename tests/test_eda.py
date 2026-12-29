from pathlib import Path
from src.analyze import run_analysis


def test_digital_marketing_eda():
    root = Path(__file__).resolve().parent.parent
    res = run_analysis(root)
    assert res["rows"] == 4000
    assert res["missing_values"] == 0
    assert res["converted_median_dwell_mins"] > res["non_converted_median_dwell_mins"]
    assert res["overall_roas"] > 1.0
    for fname in [
        "summary.json",
        "channel_conversion_roas.csv",
        "campaign_type_conversion.csv",
        "spend_quartile_roas.csv",
        "dm_channel_type_conversion.png",
        "dm_adspend_roas_diminishing.png",
        "dm_engagement_lift.png",
    ]:
        assert (root / "outputs" / fname).exists()
