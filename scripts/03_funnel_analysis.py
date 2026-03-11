import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 读取清洗后的数据
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
input_file = os.path.join(base_dir, 'data', 'cleaned_online_retail.csv')
df = pd.read_csv(input_file)

# 转换日期格式
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])


# 1. 计算每个用户的购买次数
# 每个用户有多少个不同的订单号
user_orders = df.groupby('CustomerID')['InvoiceNo'].nunique().reset_index()
user_orders.columns = ['CustomerID', 'order_count']

# 统计购买次数的分布
freq_dist = user_orders['order_count'].value_counts().sort_index()
print(freq_dist.head(10))

# 计算只买一次的用户占比
one_time_users = (user_orders['order_count'] == 1).sum()
total_users = len(user_orders)
one_time_pct = one_time_users / total_users * 100

#绘图
plt.figure(figsize=(12, 6))

# 只展示购买次数 <= 10 的用户，避免长尾
freq_dist_10 = freq_dist[freq_dist.index <= 10]
plt.bar(freq_dist_10.index.astype(str), freq_dist_10.values, color='skyblue')

plt.title('用户购买次数分布（仅显示1-10次）')
plt.xlabel('购买次数')
plt.ylabel('用户人数')
plt.grid(axis='y', alpha=0.3)

# 在柱子上显示具体数字
for i, v in enumerate(freq_dist_10.values):
    plt.text(i, v + 5, str(v), ha='center', va='bottom')

plt.tight_layout()
plt.savefig(os.path.join(base_dir, 'outputs', 'purchase_frequency.png'), dpi=300)
plt.show()


# 先合并用户的国家信息（取每个用户最常见的国家）
user_country = df.groupby('CustomerID')['Country'].agg(lambda x: x.mode()[0] if not x.mode().empty else 'Unknown').reset_index()
user_country.columns = ['CustomerID', 'Country']

# 合并购买次数和国家
user_analysis = user_orders.merge(user_country, on='CustomerID')

# 按国家计算平均购买次数、用户数、复购率
country_stats = user_analysis.groupby('Country').agg(
    user_count=('CustomerID', 'count'),
    avg_orders=('order_count', 'mean'),
    one_time_ratio=('order_count', lambda x: (x == 1).sum() / len(x) * 100)
).reset_index().sort_values('user_count', ascending=False)

print("\n主要国家数据（用户数前10）：")
print(country_stats.head(10).round(1))

# 绘制主要国家的复购率对比
top_countries = country_stats.head(8)['Country'].tolist()
top_country_data = user_analysis[user_analysis['Country'].isin(top_countries)]

plt.figure(figsize=(12, 6))
sns.boxplot(data=top_country_data, x='Country', y='order_count')
plt.title('主要国家用户购买次数分布')
plt.xlabel('国家')
plt.ylabel('购买次数')
plt.xticks(rotation=45)
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(base_dir, 'outputs', 'country_purchase.png'), dpi=300)
plt.show()



# 计算每个用户的首购月份
first_purchase = df.groupby('CustomerID')['InvoiceDate'].min().reset_index()
first_purchase.columns = ['CustomerID', 'first_purchase']
first_purchase['first_month'] = first_purchase['first_purchase'].dt.to_period('M')

# 合并到原始数据
df_with_first = df.merge(first_purchase[['CustomerID', 'first_month']], on='CustomerID')

# 添加交易月份
df_with_first['transaction_month'] = df_with_first['InvoiceDate'].dt.to_period('M')

# 判断是否为新用户（交易月份 = 首购月份）
df_with_first['is_new'] = df_with_first['transaction_month'] == df_with_first['first_month']

# 按月统计新老用户的交易金额占比
monthly_stats = df_with_first.groupby('transaction_month').agg(
    total_amount=('TotalAmount', 'sum'),
    new_amount=('TotalAmount', lambda x: x[df_with_first.loc[x.index, 'is_new']].sum())
).reset_index()

monthly_stats['old_amount'] = monthly_stats['total_amount'] - monthly_stats['new_amount']
monthly_stats['new_ratio'] = monthly_stats['new_amount'] / monthly_stats['total_amount'] * 100

print("\n每月新用户金额占比：")
print(monthly_stats.tail(10).round(1))

# 绘制新老用户金额占比堆叠图
plt.figure(figsize=(14, 6))
plt.bar(monthly_stats['transaction_month'].astype(str), monthly_stats['new_amount'], label='新用户', color='lightgreen')
plt.bar(monthly_stats['transaction_month'].astype(str), monthly_stats['old_amount'], bottom=monthly_stats['new_amount'], 
        label='老用户', color='skyblue')
plt.title('每月交易金额：新用户 vs 老用户')
plt.xlabel('月份')
plt.ylabel('交易金额')
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(base_dir, 'outputs', 'new_vs_old.png'), dpi=300)
plt.show()