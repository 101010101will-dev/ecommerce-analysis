# scripts/04_cohort_analysis.py
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
from datetime import datetime

# ====================
# 设置中文字体
# ====================
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# ====================
# 读取清洗后的数据
# ====================
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
input_file = os.path.join(base_dir, 'data', 'cleaned_online_retail.csv')
df = pd.read_csv(input_file)

# 转换日期格式
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])

print(f"数据加载成功，共 {len(df)} 条记录")
print(f"时间范围：{df['InvoiceDate'].min()} 到 {df['InvoiceDate'].max()}")

# ====================
# 1. 计算每个用户的首购月份
# ====================
# 按用户分组，取最小日期作为首购日期
first_purchase = df.groupby('CustomerID')['InvoiceDate'].min().reset_index()
first_purchase.columns = ['CustomerID', 'first_purchase_date']

# 提取首购月份（格式：2024-01）
first_purchase['cohort_month'] = first_purchase['first_purchase_date'].dt.to_period('M')

# 合并到原始数据
df = df.merge(first_purchase[['CustomerID', 'cohort_month']], on='CustomerID')

# ====================
# 2. 计算每条交易发生的月份（交易月份）
# ====================
df['order_month'] = df['InvoiceDate'].dt.to_period('M')

# ====================
# 3. 计算每个用户在每个月份是否活跃（用订单号去重，避免重复计数）
# ====================
# 按用户、首购月份、交易月份分组，计算唯一订单数
cohort_data = df.groupby(['cohort_month', 'order_month'])['InvoiceNo'].nunique().reset_index()
cohort_data.columns = ['cohort_month', 'order_month', 'orders']

# ====================
# 4. 计算每个群组的初始用户数（首购月份的用户数）
# ====================
# 按首购月份统计用户数
initial_users = first_purchase.groupby('cohort_month')['CustomerID'].nunique().reset_index()
initial_users.columns = ['cohort_month', 'initial_users']

# 合并初始用户数到 cohort_data
cohort_data = cohort_data.merge(initial_users, on='cohort_month')

# ====================
# 5. 计算月份差（第0月、第1月、第2月...）
# ====================
def month_diff(row):
    """计算两个月份之间相差几个月"""
    # 将Period转换为整数年份和月份进行计算
    y1, m1 = row['cohort_month'].year, row['cohort_month'].month
    y2, m2 = row['order_month'].year, row['order_month'].month
    return (y2 - y1) * 12 + (m2 - m1)

cohort_data['month_diff'] = cohort_data.apply(month_diff, axis=1)

# ====================
# 6. 计算留存率
# ====================
# 对每个群组和月份差，计算活跃用户数（去重后的用户数）
# 注意：这里已经有每个群组在每个月有多少订单，但我们需要用户数
# 更准确的做法：每个用户在每个月只计一次活跃
active_users = df.groupby(['cohort_month', 'order_month'])['CustomerID'].nunique().reset_index()
active_users.columns = ['cohort_month', 'order_month', 'active_users']
active_users['month_diff'] = active_users.apply(month_diff, axis=1)

# 合并初始用户数
active_users = active_users.merge(initial_users, on='cohort_month')

# 计算留存率
active_users['retention_rate'] = active_users['active_users'] / active_users['initial_users'] * 100

# ====================
# 7. 生成透视表（行=首购月份，列=月份差，值=留存率）
# ====================
retention_pivot = active_users.pivot_table(
    index='cohort_month',
    columns='month_diff',
    values='retention_rate',
    fill_value=0
)

print("\n=== 留存率透视表（前几行）===")
print(retention_pivot.head())

# ====================
# 8. 绘制留存热力图
# ====================
plt.figure(figsize=(16, 10))

# 将索引（Period）转为字符串，方便显示
retention_pivot.index = retention_pivot.index.astype(str)
retention_pivot.columns = [f'第{col}月' for col in retention_pivot.columns]

# 画热力图
sns.heatmap(retention_pivot, annot=True, fmt='.1f', cmap='RdYlGn', center=50,
            linewidths=0.5, cbar_kws={'label': '留存率 (%)'})

plt.title('用户同期群留存热力图', fontsize=16)
plt.xlabel('月份差', fontsize=12)
plt.ylabel('首购月份', fontsize=12)
plt.tight_layout()

# 保存图片
output_file = os.path.join(base_dir, 'outputs', 'cohort_retention.png')
plt.savefig(output_file, dpi=300, bbox_inches='tight')
plt.show()
print(f"热力图已保存到 {output_file}")

# ====================
# 9. 绘制留存曲线（可选）
# ====================
plt.figure(figsize=(12, 6))

# 选择几个主要月份画线
main_cohorts = retention_pivot.index[:6]  # 取前6个月份
for cohort in main_cohorts:
    # 过滤掉第0月（即首月本身，留存率总是100%）
    data = retention_pivot.loc[cohort].iloc[1:]
    plt.plot(data.index, data.values, marker='o', label=f'{cohort} 用户群')

plt.title('主要月份用户群留存曲线', fontsize=14)
plt.xlabel('月份差', fontsize=12)
plt.ylabel('留存率 (%)', fontsize=12)
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()

curve_file = os.path.join(base_dir, 'outputs', 'retention_curve.png')
plt.savefig(curve_file, dpi=300)
plt.show()
print(f"留存曲线已保存到 {curve_file}")

# ====================
# 10. 输出关键结论
# ====================
print("\n=== 关键结论 ===")

# 计算平均留存率（排除第0月）
avg_retention = retention_pivot.iloc[:, 1:].mean().mean()
print(f"整体平均留存率（第1月及以后）：{avg_retention:.1f}%")

# 找出留存率最高的首购月份
best_month = retention_pivot.iloc[:, 1:].mean(axis=1).idxmax()
best_rate = retention_pivot.iloc[:, 1:].mean(axis=1).max()
print(f"留存率最高的首购月份：{best_month}，平均留存率 {best_rate:.1f}%")

# 计算第1月平均留存率
month1_avg = retention_pivot.iloc[:, 1].mean()
print(f"第1月平均留存率：{month1_avg:.1f}%")

print("\n同期群分析完成！")