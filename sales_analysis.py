import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
matplotlib.rcParams['axes.unicode_minus'] = False

np.random.seed(42)
random.seed(42)

salespeople = [f'S{str(i).zfill(3)}' for i in range(1, 11)]
customers = [f'C{str(i).zfill(4)}' for i in range(1, 51)]
products = ['产品A', '产品B', '产品C', '产品D', '产品E']
regions = ['华东', '华北', '华南', '西南', '华中']

start_date = datetime(2024, 9, 1)
end_date = datetime(2025, 2, 28)

def random_date(start, end):
    delta = end - start
    random_days = random.randint(0, delta.days)
    return start + timedelta(days=random_days)

n_records = 500
data = []

for _ in range(n_records):
    record = {
        '销售员ID': random.choice(salespeople),
        '客户ID': random.choice(customers),
        '产品名称': random.choice(products),
        '销售数量': random.randint(1, 100),
        '单价': round(random.uniform(50, 500), 2),
        '销售日期': random_date(start_date, end_date),
        '客户区域': random.choice(regions)
    }
    data.append(record)

df = pd.DataFrame(data)
df = df.sort_values('销售日期').reset_index(drop=True)

print("=" * 60)
print("原始销售数据（前10条）")
print("=" * 60)
print(df.head(10).to_string())
print(f"\n数据总记录数: {len(df)}")

df['销售额'] = df['销售数量'] * df['单价']

print("\n" + "=" * 60)
print("数据处理：计算销售额后的数据（前10条）")
print("=" * 60)
print(df.head(10).to_string())

df['月份'] = df['销售日期'].dt.to_period('M')

monthly_sales = df.groupby('月份').agg({
    '销售额': 'sum',
    '销售数量': 'sum',
    '销售员ID': 'count'
}).rename(columns={'销售员ID': '订单数'})

monthly_sales['平均订单金额'] = (monthly_sales['销售额'] / monthly_sales['订单数']).round(2)

print("\n" + "=" * 60)
print("月度销售额汇总表")
print("=" * 60)
print(monthly_sales.to_string())

region_sales = df.groupby('客户区域')['销售额'].sum().sort_values(ascending=False)
total_sales = region_sales.sum()
region_ratio = (region_sales / total_sales * 100).round(2)

region_summary = pd.DataFrame({
    '销售额': region_sales,
    '占比(%)': region_ratio
})

print("\n" + "=" * 60)
print("各区域销售额占比")
print("=" * 60)
print(region_summary.to_string())
print(f"\n总销售额: {total_sales:,.2f} 元")

salesperson_sales = df.groupby('销售员ID')['销售额'].sum().sort_values(ascending=False)
top3_salespeople = salesperson_sales.head(3)

top3_contribution = (top3_salespeople / total_sales * 100).round(2)

top3_summary = pd.DataFrame({
    '销售额': top3_salespeople,
    '贡献度(%)': top3_contribution
})

print("\n" + "=" * 60)
print("销售额 Top3 销售员")
print("=" * 60)
print(top3_summary.to_string())
print(f"\nTop3 销售员合计贡献度: {top3_contribution.sum():.2f}%")

print("\n" + "=" * 60)
print("可视化图表生成中...")
print("=" * 60)

fig, axes = plt.subplots(1, 2, figsize=(16, 6))

ax1 = axes[0]
months = [str(m) for m in monthly_sales.index]
sales_values = monthly_sales['销售额'].values / 10000
ax1.plot(months, sales_values, marker='o', linewidth=2, markersize=8, color='#2E86AB')
ax1.fill_between(months, sales_values, alpha=0.3, color='#2E86AB')
ax1.set_title('月度销售额趋势', fontsize=14, fontweight='bold')
ax1.set_xlabel('月份', fontsize=12)
ax1.set_ylabel('销售额（万元）', fontsize=12)
ax1.grid(True, linestyle='--', alpha=0.7)
for i, (x, y) in enumerate(zip(months, sales_values)):
    ax1.annotate(f'{y:.1f}万', (x, y), textcoords="offset points", 
                 xytext=(0, 10), ha='center', fontsize=9)
