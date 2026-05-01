
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')
# will suppresses annoying warning messages that don't affect results

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, 'outputs')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Setting up seaborn style for all charts
sns.set_theme(style="darkgrid")

# LOADING THE DATA

print("  LOADING DATA...")

fear_greed = pd.read_csv('fear_greed_index.csv')

trader_data = pd.read_csv('historical_data.csv')

print(f"Fear & Greed rows: {len(fear_greed):,}")
print(f"Trader data rows:  {len(trader_data):,}")


#  CLEANING AND PARSING DATES

print("\nCleaning dates...")

# --- Fear & Greed date ---
fear_greed['date'] = pd.to_datetime(fear_greed['date'])
#  CSV stores dates as plain text like "2024-12-02". We need to convert to real date objects

trader_data['date'] = pd.to_datetime(
    trader_data['Timestamp IST'],
    format='%d-%m-%Y %H:%M',
    errors='coerce'
)
#  trader timestamps are in format "02-12-2024 22:50" (day-month-year hour:minute)

trader_data['date_only'] = trader_data['date'].dt.date
#  creates 'date_only' with just the calendar date

fear_greed['date_only'] = fear_greed['date'].dt.date

#  MERGE THE TWO DATASETS

print("Merging datasets...")

merged = pd.merge(
    trader_data,
    fear_greed[['date_only', 'classification', 'value']],
    on='date_only',
    how='inner'
)
# we want to know what the sentiment was ON THE DAY each trade happened

print(f"Merged rows: {len(merged):,}")
print(f"Date range: {merged['date'].min().date()} to {merged['date'].max().date()}")

#  CREATE USEFUL COMPUTED COLUMNS

print("\nCreating helper columns...")

closed_trades = merged[merged['Closed PnL'] != 0].copy()
#  many trade rows have Closed PnL = 0 (trade is still open, not closed yet)


print(f"Total trades: {len(merged):,}")
print(f"Closed trades (PnL ≠ 0): {len(closed_trades):,}")

# Creating a 'profitable' column: True if trade made money
closed_trades['profitable'] = closed_trades['Closed PnL'] > 0


# Group sentiment into 5 buckets based on the numeric value (0-100)
def label_sentiment(val):
    if val >= 75:
        return 'Extreme Greed'
    elif val >= 55:
        return 'Greed'
    elif val >= 45:
        return 'Neutral'
    elif val >= 25:
        return 'Fear'
    else:
        return 'Extreme Fear'

closed_trades['sentiment_level'] = closed_trades['value'].apply(label_sentiment)
# .apply() runs our function on every row in the value column

#  DEFIN SENTIMENT ORDER (for charts)

SENTIMENT_ORDER = ['Extreme Fear', 'Fear', 'Neutral', 'Greed', 'Extreme Greed']

SENTIMENT_COLORS = {
    'Extreme Fear': '#e74c3c',   # red
    'Fear':         '#e67e22',   # orange
    'Neutral':      '#f1c40f',   # yellow
    'Greed':        '#2ecc71',   # light green
    'Extreme Greed':'#27ae60',   # dark green
}

# Now will COMPUTE KEY SUMMARY STATS

print("\nComputing summary statistics...")

# Group by sentiment level and compute: avg PnL, win rate, trade count
sentiment_stats = closed_trades.groupby('sentiment_level').agg(
    avg_pnl   = ('Closed PnL', 'mean'),     # average profit per trade
    win_rate  = ('profitable', 'mean'),     # fraction of winning trades
    trade_count = ('Closed PnL', 'count'), # total number of trades
    total_pnl = ('Closed PnL', 'sum')       # total profit/loss
).reset_index()

# Sorting in logical order Extreme Fear to Extreme Greed
sentiment_stats['sentiment_level'] = pd.Categorical(
    sentiment_stats['sentiment_level'],
    categories=SENTIMENT_ORDER,
    ordered=True
)
sentiment_stats = sentiment_stats.sort_values('sentiment_level')

print("\nSentiment Summary Table:")
print(sentiment_stats.to_string(index=False))

# STEP 7: ANALYSIS 1 — Average PnL per Sentiment

print("\n[1/7] Average PnL per Sentiment...")

fig, ax = plt.subplots(figsize=(10, 6))

