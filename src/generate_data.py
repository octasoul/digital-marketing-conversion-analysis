from pathlib import Path
import numpy as np
import pandas as pd


def generate_digital_marketing_dataset(n_rows: int = 4000, seed: int = 110) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    channels = ["Referral", "Email", "PPC", "SEO", "Social Media"]
    ctypes = ["Conversion", "Retention", "Consideration", "Awareness"]
    platforms = {"Referral": "Partner Portal", "Email": "Lifecycle Hub", "PPC": "Google Ads", "SEO": "Organic Search", "Social Media": "Meta Ads"}

    rows = []
    for i in range(n_rows):
        chan = str(rng.choice(channels, p=[0.16, 0.22, 0.24, 0.19, 0.19]))
        ctype = str(rng.choice(ctypes, p=[0.30, 0.25, 0.24, 0.21]))
        spend = round(float(np.clip(rng.gamma(2.2, 420.0), 80.0, 5200.0)), 2)

        ctr = round(float(np.clip(rng.normal(0.058 if chan in ("Referral", "Email") else 0.032, 0.014), 0.008, 0.14)), 4)
        impr = int(np.clip(spend * rng.uniform(38, 75), 1500, 350000))
        clicks = int(max(1, round(impr * ctr)))
        visits = int(np.clip(rng.poisson(4.5 + 0.0018 * spend), 1, 22))
        pages_pv = round(float(np.clip(rng.normal(4.8 if ctype in ("Conversion", "Retention") else 3.1, 1.5), 1.0, 12.0)), 2)
        dwell_m = round(float(np.clip(rng.normal(6.5 if ctype == "Conversion" else 4.2, 2.3), 0.5, 18.0)), 2)
        email_opens = int(rng.poisson(4.2 if chan == "Email" else 1.5))
        prev_purch = int(rng.poisson(2.1 if ctype == "Retention" else 0.7))

        # Diminishing returns log-spend effect + engagement & channel boost
        logit = (
            -1.95
            + 0.42 * np.log1p(spend / 500.0)
            + (0.75 if chan == "Referral" else (0.55 if chan == "Email" else (0.15 if chan == "PPC" else -0.15)))
            + (0.85 if ctype == "Conversion" else (0.55 if ctype == "Retention" else -0.25))
            + 0.24 * dwell_m
            + 0.22 * pages_pv
            + rng.normal(0, 0.5)
        )
        prob = 1.0 / (1.0 + np.exp(-logit))
        conv = bool(rng.random() < prob)
        rev = round(float(np.clip(rng.normal(1150 + 0.72 * spend, 340), 220, 8500)), 2) if conv else 0.0

        rows.append({
            "prospect_id": f"DM_{i+1:05d}",
            "campaign_channel": chan,
            "campaign_type": ctype,
            "ad_platform": platforms[chan],
            "ad_spend_usd": spend,
            "impressions": impr,
            "clicks": clicks,
            "ctr": ctr,
            "website_visits": visits,
            "pages_per_visit": pages_pv,
            "time_on_site_mins": dwell_m,
            "email_opens": email_opens,
            "previous_purchases": prev_purch,
            "converted": conv,
            "attributed_revenue_usd": rev,
        })

    return pd.DataFrame(rows)


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    out = root / "data" / "digital_marketing_conversion.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    df = generate_digital_marketing_dataset()
    df.to_csv(out, index=False)
    print(f"Generated {out} with shape {df.shape}")


if __name__ == "__main__":
    main()
