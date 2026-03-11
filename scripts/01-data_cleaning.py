# scripts/01_data_cleaning.py

import pandas as pd
import os 

def clean_data(input_path, output_path):
    """
    清洗电商数据的主函数
    input_path: 原始数据文件路径
    output_path: 清洗后保存路径
    """
    print("开始清洗数据...")
    
    # 1. 读取数据
    df = pd.read_excel(input_path, engine='openpyxl')
    print(f"原始数据形状: {df.shape}")
    
    # 2. 删除 CustomerID 为空
    df_clean = df.dropna(subset=['CustomerID']).copy()
    print(f"删除缺失CustomerID后: {df_clean.shape}")
    
    # 3. 删除数量 <=0
    df_clean = df_clean[df_clean['Quantity'] > 0]
    print(f"删除数量<=0后: {df_clean.shape}")
    
    # 4. 删除单价 <=0
    df_clean = df_clean[df_clean['UnitPrice'] > 0]
    print(f"删除单价<=0后: {df_clean.shape}")
    
    # 5. 删除重复
    df_clean = df_clean.drop_duplicates()
    print(f"删除重复后: {df_clean.shape}")
    
    # 6. 转换日期
    df_clean['InvoiceDate'] = pd.to_datetime(df_clean['InvoiceDate'])
    print(f"日期范围: {df_clean['InvoiceDate'].min()} 到 {df_clean['InvoiceDate'].max()}")
    
    # 7. 创建总金额
    df_clean['TotalAmount'] = df_clean['Quantity'] * df_clean['UnitPrice']
    print(f"总金额均值: {df_clean['TotalAmount'].mean():.2f}")
    
    # 8. 重置索引
    df_clean = df_clean.reset_index(drop=True)
    
    # 9. 保存
    df_clean.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"清洗完成！数据已保存到 {output_path}")
    
    return df_clean

if __name__ == '__main__':
    # 获取项目根目录
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_file = os.path.join(base_dir, 'data', 'Online Retail.xlsx')
    output_file = os.path.join(base_dir, 'data', 'cleaned_online_retail.csv')
    
    # 调用清洗函数
    cleaned_df = clean_data(input_file, output_file)
    
    # 可选：打印前几行验证
    print(cleaned_df.head())