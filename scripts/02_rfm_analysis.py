import os
import numpy as np
import pandas as pd
from datetime import datetime

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
input_file = os.path.join(base_dir, 'data', 'cleaned_online_retail.csv')
df = pd.read_csv(input_file)

df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])

reference_date = df['InvoiceDate'].max() + pd.Timedelta(days=1)

#计算RFM
rfm_df = df.groupby('CustomerID').agg({
    'InvoiceDate': lambda x:(reference_date - x.max()).days,  # R：最近一次购买距今的天数
    'InvoiceNo': 'nunique',                                    # F：购买次数（去重后的订单数）
    'TotalAmount': 'sum'  
}).reset_index()

# 重命名列
rfm_df.columns = ['CustomerID', 'Recency', 'Frequency', 'Monetary']
print(f"RFM计算完成，共 {len(rfm_df)} 个用户")

print(rfm_df[['Recency', 'Frequency', 'Monetary']].describe())


#打分RFM
rfm_df['R_Score'] = pd.qcut(rfm_df['Recency'], 5, labels=[5, 4, 3, 2, 1])
rfm_df['F_Score'] = pd.qcut(rfm_df['Frequency'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5])
rfm_df['M_Score'] = pd.qcut(rfm_df['Monetary'], 5, labels=[1, 2, 3, 4, 5])

# 转换为整数
rfm_df['R_Score'] = rfm_df['R_Score'].astype(int)
rfm_df['F_Score'] = rfm_df['F_Score'].astype(int)
rfm_df['M_Score'] = rfm_df['M_Score'].astype(int)

rfm_df['RFM_Score'] = rfm_df['R_Score'] + rfm_df['F_Score'] + rfm_df['M_Score']

print("\n打分完成，分数分布：")
print(rfm_df[['R_Score', 'F_Score', 'M_Score', 'RFM_Score']].describe())


#用户分层
# 定义分层规则
def rfm_segment(row):
    if row['R_Score'] >= 4 and row['F_Score'] >= 4 and row['M_Score'] >= 4:
        return '高价值用户'
    elif row['R_Score'] >= 3 and row['F_Score'] >= 3 and row['M_Score'] >= 3:
        return '中价值用户'
    elif row['R_Score'] <= 2 and row['F_Score'] <= 2 and row['M_Score'] <= 2:
        return '低价值用户'
    elif row['R_Score'] <= 2 and row['F_Score'] >= 3 and row['M_Score'] >= 3:
        return '重要挽留用户'  # 以前买得多，最近不买了
    elif row['R_Score'] >= 4 and row['F_Score'] <= 2 and row['M_Score'] <= 2:
        return '新用户'        # 最近刚买，但买得少
    else:
        return '一般用户'

rfm_df['Segment'] = rfm_df.apply(rfm_segment, axis=1)
#对 rfm_df 这个表格的每一行，都调用一次 rfm_segment 这个函数，然后把函数返回的结果（比如“高价值用户”）赋值给新列 'Segment'
#axis=1，表示按行应用（axis=0 是按列应用）

# 查看各分层的人数分布
segment_counts = rfm_df['Segment'].value_counts()
print("\n用户分层结果：")
print(segment_counts)
print(f"\n各分层占比：")
print((segment_counts / len(rfm_df) * 100).round(1).astype(str) + '%')

# 分析各层用户特征
print("\n各分层用户的平均RFM值：")
segment_stats = rfm_df.groupby('Segment')[['Recency', 'Frequency', 'Monetary']].mean().round(1)
print(segment_stats)


#保存结果
output_file = os.path.join(base_dir, 'outputs', 'rfm_results.csv')
rfm_df.to_csv(output_file, index=False, encoding='utf-8-sig')
print(f"\nRFM结果已保存到 {output_file}")

# 6. 简单可视化
try:
    import matplotlib.pyplot as plt
    import seaborn as sns
    
    # 设置中文字体
    plt.rcParams['font.sans-serif'] = ['SimHei']
    plt.rcParams['axes.unicode_minus'] = False
    
    # 画各分层人数分布图
    plt.figure(figsize=(10, 6))
    segment_counts.plot(kind='bar', color='skyblue')
    plt.title('用户分层分布')
    plt.xlabel('用户分层')
    plt.ylabel('人数')
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    # 保存图片
    chart_file = os.path.join(base_dir, 'outputs', 'rfm_segment_distribution.png')
    plt.savefig(chart_file, dpi=300)
    plt.show()
    print(f"图表已保存到 {chart_file}")
    
except Exception as e:
    print(f"可视化跳过（如需安装库：pip install matplotlib seaborn）")

print("\nRFM分析完成！")