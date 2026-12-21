# Rating Products and Sorting Reviews on Amazon

Calculating a fair product rating and showing the most helpful reviews first.

## Business problem

Two common problems in e-commerce:

1. **Product rating:** a simple average treats a review from three years ago the same as one from last week, although the product, the seller or the shipping may have changed since then.
2. **Review sorting:** misleading reviews at the top of the page hurt sales and customer trust. Reviews should be ordered by how helpful other customers found them. But "9 of 10 people found this helpful" is less certain than "90 of 100".

## Data

Reviews of the product with the most reviews in Amazon's electronics category.

| Column | Description |
|---|---|
| `reviewerName` | Name of the reviewer |
| `overall` | Star rating (1–5) |
| `summary` | Short summary of the review |
| `reviewText` | Text of the review |
| `day_diff` | Days since the review was written |
| `helpful_yes` | Number of people who found the review helpful |
| `total_vote` | Total number of helpfulness votes |

> The dataset is not included in this repository. Save it as `data/amazon_review.csv`.

## Method

**Task 1: time-based weighted average rating.** The reviews are split into five equal-sized groups by their age. Newer groups get larger weights (24%, 22%, 20%, 18% and 16%, from newest to oldest), so the rating reflects the current customer experience more closely. The script compares it with the simple average.

**Task 2: sorting reviews.** Three scores are compared:

| Score | Formula | Problem |
|---|---|---|
| Up–down difference | helpful − not helpful | Favours reviews with many votes, even if many are negative |
| Average | helpful / total votes | 1 of 1 helpful (100%) beats 95 of 100 |
| **Wilson lower bound** | Lower end of the 95% confidence interval for the share of helpful votes | Rewards a high share **and** enough votes |

Reviews are sorted by the **Wilson lower bound**.

## How to run

```bash
pip install -r requirements.txt
python rating_and_sorting.py --data data/amazon_review.csv --top 20
```

## Tech stack

Python, pandas, SciPy
