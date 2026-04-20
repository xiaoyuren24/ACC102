#!/usr/bin/env python
# coding: utf-8

# In[1]:


get_ipython().system('pip install plotly')


# In[2]:


import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
df1 = pd.read_csv('4.csv', index_col=None)
df2 = pd.read_excel('marc_data2.xlsx')
numeric_cols = df1.select_dtypes(include='number').columns
df1[numeric_cols] = df1[numeric_cols].fillna(df1[numeric_cols].mean())
df1 = df1.dropna(how='all') 
df1 = df1.dropna(subset=['Country Name'])
if '2025 [YR2025]' in df1.columns:
    df1['2025 [YR2025]'] = df1['2025 [YR2025]'].interpolate(method='linear')
df1 = df1.fillna(0)
print("缺失值检查：")
print(df1.isnull().sum())
df1 = df1.T
df1.columns = ['0','1','2','3','4','5','6','7','8','9','10']
df1 = df1.reset_index(drop=True)
df1 = df1.T


# In[3]:


print("真实的列名如下：")
print(df1.columns.tolist())


# In[5]:


import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
df1 = pd.read_csv('4.csv', header=None)
df1 = df1.fillna(method='ffill').fillna(method='bfill')
df1 = df1.dropna(how='all')
df1 = df1.dropna(subset=1)
year_cols = df1.columns[4:]
df_years = df1[year_cols].apply(lambda x: pd.to_numeric(x, errors='coerce'))
df_years = df_years.ffill().bfill() 
growth_rates = df_years.pct_change(fill_method=None) 
plt.figure(figsize=(14, 8))
target_countries = ['CHN', 'FRA', 'JPN', 'ITA', 'USA', 'GBR', 'DEU', 'FIN', 'AUS']
colors = ['red', 'blue', 'green', 'orange', 'purple', 'brown', 'pink', 'gray', 'cyan']

for i, country in enumerate(target_countries):
    mask = df1[3] == country
    if mask.any():
        row_idx = mask.idxmax()
        y_data = growth_rates.loc[row_idx].values
        valid_indices = ~pd.isna(y_data)
        valid_years = year_cols[valid_indices]
        valid_data = y_data[valid_indices]

        plt.plot(valid_years, valid_data, 
                marker='o', linestyle='-', 
                label=country, 
                color=colors[i % len(colors)],
                markersize=4,
                linewidth=2)
