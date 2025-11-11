import pandas as pd
import numpy as np
from datetime import datetime

# ============================================
# LOAD DATA
# ============================================
print("Loading data...")
df = pd.read_csv('cosmetics_sales_data.csv')
print(f"✓ Loaded {len(df):,} rows")

# ============================================
# RENAME COLUMNS (Remove spaces, standardize)
# ============================================
print("\nStandardizing column names...")
df = df.rename(columns={
    'Sales Person': 'sales_person',
    'Country': 'country',
    'Product': 'product_name',
    'Date': 'date',
    'Amount ($)': 'revenue',
    'Boxes Shipped': 'quantity'
})
print("✓ Columns renamed")

# ============================================
# PROCESS DATE
# ============================================
print("\nProcessing dates...")
df['date'] = pd.to_datetime(df['date'])
df['year'] = df['date'].dt.year
df['month'] = df['date'].dt.month
df['month_name'] = df['date'].dt.strftime('%B')
df['quarter'] = 'Q' + df['date'].dt.quarter.astype(str)
df['year_month'] = df['date'].dt.strftime('%Y-%m')
df['day_of_week'] = df['date'].dt.day_name()
df['week_number'] = df['date'].dt.isocalendar().week

print(f"✓ Date range: {df['date'].min().date()} to {df['date'].max().date()}")

# ============================================
# CREATE PRODUCT CATEGORIES - FIXED VERSION
# ============================================
print("\nCreating product categories...")

# COMPLETE category mapping - FIXED
category_mapping = {
    'Aloe Vera Gel': 'Moisturizers',
    'Body Butter Cream': 'Body Care',
    'Salicylic Acid Cleanser': 'Cleansers',
    'Rose Water Toner': 'Toners',
    'Niacinamide Toner': 'Toners',
    'Hydrating Face Serum': 'Serums',
    'Anti-Aging Serum': 'Serums',
    'Hair Repair Oil': 'Hair Care',
    'Tea Tree Moisturizer': 'Moisturizers',
    'Vitamin C Cream': 'Moisturizers',
    'SPF 50 Sunscreen': 'Sun Care',
    'Face Sheet Masks': 'Masks & Treatments',
    'Lip Balm Pack': 'Lip Care',
    'Under Eye Cream': 'Specialty Care',
    'Charcoal Face Wash': 'Cleansers'
}

df['category'] = df['product_name'].map(category_mapping)

# Check if any products didn't match
unmapped = df[df['category'].isna()]['product_name'].unique()
if len(unmapped) > 0:
    print(f"⚠️ Products without category: {unmapped}")
    df['category'] = df['category'].fillna('Other')

print(f"✓ Categories created: {df['category'].unique()}")

# ============================================
# CREATE REGIONS FROM COUNTRIES - FIXED VERSION
# ============================================
print("\nCreating regions...")

region_mapping = {
    'USA': 'North America',
    'Canada': 'North America',
    'UK': 'Europe',
    'Australia': 'Oceania',
    'New Zealand': 'Oceania',
    'India': 'South Asia'
}

df['region'] = df['country'].map(region_mapping)
print(f"✓ Regions: {df['region'].unique()}")

# ============================================
# ADD SALES CHANNELS - FIXED VERSION
# ============================================
print("\nAdding sales channels...")

# DETERMINISTIC channel assignment - FIXED
def assign_channel(quantity, country):
    if quantity >= 400:
        return 'Wholesale'
    elif quantity >= 250:
        if country in ['USA', 'Canada']:
            return 'Department Store'
        else:
            return 'Premium Retail'
    elif quantity >= 100:
        return 'Beauty Retailer'
    else:
        return 'Online'

df['sales_channel'] = df.apply(lambda row: assign_channel(row['quantity'], row['country']), axis=1)
print(f"✓ Channels: {df['sales_channel'].unique()}")

# ============================================
# ADD PRICE TIERS
# ============================================
print("\nCalculating price per unit and tiers...")

df['unit_price'] = (df['revenue'] / df['quantity']).round(2)

df['price_tier'] = pd.cut(
    df['unit_price'],
    bins=[0, 15, 25, 40, float('inf')],
    labels=['Budget', 'Mid-Range', 'Premium', 'Luxury']
)

