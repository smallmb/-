
import pandas as pd
import os
import datetime

# 1. 设置文件路径
file_path=r'D:\DataAnalysis\E-commerce\UserBehavior.csv/UserBehavior.csv'

# 2. 定义列名（天池的原始数据通常没有表头）
# 字段含义：用户ID, 商品ID, 商品类目ID, 行为类型, 时间戳
columns= ['user_id','item_id','category_id','behavior_type','timestamp']

# 3. 读取前 100 万行
df=pd.read_csv(file_path,header=None,names=columns,nrows=1000000)

# 将时间戳转换为 datetime 格式
df['datetime']=pd.to_datetime(df['timestamp'],unit='s')
# 拆分出日期和小时，方便后续分析流量随时间的波动
df['date']=df['datetime'].dt.date
df['hour']=df['datetime'].dt.hour

# 这个数据集的官方说明是 2017 年 11 月 25 日至 2017 年 12 月 3 日的数据。
# 我们需要把在这个范围之外的“穿越”数据删掉

# 设定我们要分析的时间范围
start_date = datetime.date(2017,11,23)
end_date = datetime.date(2017,12,3)
# 过滤数据
df=df[(df['date']>=start_date) & (df['date']<=end_date)]


# 删掉不再需要的原始时间戳列，节省内存
df.drop('timestamp',axis=1,inplace=True)
print("各行为数量分布：")
print(df['behavior_type'].value_counts())

# pv  点击
# cart     加购
# fav      收藏
# buy      购买

print('数据前5行：')
print(df.head())
print('\n数据基本信息：')
print(df.info())

# 4. 查看数据长什么样
print('数据清洗后：')
print(len(df))
print('是否有缺失值：')
print(df.isnull().sum())

counts=df['behavior_type'].value_counts()



buy_precent=counts['buy']/counts.sum()
print(f'buy在购买中的占比：{buy_precent:.2%}')