plt.plot([], [], color='red', linewidth=3, label='CHINA (Highlighted)')
valid_indices = ~pd.isna(y_data)
valid_years = year_cols[valid_indices]
valid_data = y_data[valid_indices]
plt.plot(valid_years, valid_data)
plt.title('Cumulative GDP Growth Rate Change by Country (1976-2024)', fontsize=16)
plt.xlabel('Year', fontsize=12)
plt.ylabel('Growth Rate Change (%)', fontsize=12)
plt.legend(loc='upper left', fontsize=10)
plt.grid(True, alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
print("计算完成，前几行数据预览（索引 3 是国家名）：")
print(df1[list(year_cols)].head())


# In[6]:


import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
df1 = pd.read_csv('4.csv', header=None)
df1 = df1.fillna(method='ffill').fillna(method='bfill')
df1 = df1.dropna(how='all')
df1 = df1.dropna(subset=1)
year_cols = df1.columns[4:]
df_years = df1[year_cols].apply(lambda x: pd.to_numeric(x, errors='coerce'))
df_years = df_years.ffill().bfill()
growth_rates = df_years.pct_change(axis=1, fill_method=None)
plt.figure(figsize=(14, 8))
target_countries = ['CHN', 'FRA', 'JPN', 'ITA', 'USA', 'GBR', 'DEU', 'FIN', 'AUS']
colors = ['red', 'blue', 'green', 'orange', 'purple', 'brown', 'pink', 'gray', 'cyan']
print("数据质量检查：")
for i, country in enumerate(target_countries):
    mask = df1[3] == country
    if mask.any():
        row_idx = mask.idxmax()
        y_data = growth_rates.loc[row_idx].values
        nan_count = pd.isna(y_data).sum()
        valid_count = len(y_data) - nan_count

        print(f"{country}: 有效数据点={valid_count}/{len(y_data)}")

        if valid_count > 0:  
            valid_indices = ~pd.isna(y_data)
            valid_years = year_cols[valid_indices]
            valid_data = y_data[valid_indices]
            linewidth = 3 if country == 'CHN' else 1.5
            markersize = 6 if country == 'CHN' else 4

            plt.plot(list(valid_years), valid_data, 

                    marker='o', linestyle='-', 
                    label=f'{country}',
                    color=colors[i % len(colors)],
                    linewidth=linewidth,
                    markersize=markersize)
            plt.title('Annual GDP Growth Rate Fluctuation by Country', fontsize=16)
        else:
            print(f"⚠️ {country}: 没有有效数据，跳过绘制")


# In[7]:


import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
import plotly.express as px
from matplotlib.ticker import PercentFormatter
df1 = pd.read_csv('4.csv', header=None)
df1_clean = df1.ffill().bfill()
df1_clean = df1_clean.dropna(how='all')
df1_clean = df1_clean.dropna(subset=1)

year_cols = df1_clean.columns[4:]
df_years = df1_clean[year_cols].apply(lambda x: pd.to_numeric(x, errors='coerce'))
df_years = df_years.ffill().bfill()

growth_rates = df_years.pct_change(axis=1, fill_method=None)

target_countries = ['CHN', 'FRA', 'JPN', 'ITA', 'USA', 'GBR', 'DEU', 'FIN', 'AUS']

output_dir = "country_growth_analysis"
if not os.path.exists(output_dir):
    os.makedirs(output_dir)
    print(f"✅Created output directory: {output_dir}")

print(f"📊 Creating individual charts for {len(target_countries)} countries...")

# --- 7. Create Individual Charts for Each Country ---
for country in target_countries:
    mask = df1_clean[3] == country
    if not mask.any():
        print(f"⚠️ {country}: Not found in data")
        continue

    row_idx = mask.idxmax()
    y_data = growth_rates.loc[row_idx].values

    valid_indices = ~pd.isna(y_data)
    valid_years = year_cols[valid_indices]
    valid_data = y_data[valid_indices]

    if len(valid_data) == 0:
        print(f"⚠️ {country}: No valid data")
        continue

    # Create professional chart
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))

    # 1. Time Series Plot
    years_list = list(valid_years)
    data_list = list(valid_data)

    ax1.plot(years_list, data_list, 
             marker='o', linestyle='-', 
             color='#1f77b4', linewidth=2, markersize=5,
             label='Growth Rate')

    # Add moving average line
    if len(data_list) > 5:
        window = min(5, len(data_list))
        moving_avg = pd.Series(data_list).rolling(window=window, center=True).mean()
        ax1.plot(years_list, moving_avg, 
                color='#ff7f0e', linewidth=2, linestyle='--',
                label=f'{window}-Year Moving Average')

    ax1.set_title(f'{country} - GDP Growth Rate (1976-2024)', fontsize=14, fontweight='bold')
    ax1.set_xlabel('Year', fontsize=11)
    ax1.set_ylabel('Growth Rate', fontsize=11)
    ax1.yaxis.set_major_formatter(PercentFormatter(1.0))
    ax1.grid(True, alpha=0.3)
    ax1.legend()

    # 2. Distribution Histogram
    ax2.hist(data_list, bins=15, edgecolor='black', alpha=0.7, color='#2ca02c')
    ax2.axvline(np.mean(data_list), color='red', linestyle='--', linewidth=2, 
               label=f'Mean: {np.mean(data_list):.2%}')
    ax2.axvline(np.median(data_list), color='blue', linestyle='--', linewidth=2,
               label=f'Median: {np.median(data_list):.2%}')

    ax2.set_title(f'{country} - Growth Rate Distribution', fontsize=14, fontweight='bold')
    ax2.set_xlabel('Growth Rate', fontsize=11)
    ax2.set_ylabel('Frequency', fontsize=11)
    ax2.xaxis.set_major_formatter(PercentFormatter(1.0))
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    # Add statistics summary
    stats_text = f"""Statistics Summary:
Country: {country}
Period: {years_list[0]} - {years_list[-1]}
Valid Data Points: {len(data_list)}/{len(y_data)} ({len(data_list)/len(y_data)*100:.1f}%)
Mean Growth Rate: {np.mean(data_list):.2%}
Growth Rate Std: {np.std(data_list):.2%}
Minimum: {np.min(data_list):.2%}
Maximum: {np.max(data_list):.2%}
Median: {np.median(data_list):.2%}"""

    fig.text(0.02, 0.02, stats_text,
            fontsize=9, verticalalignment='bottom',
            bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.8))

    plt.tight_layout()

    # Save chart
    filename = f"{output_dir}/{country}_growth_analysis.png"
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    print(f"✅ Saved: {filename}")

    plt.show()

print(f"\n🎯 Chart creation completed!")
print(f"📁 Charts saved in: {output_dir}/")


# In[ ]:




