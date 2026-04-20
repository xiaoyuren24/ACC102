import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plat
from matplotlib.ticker import PercentFormatter
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import io
import os
import base64

# 设置页面配置
st.set_page_config(
    page_title="GDP Growth Rate Analyzer",
    page_icon="📈",
    layout="wide"
)

# 应用标题
st.title("🌍 各国GDP增长率分析工具")
st.markdown("---")

# 侧边栏 - 文件上传和设置
with st.sidebar:
    st.header("📁 数据上传与设置")
    
    # 文件上传
    uploaded_file = st.file_uploader("上传CSV文件", type=['csv'], help="请上传包含各国GDP数据的CSV文件")
    
    st.markdown("---")
    st.header("🎯 分析设置")
    
    # 国家选择
    default_countries = ['CHN', 'FRA', 'JPN', 'ITA', 'USA', 'GBR', 'DEU', 'FIN', 'AUS']
    selected_countries = st.multiselect(
        "选择要分析的国家",
        options=default_countries,
        default=default_countries
    )
    
    # 年份范围选择
    year_range = st.slider(
        "选择年份范围",
        min_value=1976,
        max_value=2024,
        value=(1976, 2024)
    )
    
    # 图表设置
    st.subheader("📊 图表设置")
    chart_type = st.selectbox(
        "选择图表类型",
        ["折线图", "面积图", "柱状图", "散点图"]
    )
    
    highlight_china = st.checkbox("高亮显示中国数据", value=True)
    
    st.markdown("---")
    st.info("💡 提示：上传文件后，应用会自动分析数据并生成可视化图表")