ax1.set_ylim(0, max(sales_values) * 1.2)

ax2 = axes[1]
funnel_data = []

region_top = df.groupby('客户区域')['销售额'].sum().sort_values(ascending=False).head(3)
for region in region_top.index:
    region_total = region_top[region]
    product_top = df[df['客户区域'] == region].groupby('产品名称')['销售额'].sum().sort_values(ascending=False).head(2)
    for product in product_top.index:
        product_total = product_top[product]
        salesperson_top = df[(df['客户区域'] == region) & (df['产品名称'] == product)].groupby('销售员ID')['销售额'].sum().sort_values(ascending=False).head(1)
        for salesperson in salesperson_top.index:
            sp_total = salesperson_top[salesperson]
            funnel_data.append({
                '层级': f'{region}→{product}→{salesperson}',
                '销售额': sp_total / 10000,
                '区域': region,
                '产品': product,
                '销售员': salesperson
            })

funnel_df = pd.DataFrame(funnel_data).sort_values('销售额', ascending=False).head(8)

colors = plt.cm.Blues(np.linspace(0.3, 0.9, len(funnel_df)))[::-1]
y_positions = range(len(funnel_df))
max_sales = funnel_df['销售额'].max()

for i, (idx, row) in enumerate(funnel_df.iterrows()):
    width = row['销售额'] / max_sales
    left = (1 - width) / 2
    rect = plt.Rectangle((left, i), width, 0.8, facecolor=colors[i], edgecolor='white', linewidth=2)
    ax2.add_patch(rect)
    ax2.text(0.5, i + 0.4, f"{row['层级']}\n{row['销售额']:.1f}万元", 
             ha='center', va='center', fontsize=9, fontweight='bold', color='white')

ax2.set_xlim(0, 1)
ax2.set_ylim(0, len(funnel_df))
ax2.set_title('销售漏斗：区域→产品→销售员', fontsize=14, fontweight='bold')
ax2.axis('off')

plt.tight_layout()
plt.savefig('sales_visualization.png', dpi=150, bbox_inches='tight', facecolor='white')
plt.show()

print("\n图表已保存至: sales_visualization.png")

print("\n" + "=" * 60)
print("可视化方案说明")
print("=" * 60)

print("""
【一、折线图展示「月度销售额趋势」】

适用场景：
1. 时间序列分析：展示连续6个月的销售变化，清晰呈现上升、下降或波动趋势
2. 季节性分析：识别销售旺季和淡季，如节假日促销效果
3. 目标追踪：对比实际销售额与目标线，评估业绩完成情况
4. 预测参考：基于历史趋势预测未来销售走势

业务价值：
• 帮助管理层快速判断业务健康度（增长/下滑）
• 为制定销售策略和资源分配提供数据依据
• 及时发现异常波动，预警潜在问题
• 支持季度/年度业绩复盘和规划

【二、漏斗图展示「客户区域→产品→销售员」销售额分布】

适用场景：
1. 层级分析：展示从宏观（区域）到微观（销售员）的销售贡献结构
2. 资源配置：识别各层级的关键贡献者，优化资源投入
3. 问题诊断：发现销售薄弱环节（如某区域某产品销量低）
4. 绩效考核：量化各销售员在整体业务中的贡献度

业务价值：
• 直观呈现销售漏斗的"宽窄"，发现转化瓶颈
• 帮助识别高价值区域-产品-销售员组合
• 支持精准营销和差异化激励策略
• 为组织架构优化和人员调整提供依据

【图表组合建议】
折线图 + 漏斗图组合使用：
- 折线图回答"销售趋势如何？"
- 漏斗图回答"销售贡献来自哪里？"
两者结合可全面掌握销售业务的"趋势+结构"，支持科学决策。
""")

print("\n" + "=" * 60)
print("分析完成！")
print("=" * 60)
