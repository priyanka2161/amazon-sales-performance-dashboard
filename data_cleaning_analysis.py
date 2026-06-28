"""
Amazon Sales Performance Dashboard - Data Cleaning & EDA Script
Author: Senior Data Analyst
Target Dataset: Amazon Sale Report.csv (Kaggle)

This script is beginner-friendly and performs end-to-end data cleaning
and Exploratory Data Analysis (EDA) on the Amazon Sale Report dataset.
It handles formatting issues, duplicates, missing values, and exports 
a clean CSV file along with key charts for visualization.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings

# Suppress warnings for cleaner terminal output
warnings.filterwarnings('ignore')

# Set aesthetic style for visual plots
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

def load_dataset(file_path):
    """
    Step 1: Load the dataset.
    Handles potential encoding errors common with e-commerce transaction logs.
    """
    print("--- STEP 1: LOADING DATASET ---")
    if not os.path.exists(file_path):
        raise FileNotFoundError(
            f"Could not find the dataset at '{file_path}'. "
            "Please place 'Amazon Sale Report.csv' in the project folder or specify the correct path."
        )
    
    # Kaggle's Amazon Sale Report dataset often uses 'unicode_escape' encoding 
    # and might have mixed types which we handle with low_memory=False.
    df = pd.read_csv(file_path, encoding='unicode_escape', low_memory=False)
    print(f"Dataset successfully loaded! Dimensions: {df.shape[0]} rows, {df.shape[1]} columns.")
    return df

def clean_data(df):
    """
    Step 2: Clean the dataset column by column based on the business rules.
    """
    print("\n--- STEP 2: CLEANING DATASET ---")
    
    # 2.1 Strip any accidental whitespaces from column names
    df.columns = df.columns.str.strip()
    print("Column names cleaned of leading/trailing spaces.")
    
    # 2.2 Delete columns requested for removal
    columns_to_drop = ['index', 'Unnamed: 22', 'fulfilled-by']
    
    # Drop 'Sales Channel' if it contains only one value (usually 'Amazon.in')
    if 'Sales Channel' in df.columns:
        if df['Sales Channel'].nunique() == 1:
            columns_to_drop.append('Sales Channel')
            print("Dropped 'Sales Channel' (all values are Amazon.in).")
            
    # Drop 'ship-country' if it contains only one value (usually 'IN')
    if 'ship-country' in df.columns:
        if df['ship-country'].nunique() == 1:
            columns_to_drop.append('ship-country')
            print("Dropped 'ship-country' (all values are IN).")
            
    # Drop standard columns safely
    df = df.drop(columns=[col for col in columns_to_drop if col in df.columns], errors='ignore')
    print(f"Removed unnecessary columns. Remaining columns: {list(df.columns)}")
    
    # 2.3 Remove duplicate rows
    initial_rows = len(df)
    df = df.drop_duplicates()
    dropped_dupes = initial_rows - len(df)
    print(f"Removed {dropped_dupes} duplicate rows.")

    # 2.4 Handle Incorrect Data Types & Formatting
    
    # Convert 'Date' column to Datetime format
    # Standard formats can vary, so we parse with mixed format detection
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce', format='mixed')
        # Drop rows where dates couldn't be parsed (vital for time-series)
        df = df.dropna(subset=['Date'])
        print("Converted 'Date' column to datetime format.")

    # Convert 'ship-postal-code' to clean strings
    if 'ship-postal-code' in df.columns:
        # Cast to float first (to handle decimal representations), fill NaNs, then convert to int/string
        df['ship-postal-code'] = df['ship-postal-code'].fillna(0).astype(float).astype(int).astype(str)
        # Pad shorter postal codes to 6 digits (standard in India)
        df['ship-postal-code'] = df['ship-postal-code'].apply(lambda x: x.zfill(6) if x != '0' else 'Unknown')
        print("Standardized 'ship-postal-code' into clean 6-digit strings.")

    # Standardize 'B2B' column to strict Boolean type
    if 'B2B' in df.columns:
        df['B2B'] = df['B2B'].astype(bool)
        print("Standardized B2B column to Boolean type.")

    # 2.5 Handle Missing Values (Imputations)
    
    # For 'Courier Status': Missing values are usually for cancelled orders
    if 'Courier Status' in df.columns:
        df['Courier Status'] = df['Courier Status'].fillna('Unshipped')
        print("Filled missing values in 'Courier Status' with 'Unshipped'.")
        
    # For 'promotion-ids': Fill nulls with 'No Promotion'
    if 'promotion-ids' in df.columns:
        df['promotion-ids'] = df['promotion-ids'].fillna('No Promotion')
        print("Filled missing values in 'promotion-ids' with 'No Promotion'.")
        
    # For 'Amount': If missing and Order Status is Cancelled, amount is 0.
    # Otherwise, impute with the median amount for that specific product Category.
    if 'Amount' in df.columns:
        # Step 1: Set cancelled orders to 0 if they are missing amounts
        df.loc[(df['Amount'].isnull()) & (df['Status'].str.contains('Cancelled|Rejected', case=False, na=False)), 'Amount'] = 0.0
        
        # Step 2: Impute remaining null amounts with median of category
        median_amounts = df.groupby('Category')['Amount'].transform('median')
        df['Amount'] = df['Amount'].fillna(median_amounts)
        
        # Step 3: Impute any remaining nulls (in case entire category was null) with overall median
        df['Amount'] = df['Amount'].fillna(df['Amount'].median())
        print("Imputed missing transaction 'Amount' values using median imputation.")

    # 2.6 Standardize categorical text casing
    for text_col in ['Status', 'Fulfilment', 'ship-service-level', 'Category', 'ship-city', 'ship-state']:
        if text_col in df.columns:
            df[text_col] = df[text_col].astype(str).str.strip().str.title()
            
    # Standardize State Names (common issue in Indian e-commerce data)
    state_mapping = {
        'Nl': 'Nagaland', 'Pb': 'Punjab', 'Orissa': 'Odisha', 'Rajsthan': 'Rajasthan',
        'Rj': 'Rajasthan', 'Ap': 'Andhra Pradesh', 'Ts': 'Telangana', 'Tn': 'Tamil Nadu',
        'Del': 'Delhi', 'Mp': 'Madhya Pradesh', 'Up': 'Uttar Pradesh', 'Hr': 'Haryana'
    }
    if 'ship-state' in df.columns:
        df['ship-state'] = df['ship-state'].replace(state_mapping)
        print("Normalized and standardized e-commerce state names.")
        
    print(f"Data cleaning complete! Final shape: {df.shape[0]} rows, {df.shape[1]} columns.")
    return df

def generate_eda_and_plots(df, output_dir):
    """
    Step 3: Perform EDA and save visual insight charts.
    """
    print("\n--- STEP 3: PERFORMING EXPLORATORY DATA ANALYSIS (EDA) ---")
    os.makedirs(output_dir, exist_ok=True)
    
    # --- KPI CALCULATIONS ---
    total_sales = df['Amount'].sum()
    total_orders = df['Order ID'].nunique()
    total_qty = df['Qty'].sum()
    avg_order_val = total_sales / total_orders if total_orders > 0 else 0
    cancelled_orders = df[df['Status'].str.contains('Cancelled', case=False, na=False)]['Order ID'].nunique()
    cancellation_rate = (cancelled_orders / total_orders) * 100 if total_orders > 0 else 0
    
    print(f"KPI - Total Sales (INR): \u20B9{total_sales:,.2f}")
    print(f"KPI - Total Orders: {total_orders:,}")
    print(f"KPI - Total Quantity Sold: {total_qty:,}")
    print(f"KPI - Average Order Value (AOV): \u20B9{avg_order_val:,.2f}")
    print(f"KPI - Order Cancellation Rate: {cancellation_rate:.2f}%")
    
    # --- PLOT 1: Monthly Sales Revenue Trend ---
    df['YearMonth'] = df['Date'].dt.to_period('M')
    monthly_sales = df.groupby('YearMonth')['Amount'].sum().reset_index()
    monthly_sales['YearMonth'] = monthly_sales['YearMonth'].astype(str)
    
    plt.figure()
    sns.lineplot(data=monthly_sales, x='YearMonth', y='Amount', marker='o', color='#34495e', linewidth=2.5)
    plt.title('Monthly Sales Trend (INR)', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Month', fontsize=12)
    plt.ylabel('Total Sales (\u20B9)', fontsize=12)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'monthly_sales_trend.png'))
    plt.close()
    print("Saved: monthly_sales_trend.png")

    # --- PLOT 2: Top Product Categories by Revenue ---
    category_sales = df.groupby('Category')['Amount'].sum().sort_values(ascending=False).reset_index()
    
    plt.figure()
    sns.barplot(data=category_sales, x='Amount', y='Category', palette='crest_r')
    plt.title('Product Category Revenue Breakdown', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Total Revenue (\u20B9)', fontsize=12)
    plt.ylabel('Category', fontsize=12)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'revenue_by_category.png'))
    plt.close()
    print("Saved: revenue_by_category.png")

    # --- PLOT 3: Order Status Distribution ---
    status_counts = df['Status'].value_counts().head(5) # Top 5 statuses for clarity
    
    plt.figure()
    plt.pie(status_counts, labels=status_counts.index, autopct='%1.1f%%', startangle=140, 
            colors=['#2ecc71', '#e74c3c', '#f1c40f', '#3498db', '#9b59b6'])
    plt.title('Order Status Distribution (Top 5)', fontsize=14, fontweight='bold', pad=15)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'order_status_distribution.png'))
    plt.close()
    print("Saved: order_status_distribution.png")

    # --- PLOT 4: Top 10 States by Sales Volume ---
    state_sales = df.groupby('ship-state')['Amount'].sum().sort_values(ascending=False).head(10).reset_index()
    
    plt.figure()
    sns.barplot(data=state_sales, x='Amount', y='ship-state', palette='viridis')
    plt.title('Top 10 Indian States by Sales Revenue', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Total Sales (\u20B9)', fontsize=12)
    plt.ylabel('Ship State', fontsize=12)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'top_states_sales.png'))
    plt.close()
    print("Saved: top_states_sales.png")

def main():
    # Define folder paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, 'data')
    visuals_dir = os.path.join(base_dir, 'visuals')
    
    # Paths for files
    raw_data_path = os.path.join(data_dir, 'Amazon Sale Report.csv')
    cleaned_data_path = os.path.join(data_dir, 'amazon_sales_cleaned.csv')
    
    # Create folders if they don't exist
    os.makedirs(data_dir, exist_ok=True)
    os.makedirs(visuals_dir, exist_ok=True)
    
    try:
        # Load, Clean, and Analyze
        df_raw = load_dataset(raw_data_path)
        df_clean = clean_data(df_raw)
        
        # Export Clean CSV for SQL and Power BI
        df_clean.to_csv(cleaned_data_path, index=False)
        print(f"\nSaved Cleaned Dataset to: '{cleaned_data_path}'")
        
        # Generate Visuals
        generate_eda_and_plots(df_clean, visuals_dir)
        print("\nExploratory Data Analysis and Cleaning Process Completed Successfully!")
        
    except FileNotFoundError as e:
        print(f"\n[ERROR]: {e}")
        print("Note: To run the script, please copy the 'Amazon Sale Report.csv' file to the following path:")
        print(f" -> '{raw_data_path}'")
        print("Then run the script again.")
    except Exception as ex:
        print(f"\n[ERROR UNEXPECTED]: {ex}")

if __name__ == '__main__':
    main()