# 主内容区域
if uploaded_file is not None:
    # 读取数据
    try:
        # 读取原始数据
        df_raw = pd.read_csv(uploaded_file, header=None)
        
        # 显示数据信息
        with st.expander("📋 原始数据预览", expanded=False):
            st.dataframe(df_raw.head(10))
            st.caption(f"数据形状: {df_raw.shape}")
        
        # 数据处理
        st.subheader("🔧 数据处理")
        
        with st.spinner("正在处理数据..."):
            # 清理数据
            df_clean = df_raw.ffill().bfill()
            df_clean = df_clean.dropna(how='all')
            df_clean = df_clean.dropna(subset=1)
            
            # 识别年份列
            year_cols = df_clean.columns[4:]
            
            # 转换为数值
            df_years = df_clean[year_cols].apply(lambda x: pd.to_numeric(x, errors='coerce'))
            df_years = df_years.ffill().bfill()
            
            # 计算增长率
            growth_rates = df_years.pct_change(axis=1, fill_method=None)
            
            # 创建国家代码映射（假设第3列是国家代码）
            country_codes = df_clean[3].unique()
            country_names = df_clean[1].unique() if len(df_clean.columns) > 1 else country_codes
            
            st.success(f"✅ 数据处理完成！找到 {len(country_codes)} 个国家")
        
        # 数据质量检查
        st.subheader("📈 数据质量检查")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            missing_data = df_years.isnull().sum().sum()
            total_cells = df_years.size
            missing_percent = (missing_data / total_cells) * 100
            st.metric("缺失值比例", f"{missing_percent:.2f}%")
        
        with col2:
            valid_countries = sum([1 for country in selected_countries if country in country_codes])
            st.metric("有效国家数", f"{valid_countries}/{len(selected_countries)}")
        
        with col3:
            data_points = growth_rates.size
            st.metric("数据点总数", f"{data_points:,}")
        
        # 主要分析图表
        st.subheader("📊 各国GDP增长率分析")
        
        # 创建交互式图表
        fig = go.Figure()
        
        # 颜色映射
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FECA57', 
                 '#FF9FF3', '#54A0FF', '#5F27CD', '#00D2D3']
        
        # 为每个选中国家绘制数据
        for i, country in enumerate(selected_countries):
            if country in country_codes:
                mask = df_clean[3] == country
                if mask.any():
                    row_idx = mask.idxmax()
                    y_data = growth_rates.loc[row_idx].values
                    
                    # 过滤有效数据
                    valid_indices = ~pd.isna(y_data)
                    valid_years = year_cols[valid_indices]
                    valid_data = y_data[valid_indices]
                    
                    if len(valid_data) > 0:
                        # 转换为实际年份
                        years = [int(str(year)) for year in valid_years]
                        
                        # 过滤年份范围
                        ask_years = (np.array(years) >= year_range[0]) & (np.array(years) <=             year_range[1])
                        filtered_years = np.array(years)[mask_years]
                        filtered_data = np.array(valid_data)[mask_years]
                        
                        if len(filtered_data) > 0:
                            # 设置线条样式
                            line_width = 4 if (country == 'CHN' and highlight_china) else 2
                            line_dash = 'solid' if (country == 'CHN' and highlight_china) else 'solid'
                            
                            # 添加轨迹
                            fig.add_trace(go.Scatter(
                                x=filtered_years,
                                y=filtered_data,
                                mode='lines+markers',
                                name=country,
                                line=dict(
                                    width=line_width,
                                    color=colors[i % len(colors)],
                                    dash=line_dash
                                ),
                                marker=dict(size=6),
                                hovertemplate=f"<b>{country}</b><br>" +
                                             "年份: %{x}<br>" +
                                             "增长率: %{y:.2%}<br>" +
                                             "<extra></extra>"
                            ))
        
        # 更新图表布局
        fig.update_layout(
            title=f"各国GDP增长率变化 ({year_range[0]}-{year_range[1]})",
            xaxis_title="年份",
            yaxis_title="增长率",
            yaxis_tickformat=".1%",
            hovermode="x unified",
            height=600,
            template="plotly_white",
            legend=dict(
                yanchor="top",
                y=0.99,
                xanchor="left",
                x=0.01
            )
        )
        
        # 显示图表
        st.plotly_chart(fig, use_container_width=True)
        
        # 统计摘要
        st.subheader("📋 统计摘要")
        
        # 创建统计表格
        stats_data = []
        for country in selected_countries:
            if country in country_codes:
                mask = df_clean[3] == country
                if mask.any():
                    row_idx = mask.idxmax()
                    y_data = growth_rates.loc[row_idx].values
                    valid_data = y_data[~pd.isna(y_data)]
                    
                    if len(valid_data) > 0:
                        stats_data.append({
                            '国家': country,
                            '数据点数': len(valid_data),
                            '平均增长率': f"{np.mean(valid_data):.2%}",
                            '中位数': f"{np.median(valid_data):.2%}",
                            '标准差': f"{np.std(valid_data):.2%}",
                            '最小值': f"{np.min(valid_data):.2%}",
                            '最大值': f"{np.max(valid_data):.2%}"
                        })
        
        if stats_data:
            stats_df = pd.DataFrame(stats_data)
            st.dataframe(stats_df, use_container_width=True)
            
            # 下载统计结果
            csv = stats_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 下载统计结果 (CSV)",
                data=csv,
                file_name="gdp_growth_statistics.csv",
                mime="text/csv"
            )
        
        # 高级分析选项
        with st.expander("🔍 高级分析选项", expanded=False):
            col1, col2 = st.columns(2)
            
            with col1:
                # 相关性分析
                if len(selected_countries) >= 2:
                    st.subheader("国家间相关性分析")
                    
                    # 创建相关性矩阵
                    corr_data = []
                    for country in selected_countries:
                        if country in country_codes:
                            mask = df_clean[3] == country
                            if mask.any():
                                row_idx = mask.idxmax()
                                y_data = growth_rates.loc[row_idx].values
                                valid_data = y_data[~pd.isna(y_data)]
                                corr_data.append(valid_data)
                    
                    if len(corr_data) >= 2:
                        # 计算相关性矩阵
                        corr_matrix = np.corrcoef(corr_data)
                        
                        # 创建热力图
                        fig_corr = go.Figure(data=go.Heatmap(
                            z=corr_matrix,
                            x=selected_countries[:len(corr_matrix)],
                            y=selected_countries[:len(corr_matrix)],
                            colorscale='RdBu',
                            zmid=0,
                            text=np.round(corr_matrix, 2),
                            texttemplate='%{text}',
                            textfont={"size": 10}
                        ))
                        
                        fig_corr.update_layout(
                            title="国家间GDP增长率相关性",
                            height=400
                        )
                        
                        st.plotly_chart(fig_corr, use_container_width=True)
            
            with col2:
                # 时间序列分解
                st.subheader("趋势分析")
                
                if 'CHN' in selected_countries and 'CHN' in country_codes:
                    mask = df_clean[3] == 'CHN'
                    if mask.any():
                        row_idx = mask.idxmax()
                        y_data = growth_rates.loc[row_idx].values
                        valid_indices = ~pd.isna(y_data)
                        valid_data = y_data[valid_indices]
                        
                        if len(valid_data) > 10:
                            # 计算移动平均
                            window = st.slider("移动平均窗口", 3, 10, 5)
                            moving_avg = pd.Series(valid_data).rolling(window=window).mean()
                            
                            fig_trend = go.Figure()
                            fig_trend.add_trace(go.Scatter(
                                y=valid_data,
                                mode='lines',
                                name='原始数据',
                                line=dict(color='lightgray', width=1)
                            ))
                            fig_trend.add_trace(go.Scatter(
                                y=moving_avg,
                                mode='lines',
                                name=f'{window}年移动平均',
                                line=dict(color='red', width=3)
                            ))
                            
                            fig_trend.update_layout(
                                title="中国GDP增长率趋势分析",
                                height=300
                            )
                            
                            st.plotly_chart(fig_trend, use_container_width=True)
        
        # 数据导出
        st.subheader("💾 数据导出")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # 导出处理后的数据
            processed_csv = df_clean.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="下载处理后的数据",
                data=processed_csv,
                file_name="processed_gdp_data.csv",
                mime="text/csv"
            )
        
        with col2:
            # 导出增长率数据
            growth_csv = growth_rates.to_csv().encode('utf-8')
            st.download_button(
                label="下载增长率数据",
                data=growth_csv,
                file_name="growth_rates.csv",
                mime="text/csv"
            )
        
        with col3:
            # 导出图表
            if st.button("保存当前图表"):
                fig.write_image("gdp_growth_chart.png")
                st.success("图表已保存为 gdp_growth_chart.png")
    
    except Exception as e:
        st.error(f"数据处理出错: {str(e)}")
        st.info("请确保上传的CSV文件格式正确，包含国家代码和年份数据")

else:
    # 显示示例和说明
    st.info("👈 请在左侧边栏上传CSV文件开始分析")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 预期数据格式")
        st.markdown("""
        您的CSV文件应包含以下列：
        1. 国家代码 (如 CHN, USA, JPN)
        2. 国家名称
        3. 指标名称
        4. 年份列 (1976, 1977, ..., 2024)
        
        **示例格式：**
        """)