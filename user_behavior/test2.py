import pandas as pd
import os
import datetime

import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('TkAgg')  # 或者使用 'Qt5Agg'


file_path=r'D:\DataAnalysis\E-commerce\UserBehavior.csv/UserBehavior.csv'


columns= ['user_id','item_id','category_id','behavior_type','timestamp']


df=pd.read_csv(file_path,header=None,names=columns,nrows=1000000)

# 将时间戳转换为 datetime 格式
df['datetime']=pd.to_datetime(df['timestamp'],unit='s')
# 拆分出日期和小时，方便后续分析流量随时间的波动
df['date']=df['datetime'].dt.date
df['hour']=df['datetime'].dt.hour
# 用户行为漏斗分析

# 点击 (pv) → 收藏 (fav) / 加购 (cart) → 购买 (buy)

# 计算从“点击”到“加购/收藏”，再到“购买”的每一层转化率。

# 1. 统计各类行为的具体数量
behavior_counts = df['behavior_type'].value_counts()


# 2. 提取具体数值（注意：你的数据里行为名称是 pv, fav, cart, buy）
pv_num=behavior_counts['pv']
fav_num=behavior_counts['fav']
cart_num=behavior_counts['cart']
buy_num=behavior_counts['buy']

# 3.计算点击->加购或收藏的转化率
pv_to_fav_cart=(fav_num+cart_num)/pv_num

# 4.计算加购或收藏 -> 购买的转化率

fav_cart_to_buy=buy_num/(fav_num+cart_num)

print(f'点击->加购或收藏的转化率：{pv_to_fav_cart:.2%}')
print(f"收藏/加购 -> 购买 的转化率为: {fav_cart_to_buy:.2%}")
print(f"总购买转化率 (PV -> Buy) 为: {buy_num / pv_num:.2%}")

# 如果 点击 -> 收藏/加购 很高，但 收藏/加购 -> 购买 很低，说明用户“心动了但没掏钱”，可能是价格太贵、运费太高或者支付流程太麻烦。
#
# 如果 点击 -> 收藏/加购 就很低，说明用户对商品本身不感兴趣，或者算法推荐得不精准。

# 现状： 有 90.68% 的用户在点击查看商品后就直接离开了，没有产生任何进一步的兴趣（收藏或加购）。
#
# 结论： 漏斗的最上层确实太窄了。这意味着：
#
# 流量不精准： 推荐算法可能把“数码发烧友”带到了“母婴产品”页面。
#
# 详情页吸引力不足： 商品主图、价格或文案描述没有击中用户痛点。


# 另一个惊喜：后端转化非常强
#
# 业务含义： 这说明商品本身是极具竞争力的，用户只要“看上”了，掏钱的意愿非常强。
#
# 运营策略： 对于这部分用户，我们只需要临门一脚（比如发个限时优惠券、提醒库存紧张），转化率还能再往上冲。


# 阶段四：可视化——把数据变成“看得见”的逻辑

# 解决中文显示问题（Matplotlib 默认不支持中文，这两行是必加的“特效药”）
# plt.rcParams['font.sans-serif'] = ['SimHei'] # 用来正常显示中文标签
# # plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号


# 准备数据
labels= ['点击（pv）','收藏或加购（fav/cart）','购买（buy）']

counts =[pv_num,(fav_num+cart_num),buy_num]


# 2.计算每一层相对于原始点击的占比（用于展示）
ratios= [count/counts[0] * 100 for count in counts]
print(ratios[::-1])

# 3. 绘图
plt.rcParams['font.sans-serif'] = ['SimHei'] # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号

plt.figure(figsize=(10,6))

# plt.barh：这里的 h 代表 horizontal（水平）。它会画出横向的条形图
# Matplotlib 画横向图时是从下往上画的。如果不倒序，你的“点击（第一层）”会出现在最下面，
# 看起来不像漏斗，像个倒金字塔。倒序后，点击就在最上面了。
plt.barh(labels[::-1],ratios[::-1], color=['#FF9999', '#66B3FF', '#99FF99'])


# 添加百分比标注 enumerate：同时获取索引 i（第几行）和数值 v（百分比值）
for i, v in enumerate(ratios[::-1]):
    plt.text(v + 1, i, f'{v:.2f}%', va='center', fontweight='bold')
# plt.text(x, y, text)：在坐标 (x, y) 的位置写字。
# v + 1：把文字写在条形图右侧稍微往外一点点的位置（加 1 个单位距离），防止文字和条形图重叠。
# f'{v:.2f}%'：格式化字符串，保留两位小数并加上百分号。
# va='center'：让文字垂直居中对齐

plt.title('淘宝用户行为转化漏斗图 (样本量: 100万)')
plt.xlabel('相对于点击量的占比 (%)')
plt.grid(axis='x', linestyle='--', alpha=0.7)
plt.show()




# 构建 RFM 基础数据
#
# R (Recency) 最近一次消费： 用户最后一次购买商品的时间。距离现在越近，用户越活跃。
#
# F (Frequency) 消费频率： 用户在一段时间内购买了多少次。次数越多，忠诚度越高。
#
# M (Monetary) 消费金额： 在这个项目中，我们用**“购买的总件数”**来代替。


buy_df=df[df['behavior_type']=='buy'].copy()

# 2. 设定一个“当下时间”来计算 R
now_time=pd.to_datetime('2017-12-04')


# 3. 按用户分组计算
rfm=buy_df.groupby('user_id').agg({
    'datetime':lambda x: (now_time-x.max()).days,
    'item_id':'count'
})
# 4. 修改列名
rfm.columns = ['R', 'F']


print(rfm.head())

# 使用 pandas 的 qcut (等频分箱) 将用户分为 4 个等级
# method='first'：表示按照值出现的顺序来排，遇到相同数值时，先出现的排在前面。
# 这样可以确保每个数据的排名都是唯一的，不会有并列的情况

rfm['R_score']=pd.qcut(rfm['R'],q=4,labels=[4,3,2,1])
rfm['F_score']=pd.qcut(rfm['F'].rank(method='first'),q=4,labels=[1,2,3,4])
# 转换成整数方便对比
rfm['R_score']=rfm['R_score'].astype(int)
rfm['F_score'] = rfm['F_score'].astype(int)

# 用户分层
# 核心客户： 最近刚买过，且买得很多。策略： 维持现状，发新品通知。
#
# 保持客户： 买得很多，但很久没来了。策略： 唤醒分析，发大额限时折扣。
#
# 潜在客户： 最近刚买，但买得不多。策略： 交叉销售，推荐相关商品。
#
# 流失客户： 很久没买，且买得很少。策略： 成本考虑，减少骚扰，偶尔

# 查看每一类用户有多少人


def user_label(a):
    if a['R_score'] >2 and a['F_score']>2:
        return '核心客户'
    elif a['R_score'] <= 2 <= a['F_score']:
        return '保持客户'
    elif a['F_score']>=2 and a['R_score']>=2:
        return '潜在客户'
    else:
        return '流失客户'

rfm['用户分层']=rfm.apply(user_label, axis=1)

print(rfm['用户分层'].value_counts())





# 2. 统计各层级人数
level_counts = rfm['用户分层'].value_counts()

# 3. 绘制饼图
plt.figure(figsize=(7, 7))
plt.pie(level_counts, labels=level_counts.index, autopct='%1.1f%%', startangle=140, colors=['#ff9999','#66b3ff','#99ff99','#ffcc99'])

plt.title('用户价值分层占比图')
plt.show()

# 4. 打印出最终的人数统计，我们要用到这些数字写简历
print(level_counts)
print(f"付费用户总数：{len(rfm)}")