print(f"✓ Price range: ${df['unit_price'].min():.2f} - ${df['unit_price'].max():.2f}")

# ============================================
# ADD PROFIT METRICS - NEW BUSINESS METRICS
# ============================================
print("\nAdding profit metrics...")

# Simulate cost and profit data
np.random.seed(42)
df['cost_of_goods'] = (df['revenue'] * np.random.uniform(0.3, 0.6, len(df))).round(2)
df['gross_profit'] = df['revenue'] - df['cost_of_goods']
df['profit_margin'] = (df['gross_profit'] / df['revenue'] * 100).round(1)

print(f"✓ Average profit margin: {df['profit_margin'].mean():.1f}%")

# ============================================
# ADD BUDGET/FORECAST
# ============================================
print("\nAdding budget column...")

# Budget varies by channel
df['budget_factor'] = df['sales_channel'].map({
    'Online': np.random.uniform(0.95, 1.05),
    'Beauty Retailer': np.random.uniform(0.92, 1.08),
    'Premium Retail': np.random.uniform(0.92, 1.08),
    'Department Store': np.random.uniform(0.90, 1.10),
    'Wholesale': np.random.uniform(0.88, 1.12)
})

df['budget'] = (df['revenue'] * np.random.uniform(0.92, 1.08, size=len(df))).round(2)
df['budget_variance'] = df['revenue'] - df['budget']
df['budget_variance_pct'] = ((df['revenue'] - df['budget']) / df['budget'] * 100).round(2)

print(f"✓ Total Budget: ${df['budget'].sum():,.2f}")

# ============================================
# ADD CUSTOMER SEGMENT (Based on order size)
# ============================================
print("\nAdding customer segments...")

def assign_segment(revenue):
    if revenue >= 15000:
        return 'Enterprise'
    elif revenue >= 8000:
        return 'Professional'
    elif revenue >= 4000:
        return 'Small Business'
    else:
        return 'Individual'

df['customer_segment'] = df['revenue'].apply(assign_segment)
print(f"✓ Segments: {df['customer_segment'].unique()}")

# ============================================
# ADD SALES PERSON PERFORMANCE TIERS - NEW
# ============================================
print("\nAdding sales person performance tiers...")

sales_performance = df.groupby('sales_person')['revenue'].sum().reset_index()
sales_performance['performance_tier'] = pd.qcut(sales_performance['revenue'], 3, 
                                               labels=['Junior', 'Mid-Level', 'Top Performer'])
df = df.merge(sales_performance[['sales_person', 'performance_tier']], on='sales_person')

print(f"✓ Performance tiers added")

# ============================================
# ADD SEASONALITY ANALYSIS - NEW
# ============================================
print("\nAdding seasonal analysis...")

df['season'] = df['month'].map({
    12: 'Winter', 1: 'Winter', 2: 'Winter',
    3: 'Spring', 4: 'Spring', 5: 'Spring', 
    6: 'Summer', 7: 'Summer', 8: 'Summer',
    9: 'Fall', 10: 'Fall', 11: 'Fall'
})

print(f"✓ Seasons: {df['season'].unique()}")

# ============================================
# ADD TRANSACTION ID
# ============================================
df['transaction_id'] = ['TXN-' + str(i).zfill(5) for i in range(1, len(df) + 1)]

# ============================================
# ADD TABLEAU-FRIENDLY HIERARCHIES - NEW
# ============================================
print("\nAdding Tableau hierarchies...")

df['country_region'] = df['country'] + ' - ' + df['region']
df['product_hierarchy'] = df['category'] + ' - ' + df['product_name']

# ============================================
# ADD PERFORMANCE FLAGS
# ============================================
print("\nAdding performance indicators...")

# Flag top performing products
product_revenue = df.groupby('product_name')['revenue'].sum().sort_values(ascending=False)
top_5_products = product_revenue.head(5).index.tolist()
df['is_top_product'] = df['product_name'].isin(top_5_products)

# Flag high-value transactions
df['is_high_value'] = df['revenue'] >= df['revenue'].quantile(0.75)
df['is_large_order'] = df['quantity'] > df['quantity'].median()
df['is_profitable'] = df['profit_margin'] > 30