colors = [SENTIMENT_COLORS[s] for s in sentiment_stats['sentiment_level']]

bars = ax.bar(
    sentiment_stats['sentiment_level'],
    sentiment_stats['avg_pnl'],
    color=colors,
    edgecolor='white',
    linewidth=1.2
)


# Adding value labels on top of each bar
for bar in bars:
    height = bar.get_height()
    ax.text(
        bar.get_x() + bar.get_width() / 2,  # x position: center of bar
        height + (0.5 if height >= 0 else -2),  # y position: just above/below bar
        f'${height:.1f}',                    # text: dollar amount with 1 decimal
        ha='center', va='bottom', fontsize=11, fontweight='bold'
    )

ax.axhline(y=0, color='white', linewidth=1.2, linestyle='--')

ax.set_title('Average Trade PnL by Market Sentiment', fontsize=15, fontweight='bold', pad=15)
ax.set_xlabel('Market Sentiment', fontsize=12)
ax.set_ylabel('Average Closed PnL (USD)', fontsize=12)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, 'chart1_avg_pnl_by_sentiment.png'), dpi=150, bbox_inches='tight')
plt.close()
print("    Saved: chart1_avg_pnl_by_sentiment.png")

#  ANALYSIS 2 — Win Rate per Sentiment

print("[2/7] Win Rate per Sentiment...")

fig, ax = plt.subplots(figsize=(10, 6))

bars = ax.bar(
    sentiment_stats['sentiment_level'],
    sentiment_stats['win_rate'] * 100,  # convert 0.55 → 55%
    color=colors,
    edgecolor='white',
    linewidth=1.2
)


for bar in bars:
    height = bar.get_height()
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        height + 0.5,
        f'{height:.1f}%',
        ha='center', va='bottom', fontsize=11, fontweight='bold'
    )

# Draw 50% reference line (random chance)
ax.axhline(y=50, color='white', linewidth=1.5, linestyle='--', alpha=0.8, label='50% (break-even)')


ax.set_title('Win Rate (%) by Market Sentiment', fontsize=15, fontweight='bold', pad=15)
ax.set_xlabel('Market Sentiment', fontsize=12)
ax.set_ylabel('Win Rate (%)', fontsize=12)
ax.set_ylim(0, 100)
ax.legend(fontsize=11)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, 'chart2_win_rate_by_sentiment.png'), dpi=150, bbox_inches='tight')
plt.close()
print("    Saved: chart2_win_rate_by_sentiment.png")

# ANALYSIS 3 — Trade Volume (Count) per Sentiment

print("[3/7] Trade Volume per Sentiment...")

fig, ax = plt.subplots(figsize=(10, 6))

bars = ax.bar(
    sentiment_stats['sentiment_level'],
    sentiment_stats['trade_count'],
    color=colors,
    edgecolor='white',
    linewidth=1.2
)

for bar in bars:
    height = bar.get_height()
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        height + 100,
        f'{int(height):,}',
        ha='center', va='bottom', fontsize=11, fontweight='bold'
    )

ax.set_title('Number of Trades by Market Sentiment', fontsize=15, fontweight='bold', pad=15)
ax.set_xlabel('Market Sentiment', fontsize=12)
ax.set_ylabel('Number of Closed Trades', fontsize=12)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, 'chart3_trade_volume_by_sentiment.png'), dpi=150, bbox_inches='tight')
plt.close()
print("    Saved: chart3_trade_volume_by_sentiment.png")

# STEP 10: ANALYSIS 4 — PnL Distribution (Boxplot) per Sentiment

print("[4/7] PnL Distribution Boxplot...")

# Remove extreme outliers for clean visualization (keep middle 98%)
q1 = closed_trades['Closed PnL'].quantile(0.01)
q99 = closed_trades['Closed PnL'].quantile(0.99)


filtered = closed_trades[
    (closed_trades['Closed PnL'] >= q1) &
    (closed_trades['Closed PnL'] <= q99)
]


fig, ax = plt.subplots(figsize=(12, 7))

sns.boxplot(
    data=filtered,
    x='sentiment_level',
    y='Closed PnL',
    order=SENTIMENT_ORDER,
    palette=SENTIMENT_COLORS,
    ax=ax,
    width=0.6
)

