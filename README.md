# 1.基于用户行为数据的运营分析项目

## 项目简介
本次项目利用公开的电商交易数据，通过数据清洗，用户分层，转化漏斗分析，留存分析等方法，挖掘用户行为规律，为运营决策提供数据支持。项目完整覆盖数据分析全流程，可作为数据分析/电商运营领域的实践作品。

## 数据来源
使用kaggle公开数据集 UK Online Retail
数据时间范围：2010.12~2011.12
原始数据量：约50w条交易量
数据字段包括：发票号、商品代码、商品描述、数量、单价、客户ID、国家、交易时间等

## 项目目标
用户分层：基于 RFM 模型识别高价值用户，为精细化运营提供依据
转化漏斗：分析用户从浏览到支付的关键流失环节，定位优化点
留存分析：通过同期群分析评估用户留存情况，验证运营活动效果
商品关联：挖掘经常被一起购买的商品，支持捆绑销售和推荐系统

## 项目结构
ecommerce_analysis/
├── data/                      # 原始数据
│   └── online_retail.csv      # 电商数据集（需自行下载）
├── notebooks/                 # Jupyter 笔记本（探索用）
│   ├── 01_eda.ipynb          # 探索性数据分析
│   ├── 02_rfm_model.ipynb    # RFM 用户分层
│   └── 03_funnel_cohort.ipynb # 漏斗与留存分析
├── scripts/                   # 正式脚本
│   ├── 01_data_cleaning.py    # 数据清洗
│   ├── 02_rfm_analysis.py     # RFM 用户分层
│   ├── 03_funnel_analysis.py  # 转化漏斗分析
│   ├── 04_cohort_analysis.py  # 同期群分析
│   └── 05_association_rules.py # 关联规则挖掘
├── outputs/                    # 生成的图表和结果
│   ├── rfm_distribution.png
│   ├── funnel_chart.png
│   ├── cohort_heatmap.png
│   └── association_rules.csv
├── venv/                       # 虚拟环境
├── README.md                   # 项目说明
└── requirements.txt            # 依赖库

## 运行环境
Python 3.9+
虚拟环境（推荐）

# 2.运行步骤

## 克隆/下载项目
git clone [你的仓库地址]
cd ecommerce_analysis

## 创建并激活虚拟环境
Windows
python -m venv venv
venv\Scripts\activate

## 安装依赖库
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

## 下载数据集
前往 Kaggle 搜索 "UK Online Retail" 下载
将下载的 online_retail.csv 放入 data/ 文件夹

## 运行分析脚本
按顺序执行以下脚本（建议先跑 Jupyter 探索，再跑正式脚本）：
方式一：直接运行 Python 脚本
python scripts/01_data_cleaning.py
python scripts/02_rfm_analysis.py
python scripts/03_funnel_analysis.py
python scripts/04_cohort_analysis.py
python scripts/05_association_rules.py

方式二：使用 Jupyter 逐步探索
jupyter notebook
打开 notebooks/ 下的 .ipynb 文件逐步运行

# 分析内容详解

## 数据清洗
删除 CustomerID 为空的记录
过滤 Quantity 和 UnitPrice 为负或0的异常值
删除重复记录
转换日期格式，创建总金额字段

## RFM 用户分层
R（Recency）：最近一次购买距离今天的天数
F（Frequency）：购买总次数
M（Monetary）：累计消费金额
将用户分为高、中、低三档价值用户

## 转化漏斗分析
构建用户行为链路：浏览 → 加购 → 支付
计算各环节转化率，定位流失关键点

## 同期群分析
按用户首次购买月份分组
计算各月份用户的留存率
绘制留存热力图，评估用户粘性

## 关联规则挖掘（进阶）
使用 Apriori 算法挖掘频繁项集
生成关联规则（置信度、提升度）
发现商品组合推荐机会

# 主要结论



## 文件说明
requirements.txt：项目依赖库列表
README.md：项目说明文档
scripts/：核心分析脚本
notebooks/：Jupyter 探索笔记
outputs/：生成的图表和结果文件

## 注意事项
数据集较大（约 50 万行），首次运行可能需要几分钟
如果内存不足，可抽样部分数据进行分析
本项目仅用于学习交流，不涉及真实商业数据

## 作者
ZC
