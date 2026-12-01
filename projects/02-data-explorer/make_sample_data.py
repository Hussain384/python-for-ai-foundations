"""Generate sample_data/customers.csv: a small, deliberately messy customer dataset.

Run once (the result is committed):  python make_sample_data.py
Problems planted on purpose: missing values, placeholder text ("N/A", "?"),
inconsistent text (" usa", "UK "), a numeric column with text in it,
extreme outliers (age 150, spend 2500), and duplicate rows.
"""

from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
n = 80

plan = rng.choice(["free", "pro", "enterprise"], size=n, p=[0.5, 0.35, 0.15])
base_spend = pd.Series(plan).map({"free": 0.0, "pro": 29.0, "enterprise": 199.0}).to_numpy()
spend = (base_spend + rng.normal(0, 4, n)).clip(0).round(2)
tickets = rng.poisson(1 + (plan == "free") * 2)
churn_probability = (0.08 + 0.08 * tickets).clip(0, 0.9)
churned = np.where(rng.random(n) < churn_probability, "yes", "no")

df = pd.DataFrame(
    {
        "customer_id": [f"C{1000 + i}" for i in range(n)],
        "age": rng.normal(38, 11, n).clip(18, 75).round().astype(int),
        "country": rng.choice(["USA", "UK", "Germany", "India", "Brazil"], size=n),
        "plan": plan,
        "monthly_spend": spend,
        "support_tickets": tickets,
        "signup_date": (
            pd.Timestamp("2023-01-01") + pd.to_timedelta(rng.integers(0, 700, n), unit="D")
        ).strftime("%Y-%m-%d"),
        "churned": churned,
    }
)

# --- plant the problems ------------------------------------------------------
df["age"] = df["age"].astype(object)
df["monthly_spend"] = df["monthly_spend"].astype(object)
df.loc[10, "age"] = 150  # outlier
df.loc[[4, 21, 47], "age"] = np.nan  # missing
df.loc[[13, 58], "age"] = "N/A"  # placeholder text in a numeric column
df.loc[3, "monthly_spend"] = 2500.0  # outlier (data-entry error)
df.loc[[7, 22, 50, 61, 70], "monthly_spend"] = np.nan
df.loc[30, "monthly_spend"] = "?"
df.loc[[2, 15, 33], "country"] = [" usa", "UK ", "germany"]  # inconsistent text
df.loc[[5, 40], "country"] = [np.nan, "N/A"]
df.loc[[9, 44, 66], "churned"] = np.nan
df = pd.concat([df, df.iloc[[0, 1, 2, 3]]], ignore_index=True)  # 4 duplicate rows

output = Path(__file__).resolve().parent / "sample_data" / "customers.csv"
output.parent.mkdir(exist_ok=True)
df.to_csv(output, index=False)
print(f"wrote {len(df)} rows to {output}")
