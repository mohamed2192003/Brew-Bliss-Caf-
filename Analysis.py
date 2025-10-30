import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st

pd.set_option('display.max_columns', None)
sns.set(style="whitegrid")

file_path = "F:/Freelance/Brew Bliss Café/01K8G2V05B19FP7HST16NM3FY3.xlsx"
df = pd.read_excel(file_path)

print("\n=== Dataset Overview ===")
print(df.head(), "\n")
print("Shape:", df.shape)

df['Date'] = pd.to_datetime(df['Date'])
df = df.dropna(subset=['Revenue', 'Ad Spend'])

df['Profit'] = df['Revenue'] - df['Ad Spend']
df['ROI'] = (df['Revenue'] - df['Ad Spend']) / df['Ad Spend']
df['Conversion Rate'] = df['Conversions'] / df['Ad Spend']

desc_stats = df[['Revenue', 'Ad Spend', 'Profit', 'ROI', 'Conversion Rate']].describe()

channel_perf = df.groupby('Marketing Channel')[['Revenue', 'Profit', 'ROI']].mean().sort_values(by='Profit', ascending=False)
cust_rev = df.groupby('Customer Type')['Revenue'].mean().to_frame('Avg Revenue')
cat_summary = df.groupby('Category')[['Revenue', 'Profit']].sum()
service_roi = df.groupby('Service Type')['ROI'].mean().to_frame('Avg ROI')

plt.figure(figsize=(10,6))
sns.barplot(data=channel_perf.reset_index(), x='Marketing Channel', y='Revenue', palette='viridis')
plt.title('Average Revenue by Marketing Channel')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

plt.figure(figsize=(8,5))
sns.boxplot(data=df, x='Service Type', y='ROI', palette='coolwarm')
plt.title('ROI Distribution by Service Type')
plt.tight_layout()
plt.show()

plt.figure(figsize=(6,4))
sns.barplot(x=cust_rev.index, y=cust_rev['Avg Revenue'], palette='pastel')
plt.title('Average Revenue by Customer Type')
plt.tight_layout()
plt.show()

plt.figure(figsize=(10,6))
df_grouped = df.groupby('Date')[['Revenue', 'Ad Spend']].sum().reset_index()
plt.plot(df_grouped['Date'], df_grouped['Revenue'], label='Revenue', linewidth=2)
plt.plot(df_grouped['Date'], df_grouped['Ad Spend'], label='Ad Spend', linewidth=2)
plt.legend()
plt.title('Revenue and Ad Spend Over Time')
plt.tight_layout()
plt.show()

print("\n=== Quick Insights ===")
top_channel = channel_perf['Profit'].idxmax()
top_service = service_roi['Avg ROI'].idxmax()
top_customer = cust_rev['Avg Revenue'].idxmax()
top_category = cat_summary['Profit'].idxmax()

print(f"- 🏆 Best Performing Marketing Channel: {top_channel}")
print(f"- 💼 Highest ROI Service Type: {top_service}")
print(f"- 👥 Most Valuable Customer Type: {top_customer}")
print(f"- ☕ Main Profit Category: {top_category}")

print("""
💡 Recommendations:
1. Focus marketing efforts on top-performing channels during commuter hours.
2. Bundle high-ROI service types in morning offers (e.g., 'Premium Coffee Combo').
3. Implement loyalty programs targeting returning customers.
4. Monitor ROI trends weekly to optimize ad spend allocation.
5. Leverage social media engagement to convert new to returning buyers.
""")

output_file = "cafe_sales_analysis_new.xlsx"
with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
    df.to_excel(writer, index=False, sheet_name='Cleaned_Data')
    desc_stats.to_excel(writer, sheet_name='Descriptive_Stats')
    channel_perf.to_excel(writer, sheet_name='Channel_Performance')
    cust_rev.to_excel(writer, sheet_name='Customer_Revenue')
    cat_summary.to_excel(writer, sheet_name='Category_Summary')
    service_roi.to_excel(writer, sheet_name='Service_ROI')

print(f"\n✅ All results saved successfully to '{output_file}'")


st.set_page_config(page_title="Café Sales Dashboard", layout="wide")
st.title("☕ Café Sales & Marketing Dashboard")
st.markdown("Analyze revenue, profit, ROI, and customer trends to optimize sales — especially for morning commuters!")

