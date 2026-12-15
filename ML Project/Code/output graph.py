# -*- coding: utf-8 -*-
"""
Created on Wed Dec  9 20:28:45 2026

@author: jgasbarre
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

results_df = pd.DataFrame(
    {
        "Model": ["Linear Regression", "LassoCV", "SVR (RBF)"],
        "CV_RMSE": [13.883, 13.655, 14.071],
        "CV_MAE": [10.901, 10.734, 10.931],
        "CV_R2": [0.444, 0.463, 0.431],
        "Test_24_25_RMSE": [12.801, 12.936, 25.039],
        "Test_24_25_MAE": [10.214, 10.353, 22.083],
        "Test_24_25_R2": [0.224, 0.207, -1.970],
    }
)

plt.rcParams.update({"font.size": 9})
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.1, 3.0), dpi=300)

x = np.arange(len(results_df))
width = 0.35

# Panel A: RMSE (lower is better)
b1 = ax1.bar(
    x - width / 2,
    results_df["CV_RMSE"],
    width,
    label="5-Fold CV",
    color="#4C72B0",
)
b2 = ax1.bar(
    x + width / 2,
    results_df["Test_24_25_RMSE"],
    width,
    label="2024–2025 Holdout",
    color="#DD8452",
)
ax1.set_title("RMSE (bu/acre)", fontsize=9.5)
ax1.set_xticks(x)
ax1.set_xticklabels(results_df["Model"], rotation=12, ha="right")
ax1.set_ylabel("RMSE (bu/acre)")
ax1.set_ylim(0,28.5)
ax1.grid(axis="y", linestyle="--", alpha=0.35)
ax1.set_axisbelow(True)
ax1.legend(frameon=True, fontsize=8, loc="upper left")

for bars in (b1, b2):
    for bar in bars:
        h = bar.get_height()
        ax1.annotate(
            f"{h:.2f}",
            xy=(bar.get_x() + bar.get_width() / 2, h),
            xytext=(0, 2),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=7,
        )

# Panel B: R^2 (higher is better)
r1 = ax2.bar(
    x - width / 2,
    results_df["CV_R2"],
    width,
    label="5-Fold CV",
    color="#4C72B0",
)
r2 = ax2.bar(
    x + width / 2,
    results_df["Test_24_25_R2"],
    width,
    label="2024–2025 Holdout",
    color="#DD8452",
)
ax2.axhline(0, color="black", linewidth=0.8)
ax2.set_title(r"$R^2$", fontsize=9.5, fontweight="bold")
ax2.set_xticks(x)
ax2.set_xticklabels(results_df["Model"], rotation=12, ha="right")
ax2.set_ylabel(r"$R^2$")
ax2.set_ylim(-2.25, 0.75)
ax2.grid(axis="y", linestyle="--", alpha=0.35)
ax2.set_axisbelow(True)

for bars in (r1, r2):
    for bar in bars:
        h = bar.get_height()
        va = "bottom" if h >= 0 else "top"
        offset = 2 if h >= 0 else -2
        ax2.annotate(
            f"{h:.2f}",
            xy=(bar.get_x() + bar.get_width() / 2, h),
            xytext=(0, offset),
            textcoords="offset points",
            ha="center",
            va=va,
            fontsize=7,
        )

plt.tight_layout()
plt.savefig("fig2_model_comparison.png", dpi=300, bbox_inches="tight")
plt.show()