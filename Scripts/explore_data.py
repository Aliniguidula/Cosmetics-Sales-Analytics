import pandas as pd

# Load the data
df = pd.read_csv('cosmetics_sales_data.csv')

# Explore structure
print("="*60)
print("COLUMNS:")
print("="*60)
print(df.columns.tolist())
print("\n")

print("="*60)
print("FIRST 5 ROWS:")
print("="*60)
print(df.head())
print("\n")

print("="*60)
print("DATA TYPES:")
print("="*60)
print(df.dtypes)
print("\n")

print("="*60)
print("BASIC STATISTICS:")
print("="*60)
print(df.describe())
print("\n")

print("="*60)
print("MISSING VALUES:")
print("="*60)
print(df.isnull().sum())
print("\n")

print("="*60)
print("UNIQUE VALUES IN KEY COLUMNS:")
print("="*60)
# Check unique values in object columns
for col in df.columns:
    if df[col].dtype == 'object':
        print(f"\n{col}:")
        print(f"  Unique values: {df[col].nunique()}")
        if df[col].nunique() < 20:
            print(f"  Top values:")
            print(df[col].value_counts().head())

# Check date range if date column exists
date_cols = [col for col in df.columns if 'date' in col.lower()]
if date_cols:
    print("\n" + "="*60)
    print("DATE INFORMATION:")
    print("="*60)
    for date_col in date_cols:
        try:
            df[date_col] = pd.to_datetime(df[date_col])
            print(f"\n{date_col}:")
            print(f"  Range: {df[date_col].min()} to {df[date_col].max()}")
            print(f"  Days: {(df[date_col].max() - df[date_col].min()).days}")
        except:
            print(f"  Could not parse as date")