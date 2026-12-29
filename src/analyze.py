import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats


def run_analysis(project_root: Path | None = None) -> dict:
    root = Path(project_root) if project_root else Path(__file__).resolve().parent.parent
    out_dir = root / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(root / "data" / "digital_marketing_conversion.csv")
    df["spend_quartile"] = pd.qcut(df["ad_spend_usd"], 4, labels=["Q1 (Lowest)", "Q2", "Q3", "Q4 (Highest)"])

    chan_summary = (
        df.groupby("campaign_channel")
        .agg(
            prospects=("prospect_id", "count"),
            conversion_rate_pct=("converted", lambda s: s.mean() * 100),
            total_spend_usd=("ad_spend_usd", "sum"),
            total_revenue_usd=("attributed_revenue_usd", "sum"),
            avg_ctr_pct=("ctr", lambda s: s.mean() * 100),
        )
        .round(2)
    )
    chan_summary["roas"] = (chan_summary["total_revenue_usd"] / chan_summary["total_spend_usd"]).round(2)
    chan_summary = chan_summary.sort_values("conversion_rate_pct", ascending=False)
    chan_summary.to_csv(out_dir / "channel_conversion_roas.csv")

    type_summary = (
        df.groupby("campaign_type")
        .agg(prospects=("prospect_id", "count"), conversion_rate_pct=("converted", lambda s: s.mean() * 100), avg_dwell_mins=("time_on_site_mins", "mean"))
        .round(2)
        .sort_values("conversion_rate_pct", ascending=False)
    )
    type_summary.to_csv(out_dir / "campaign_type_conversion.csv")

    spend_q = (
        df.groupby("spend_quartile", observed=False)
        .agg(
            prospects=("prospect_id", "count"),
            conversion_rate_pct=("converted", lambda s: s.mean() * 100),
            avg_spend_usd=("ad_spend_usd", "mean"),
            total_spend=("ad_spend_usd", "sum"),
            total_rev=("attributed_revenue_usd", "sum"),
        )
        .round(2)
    )
    spend_q["roas"] = (spend_q["total_rev"] / spend_q["total_spend"]).round(2)
    spend_q.to_csv(out_dir / "spend_quartile_roas.csv")

    _, chan_p, _, _ = stats.chi2_contingency(pd.crosstab(df["campaign_channel"], df["converted"]))
    dwell_conv = df.loc[df["converted"], "time_on_site_mins"]
    dwell_non = df.loc[~df["converted"], "time_on_site_mins"]
    _, dwell_p = stats.mannwhitneyu(dwell_conv, dwell_non, alternative="greater")

    sns.set_theme(style="whitegrid", context="notebook")

    # Chart 1: Channel & Campaign Type conversion
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
    cs = chan_summary.reset_index()
    sns.barplot(data=cs, x="campaign_channel", y="conversion_rate_pct", hue="campaign_channel", palette="Blues_r", legend=False, ax=axes[0])
    for idx, val in enumerate(cs["conversion_rate_pct"]):
        axes[0].text(idx, val + 1.0, f"{val:.1f}%", ha="center", fontweight="bold")
    axes[0].set_ylim(0, cs["conversion_rate_pct"].max() + 10)
    axes[0].set_title(f"Conversion Rate by Channel (χ² p = {chan_p:.2e})", fontweight="bold")
    axes[0].set_xlabel("")
    axes[0].set_ylabel("Conversion Rate (%)")

    ts = type_summary.reset_index()
    sns.barplot(data=ts, x="campaign_type", y="conversion_rate_pct", hue="campaign_type", palette="crest", legend=False, ax=axes[1])
    for idx, val in enumerate(ts["conversion_rate_pct"]):
        axes[1].text(idx, val + 1.0, f"{val:.1f}%", ha="center", fontweight="bold")
    axes[1].set_ylim(0, ts["conversion_rate_pct"].max() + 10)
    axes[1].set_title("Conversion Rate by Campaign Objective", fontweight="bold")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("Conversion Rate (%)")
    plt.tight_layout()
    fig.savefig(out_dir / "dm_channel_type_conversion.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # Chart 2: AdSpend quartiles ROAS & diminishing conversion returns
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.0))
    sq = spend_q.reset_index()
    sns.barplot(data=sq, x="spend_quartile", y="conversion_rate_pct", hue="spend_quartile", palette="Purples", legend=False, ax=axes[0])
    for idx, val in enumerate(sq["conversion_rate_pct"]):
        axes[0].text(idx, val + 1.0, f"{val:.1f}%", ha="center", fontweight="bold")
    axes[0].set_ylim(0, sq["conversion_rate_pct"].max() + 10)
    axes[0].set_title("Conversion Curve Across Ad Spend Quartiles", fontweight="bold")
    axes[0].set_xlabel("Ad Spend Quartile")
    axes[0].set_ylabel("Conversion Rate (%)")

    sns.barplot(data=cs, x="campaign_channel", y="roas", hue="campaign_channel", palette="Greens_r", legend=False, ax=axes[1])
    for idx, val in enumerate(cs["roas"]):
        axes[1].text(idx, val + 0.04, f"{val:.2f}×", ha="center", fontweight="bold")
    axes[1].set_ylim(0, cs["roas"].max() + 0.45)
    axes[1].set_title("Return on Ad Spend (ROAS) by Channel", fontweight="bold")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("ROAS (Revenue / Spend)")
    plt.tight_layout()
    fig.savefig(out_dir / "dm_adspend_roas_diminishing.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # Chart 3: Engagement separation (Time on Site & Pages/Visit)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.0))
    plot_df = df.assign(outcome=df["converted"].map({False: "Not Converted", True: "Converted"}))
    sns.boxplot(data=plot_df, x="outcome", y="time_on_site_mins", hue="outcome", palette=["#94A3B8", "#0D9488"], legend=False, ax=axes[0])
    axes[0].set_title(f"Time on Site Separation (p = {dwell_p:.2e})", fontweight="bold")
    axes[0].set_xlabel("")
    axes[0].set_ylabel("Time on Site (Minutes)")

    sns.boxplot(data=plot_df, x="outcome", y="pages_per_visit", hue="outcome", palette=["#94A3B8", "#2563EB"], legend=False, ax=axes[1])
    axes[1].set_title("Pages per Visit: Non-Converters vs. Converters", fontweight="bold")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("Pages per Visit")
    plt.tight_layout()
    fig.savefig(out_dir / "dm_engagement_lift.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    summary = {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1] - 1),
        "missing_values": int(df.isna().sum().sum()),
        "overall_conversion_rate_pct": round(float(df["converted"].mean() * 100), 2),
        "best_channel": str(chan_summary.index[0]),
        "best_channel_conversion_pct": float(chan_summary["conversion_rate_pct"].iloc[0]),
        "best_campaign_type": str(type_summary.index[0]),
        "best_type_conversion_pct": float(type_summary["conversion_rate_pct"].iloc[0]),
        "overall_roas": round(float(df["attributed_revenue_usd"].sum() / df["ad_spend_usd"].sum()), 2),
        "converted_median_dwell_mins": round(float(dwell_conv.median()), 2),
        "non_converted_median_dwell_mins": round(float(dwell_non.median()), 2),
        "channel_chi2_p": float(chan_p),
        "dwell_mannwhitney_p": float(dwell_p),
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    print(json.dumps(run_analysis(), indent=2))
