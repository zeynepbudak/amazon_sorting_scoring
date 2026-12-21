"""
Rating Products and Sorting Reviews
===================================

Task 1  Product rating: compare the simple average rating with a time-based
        weighted average, in which recent reviews count more.
Task 2  Review sorting: rank the reviews by how helpful other customers found
        them, using the Wilson lower bound score.

Usage:
    python rating_and_sorting.py --data data/amazon_review.csv
"""

import argparse
import math

import pandas as pd
from scipy import stats

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)
pd.set_option("display.max_colwidth", 60)


# -----------------------------------------------------------------------------
# Task 1: product rating
# -----------------------------------------------------------------------------
def time_based_weighted_average(df, weights=(24, 22, 20, 18, 16)):
    """Average rating where newer reviews get larger weights.

    The reviews are split into five equal-sized groups by `day_diff`
    (days since the review); the weights (in %) go from the newest to the oldest group.
    """
    assert sum(weights) == 100, "the weights must add up to 100"
    groups = pd.qcut(df["day_diff"], q=len(weights), labels=False, duplicates="drop")
    group_means = df.groupby(groups)["overall"].mean()
    return sum(group_means[g] * w / 100 for g, w in zip(group_means.index, weights))


# -----------------------------------------------------------------------------
# Task 2: review sorting
# -----------------------------------------------------------------------------
def wilson_lower_bound(up, down, confidence=0.95):
    """Lower bound of the Wilson confidence interval for the share of "helpful" votes.

    It rewards a high share of helpful votes, but only when there are enough votes
    to be confident about it: 9 of 10 helpful scores lower than 90 of 100.
    """
    n = up + down
    if n == 0:
        return 0.0
    z = stats.norm.ppf(1 - (1 - confidence) / 2)
    p = up / n
    return (p + z * z / (2 * n) - z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n)) / (1 + z * z / n)


def score_reviews(df):
    df = df.copy()
    df["helpful_no"] = df["total_vote"] - df["helpful_yes"]
    df["score_up_down_diff"] = df["helpful_yes"] - df["helpful_no"]
    df["score_average"] = (df["helpful_yes"] / df["total_vote"]).fillna(0)
    df["wilson_lower_bound"] = [wilson_lower_bound(u, d) for u, d in zip(df["helpful_yes"], df["helpful_no"])]
    return df


def main():
    parser = argparse.ArgumentParser(description="Rating products and sorting reviews")
    parser.add_argument("--data", default="data/amazon_review.csv", help="Path to the input CSV")
    parser.add_argument("--top", type=int, default=20, help="Number of reviews to show")
    args = parser.parse_args()

    df = pd.read_csv(args.data)

    print("Task 1: product rating")
    print(f"  Simple average rating:        {df['overall'].mean():.4f}")
    print(f"  Time-based weighted average:  {time_based_weighted_average(df):.4f}")
    group_means = df.groupby(pd.qcut(df['day_diff'], 5))["overall"].mean().round(3)
    print("  Average rating by review age (days):")
    print(group_means.to_string().replace("\n", "\n    "))

    df = score_reviews(df)
    columns = ["summary", "overall", "helpful_yes", "helpful_no", "score_up_down_diff",
               "score_average", "wilson_lower_bound"]
    print(f"\nTask 2: the {args.top} most helpful reviews (sorted by Wilson lower bound)")
    print(df.sort_values("wilson_lower_bound", ascending=False)[columns].head(args.top).round(4).to_string(index=False))


if __name__ == "__main__":
    main()
