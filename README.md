# Bitcoin Market Sentiment vs Trader Performance

This repository analyzes how market sentiment (Fear & Greed Index) relates to trader performance.

## What's included
- `bitcoin_analysis.py` — main analysis script. Run it to generate charts.
- `fear_greed_index.csv`, `historical_data.csv` — input datasets (not committed).
- `outputs/` — folder where the script saves 7 generated charts (ignored by `.gitignore`).

## Requirements
- Python 3.10+
- pandas
- matplotlib
- seaborn

Install requirements:

```bash
pip install pandas matplotlib seaborn
```

## Run

```bash
python bitcoin_analysis.py
```

The script writes PNG charts to the `outputs/` folder.

## Charts

Below are the 7 charts produced by the analysis. If you want them visible on GitHub, either commit a sample image into the repo (remove from `.gitignore`) or upload them to the repository's release/assets.

- **Average PnL by Market Sentiment**

![Average PnL by Market Sentiment](outputs/chart1_avg_pnl_by_sentiment.png)

- **Win Rate (%) by Market Sentiment**

![Win Rate by Market Sentiment](outputs/chart2_win_rate_by_sentiment.png)

- **Number of Trades by Market Sentiment**

![Trade Volume by Sentiment](outputs/chart3_trade_volume_by_sentiment.png)

- **PnL Distribution by Market Sentiment (Boxplot)**

![PnL Distribution Boxplot](outputs/chart4_pnl_distribution_boxplot.png)

- **Long vs Short Performance by Sentiment**

![Long vs Short Performance](outputs/chart5_long_vs_short_sentiment.png)

- **Top 5 Traders: Total PnL by Sentiment**

![Top Traders by Sentiment](outputs/chart6_top_traders_by_sentiment.png)

- **Monthly Trend: Avg PnL vs Market Sentiment**

![Monthly Trend](outputs/chart7_monthly_trend.png)

## Notes
- The `outputs/` folder is included in `.gitignore` by default to avoid committing generated artifacts.
- If you'd like me to include one or more example charts in the repo for display, tell me which ones and I'll add them (or show how to remove them from `.gitignore`).

---

Created by you — run the script to regenerate charts locally.