print("✓ Performance flags added")

# ============================================
# DATA VALIDATION - NEW
# ============================================
print("\n" + "="*60)
print("DATA QUALITY CHECKS")
print("="*60)
print(f"Missing values per column:")
print(df.isnull().sum())
print(f"\nDuplicate transactions: {df.duplicated().sum()}")
print(f"Negative revenue values: {(df['revenue'] < 0).sum()}")
print(f"Zero quantity orders: {(df['quantity'] == 0).sum()}")

# ============================================
# FINAL DATA QUALITY CHECK
# ============================================
print("\n" + "="*60)
print("DATA PREPARATION SUMMARY")
print("="*60)
print(f"Total Transactions: {len(df):,}")
print(f"Date Range: {df['date'].min().date()} to {df['date'].max().date()}")
print(f"Total Revenue: ${df['revenue'].sum():,.2f}")
print(f"Total Profit: ${df['gross_profit'].sum():,.2f}")
print(f"Average Margin: {df['profit_margin'].mean():.1f}%")
print(f"Total Budget: ${df['budget'].sum():,.2f}")
print(f"Budget Variance: ${df['budget_variance'].sum():,.2f}")
print(f"Average Transaction: ${df['revenue'].mean():,.2f}")
print(f"Total Boxes Shipped: {df['quantity'].sum():,}")

print(f"\n📊 BREAKDOWN:")
print(f"  Categories: {df['category'].nunique()} - {', '.join(df['category'].unique())}")
print(f"  Channels: {df['sales_channel'].nunique()} - {', '.join(df['sales_channel'].unique())}")
print(f"  Regions: {df['region'].nunique()} - {', '.join(df['region'].unique())}")
print(f"  Countries: {df['country'].nunique()}")
print(f"  Products: {df['product_name'].nunique()}")
print(f"  Sales Reps: {df['sales_person'].nunique()}")

print(f"\n💰 TOP 5 PRODUCTS BY REVENUE:")
top_products = df.groupby('product_name')['revenue'].sum().sort_values(ascending=False).head()
for product, revenue in top_products.items():
    print(f"  {product}: ${revenue:,.2f}")

print(f"\n📈 REVENUE BY CHANNEL:")
channel_revenue = df.groupby('sales_channel')['revenue'].sum().sort_values(ascending=False)
for channel, revenue in channel_revenue.items():
    pct = (revenue / df['revenue'].sum() * 100)
    print(f"  {channel}: ${revenue:,.2f} ({pct:.1f}%)")

print(f"\n🌍 REVENUE BY REGION:")
region_revenue = df.groupby('region')['revenue'].sum().sort_values(ascending=False)
for region, revenue in region_revenue.items():
    pct = (revenue / df['revenue'].sum() * 100)
    print(f"  {region}: ${revenue:,.2f} ({pct:.1f}%)")

# ============================================
# REORDER COLUMNS FOR TABLEAU - NEW
# ============================================
print("\nReordering columns for Tableau...")

column_order = [
    'transaction_id', 'date', 'year', 'quarter', 'month', 'month_name', 'season',
    'sales_person', 'performance_tier',
    'country', 'region', 'country_region',
    'product_name', 'category', 'product_hierarchy', 
    'sales_channel', 'customer_segment', 'price_tier',
    'quantity', 'unit_price', 'revenue', 
    'cost_of_goods', 'gross_profit', 'profit_margin',
    'budget', 'budget_variance', 'budget_variance_pct',
    'is_top_product', 'is_high_value', 'is_large_order', 'is_profitable'
]

df = df[column_order]

# ============================================
# EXPORT
# ============================================
output_file = 'cosmetics_sales_tableau_ready.csv'
df.to_csv(output_file, index=False, encoding='utf-8')

print("\n" + "="*60)
print("✅ DATA EXPORT COMPLETE")
print("="*60)
print(f"File saved: {output_file}")
print(f"Rows: {len(df):,}")
print(f"Columns: {len(df.columns)}")
print(f"\nColumns included:")
for col in sorted(df.columns):
    print(f"  • {col}")

print("\n🎉 Ready to import into Tableau!")