ax.axhline(y=0, color='white', linewidth=1.5, linestyle='--', alpha=0.8)
ax.set_title('PnL Distribution by Market Sentiment\n(middle 98% of trades)', fontsize=15, fontweight='bold', pad=15)
ax.set_xlabel('Market Sentiment', fontsize=12)
ax.set_ylabel('Closed PnL (USD)', fontsize=12)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, 'chart4_pnl_distribution_boxplot.png'), dpi=150, bbox_inches='tight')
plt.close()
print("    Saved: chart4_pnl_distribution_boxplot.png")

# STEP 11: ANALYSIS 5 — Long vs Short Performance per Sentiment

print("[5/7] Long vs Short Performance...")

direction_map = {
    'Open Long': 'Long', 'Close Long': 'Long',
    'Open Short': 'Short', 'Close Short': 'Short',
    'Long > Short': 'Short', 'Short > Long': 'Long',
}


long_short = closed_trades[closed_trades['Direction'].isin(direction_map.keys())].copy()
long_short['simple_dir'] = long_short['Direction'].map(direction_map)

# Group by both sentiment and direction
ls_stats = long_short.groupby(['sentiment_level', 'simple_dir'])['Closed PnL'].mean().reset_index()

# Sort by our custom sentiment order
ls_stats['sentiment_level'] = pd.Categorical(ls_stats['sentiment_level'], categories=SENTIMENT_ORDER, ordered=True)
ls_stats = ls_stats.sort_values('sentiment_level')

fig, ax = plt.subplots(figsize=(12, 7))

# Separate Long and Short data
longs = ls_stats[ls_stats['simple_dir'] == 'Long']
shorts = ls_stats[ls_stats['simple_dir'] == 'Short']

x = range(len(SENTIMENT_ORDER))


width = 0.35

bars1 = ax.bar([i - width/2 for i in x], longs['Closed PnL'], width,
               label='Long', color='#2ecc71', edgecolor='white')
bars2 = ax.bar([i + width/2 for i in x], shorts['Closed PnL'], width,
               label='Short', color='#e74c3c', edgecolor='white')


ax.set_xticks(list(x))
ax.set_xticklabels(SENTIMENT_ORDER, fontsize=11)
ax.axhline(y=0, color='white', linewidth=1.5, linestyle='--')
ax.set_title('Average PnL: Long vs Short by Market Sentiment', fontsize=15, fontweight='bold', pad=15)
ax.set_xlabel('Market Sentiment', fontsize=12)
ax.set_ylabel('Average Closed PnL (USD)', fontsize=12)
ax.legend(fontsize=12)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, 'chart5_long_vs_short_sentiment.png'), dpi=150, bbox_inches='tight')
plt.close()
print("    Saved: chart5_long_vs_short_sentiment.png")

# STEP 12: ANALYSIS 6 — Top Traders: Profit by Sentiment

print("[6/7] Top Traders Performance...")

# Find top 5 traders by total profit
top_accounts = (
    closed_trades.groupby('Account')['Closed PnL']
    .sum()
    .nlargest(5)
    .index
    .tolist()
)

top_trader_data = closed_trades[closed_trades['Account'].isin(top_accounts)]

# Shorten wallet addresses for chart labels (0xABCD...WXYZ)
def shorten_address(addr):
    return addr[:6] + '...' + addr[-4:]


top_trader_data = top_trader_data.copy()
top_trader_data['short_account'] = top_trader_data['Account'].apply(shorten_address)


top_stats = top_trader_data.groupby(['short_account', 'sentiment_level'])['Closed PnL'].sum().reset_index()
top_stats['sentiment_level'] = pd.Categorical(top_stats['sentiment_level'], categories=SENTIMENT_ORDER, ordered=True)
top_stats = top_stats.sort_values(['short_account', 'sentiment_level'])

fig, ax = plt.subplots(figsize=(14, 7))

traders = top_stats['short_account'].unique()
n = len(traders)
bar_width = 0.15


sentiment_list = SENTIMENT_ORDER
x = range(len(sentiment_list))