@st.cache_data
def load_data():
    df = pd.read_excel("cafe_sales_analysis_new.xlsx", sheet_name="Cleaned_Data")
    df['Date'] = pd.to_datetime(df['Date'])
    return df

df = load_data()

st.sidebar.header("🔍 Filters")
channels = st.sidebar.multiselect("Marketing Channel", df['Marketing Channel'].unique(), default=df['Marketing Channel'].unique())
services = st.sidebar.multiselect("Service Type", df['Service Type'].unique(), default=df['Service Type'].unique())
date_range = st.sidebar.date_input("Date Range", [df['Date'].min(), df['Date'].max()])

filtered = df[
    (df['Marketing Channel'].isin(channels)) &
    (df['Service Type'].isin(services)) &
    (df['Date'].between(pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])))
]

st.sidebar.markdown("---")
st.sidebar.write(f"**Records Shown:** {len(filtered)}")

total_rev = filtered['Revenue'].sum()
total_profit = filtered['Profit'].sum()
avg_roi = filtered['ROI'].mean()
top_channel = filtered.groupby('Marketing Channel')['Profit'].mean().idxmax()

col1, col2, col3, col4 = st.columns(4)
col1.metric("💰 Total Revenue", f"${total_rev:,.0f}")
col2.metric("📈 Total Profit", f"${total_profit:,.0f}")
col3.metric("📊 Average ROI", f"{avg_roi:.2f}")
col4.metric("🏆 Top Channel", top_channel)

st.markdown("---")

sns.set(style="whitegrid")

st.subheader("📊 Average Revenue by Marketing Channel")
fig1, ax1 = plt.subplots(figsize=(8,5))
channel_perf = filtered.groupby('Marketing Channel')['Revenue'].mean().sort_values(ascending=False)
sns.barplot(x=channel_perf.index, y=channel_perf.values, palette="viridis", ax=ax1)
ax1.set_ylabel("Average Revenue")
st.pyplot(fig1)

st.subheader("💼 ROI Distribution by Service Type")
fig2, ax2 = plt.subplots(figsize=(8,5))
sns.boxplot(data=filtered, x='Service Type', y='ROI', palette='coolwarm', ax=ax2)
st.pyplot(fig2)

st.subheader("📅 Revenue & Ad Spend Trend")
fig3, ax3 = plt.subplots(figsize=(10,5))
trend = filtered.groupby('Date')[['Revenue','Ad Spend']].sum().reset_index()
sns.lineplot(data=trend, x='Date', y='Revenue', label='Revenue', linewidth=2, ax=ax3)
sns.lineplot(data=trend, x='Date', y='Ad Spend', label='Ad Spend', linewidth=2, ax=ax3)
ax3.legend()
st.pyplot(fig3)

st.subheader("👥 Revenue Share by Customer Type")
fig4, ax4 = plt.subplots(figsize=(5,5))
cust_share = filtered.groupby('Customer Type')['Revenue'].sum()
ax4.pie(cust_share, labels=cust_share.index, autopct='%1.1f%%', colors=['#66c2a5','#fc8d62'], startangle=90)
ax4.set_title("Customer Type Share")
st.pyplot(fig4)

st.markdown("---")

st.subheader("🧠 Insights & Recommendations")

top_service = filtered.groupby('Service Type')['ROI'].mean().idxmax()
top_customer = filtered.groupby('Customer Type')['Revenue'].mean().idxmax()
top_category = filtered.groupby('Category')['Profit'].sum().idxmax()

st.markdown(f"""
**Key Insights:**
- 🏆 **Top Marketing Channel:** {top_channel} — delivers the highest average profit.  
- 💼 **Best Service Type:** {top_service} — achieves the highest ROI.  
- 👥 **Most Valuable Customer Type:** {top_customer}.  
- ☕ **Main Profit Category:** {top_category}.  

**Recommendations:**
1. Focus ad spend on **{top_channel}** campaigns during morning hours.  
2. Promote **{top_service}** packages with commuter-focused deals.  
3. Launch loyalty incentives for **{top_customer}**.  
4. Review ad performance weekly to optimize ROI.
""")

st.success("✅ Dashboard updated successfully with current filters!")