for i, trader in enumerate(traders):
    trader_df = top_stats[top_stats['short_account'] == trader]
    vals = []
    for s in sentiment_list:
        row = trader_df[trader_df['sentiment_level'] == s]
        vals.append(row['Closed PnL'].values[0] if len(row) > 0 else 0)
    
    positions = [xi + i * bar_width - (n * bar_width / 2) for xi in x]
    
    ax.bar(positions, vals, bar_width, label=trader, alpha=0.85, edgecolor='white', linewidth=0.5)

ax.set_xticks(list(x))
ax.set_xticklabels(sentiment_list, fontsize=11)
ax.axhline(y=0, color='white', linewidth=1.2, linestyle='--')
ax.set_title('Top 5 Traders: Total PnL by Market Sentiment', fontsize=15, fontweight='bold', pad=15)
ax.set_xlabel('Market Sentiment', fontsize=12)
ax.set_ylabel('Total Closed PnL (USD)', fontsize=12)
ax.legend(title='Trader', fontsize=9, loc='upper left')
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, 'chart6_top_traders_by_sentiment.png'), dpi=150, bbox_inches='tight')
plt.close()
print("    Saved: chart6_top_traders_by_sentiment.png")

#  ANALYSIS 7 — Monthly Sentiment vs Avg PnL Trend

print("[7/7] Monthly Trend: Sentiment vs PnL...")

closed_trades['year_month'] = closed_trades['date'].dt.to_period('M')

monthly = closed_trades.groupby('year_month').agg(
    avg_pnl = ('Closed PnL', 'mean'),
    avg_sentiment = ('value', 'mean'),
    trade_count = ('Closed PnL', 'count')
).reset_index()


monthly['year_month_str'] = monthly['year_month'].astype(str)

monthly = monthly[monthly['trade_count'] >= 50]


fig, ax1 = plt.subplots(figsize=(14, 6))


ax2 = ax1.twinx()

x_vals = range(len(monthly))

# Bar chart for avg PnL (left axis)
bars = ax1.bar(x_vals, monthly['avg_pnl'], color='#3498db', alpha=0.6, label='Avg PnL (USD)')

# Line chart for sentiment (right axis)
line = ax2.plot(x_vals, monthly['avg_sentiment'], color='#f39c12',
                linewidth=2.5, marker='o', markersize=5, label='Avg Sentiment (0-100)')


ax1.axhline(y=0, color='white', linewidth=1, linestyle='--', alpha=0.5)
ax1.set_xlabel('Month', fontsize=11)
ax1.set_ylabel('Average PnL (USD)', color='#3498db', fontsize=11)
ax2.set_ylabel('Average Fear & Greed Value', color='#f39c12', fontsize=11)

# Set x-axis tick labels to month strings, rotated for readability
ax1.set_xticks(list(x_vals))
ax1.set_xticklabels(monthly['year_month_str'], rotation=45, ha='right', fontsize=9)

# Combine legends from both axes
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=11)


plt.title('Monthly Trend: Avg PnL vs Market Sentiment', fontsize=15, fontweight='bold', pad=15)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, 'chart7_monthly_trend.png'), dpi=150, bbox_inches='tight')
plt.close()
print("    Saved: chart7_monthly_trend.png")

# STEP 14: PRINT FINAL INSIGHTS SUMMARY

print("\n" + "=" * 60)
print("  ANALYSIS COMPLETE — KEY INSIGHTS")
print("=" * 60)

best_sentiment = sentiment_stats.loc[sentiment_stats['avg_pnl'].idxmax(), 'sentiment_level']
worst_sentiment = sentiment_stats.loc[sentiment_stats['avg_pnl'].idxmin(), 'sentiment_level']
best_winrate = sentiment_stats.loc[sentiment_stats['win_rate'].idxmax(), 'sentiment_level']

print(f"\n📈 Best avg PnL sentiment:    {best_sentiment}")
print(f"📉 Worst avg PnL sentiment:   {worst_sentiment}")
print(f"🏆 Highest win rate sentiment: {best_winrate}")
print(f"\n📊 Sentiment breakdown:")
for _, row in sentiment_stats.iterrows():
    print(f"   {str(row['sentiment_level']):15s} | "
          f"Avg PnL: ${row['avg_pnl']:7.2f} | "
          f"Win Rate: {row['win_rate']*100:.1f}% | "
          f"Trades: {int(row['trade_count']):,}")

print(f"\n All 7 charts saved to {OUTPUT_DIR}")
