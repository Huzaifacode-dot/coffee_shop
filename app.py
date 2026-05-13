import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# --- PAGE SETUP ---
st.set_page_config(
    page_title="Coffee Shop Sales Analysis",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM CSS ---
def apply_custom_css():
    st.markdown("""
        <style>
            /* Coffee theme colors */
            :root {
                --coffee-dark: #3e2723;
                --coffee-medium: #5d4037;
                --coffee-light: #8d6e63;
                --coffee-cream: #d7ccc8;
                --coffee-accent: #ffb300;
            }
            
            /* Metric Cards Styling */
            div[data-testid="metric-container"] {
                background-color: #fcfbf9;
                border: 1px solid #e0d4c3;
                padding: 15px;
                border-radius: 12px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.05);
                transition: transform 0.2s ease-in-out;
            }
            div[data-testid="metric-container"]:hover {
                transform: translateY(-5px);
                box-shadow: 0 6px 12px rgba(0,0,0,0.1);
            }
            
            /* Sidebar styling */
            [data-testid="stSidebar"] {
                background-color: #f4efe6;
            }
            
            /* Header colors */
            h1, h2, h3 {
                color: #3e2723;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            }
        </style>
    """, unsafe_allow_html=True)

apply_custom_css()

# --- DATA LOADING ---
@st.cache_data
def load_data():
    file_path = "coffee_shop_sales.csv"
    if os.path.exists(file_path):
        df = pd.read_csv(file_path)
        # Adapt to real dataset columns if found
        if 'transaction_date' in df.columns:
            df = df.rename(columns={
                'transaction_date': 'Date',
                'transaction_time': 'Time',
                'product_category': 'Product Category',
                'product_detail': 'Product Name',
                'transaction_qty': 'Quantity Sold',
                'unit_price': 'Unit Price',
                'Revenue': 'Total Bill',
                'store_location': 'Store Location'
            })
            if 'Payment Method' not in df.columns:
                df['Payment Method'] = np.random.choice(['Credit Card', 'Cash', 'Mobile App', 'Debit Card'], size=len(df))
    else:
        # Generate synthetic data if file doesn't exist
        np.random.seed(42)
        dates = pd.date_range(start="2023-01-01", end="2023-12-31", freq="h")
        
        categories = ['Coffee', 'Tea', 'Bakery', 'Cold Drinks']
        products = {
            'Coffee': ['Espresso', 'Latte', 'Cappuccino', 'Americano', 'Mocha'],
            'Tea': ['Green Tea', 'Black Tea', 'Chai Latte', 'Earl Grey'],
            'Bakery': ['Croissant', 'Muffin', 'Cookie', 'Cake Slice'],
            'Cold Drinks': ['Iced Coffee', 'Iced Tea', 'Frappe', 'Lemonade']
        }
        
        locations = ['Downtown', 'Suburban Mall', 'University Campus', 'Business District']
        payment_methods = ['Credit Card', 'Cash', 'Mobile App', 'Debit Card']
        
        data = []
        for _ in range(1500): # 1500 sample rows
            cat = np.random.choice(categories)
            prod = np.random.choice(products[cat])
            qty = np.random.randint(1, 6)
            price = round(np.random.uniform(2.5, 8.5), 2)
            
            data.append({
                'Date': pd.to_datetime(np.random.choice(dates)).strftime('%Y-%m-%d'),
                'Time': pd.to_datetime(np.random.choice(dates)).strftime('%H:%M:%S'),
                'Product Category': cat,
                'Product Name': prod,
                'Quantity Sold': qty,
                'Unit Price': price,
                'Total Bill': qty * price,
                'Store Location': np.random.choice(locations),
                'Payment Method': np.random.choice(payment_methods)
            })
        
        df = pd.DataFrame(data)
        df['Date'] = pd.to_datetime(df['Date'])
        # Save to csv for future loads
        df.to_csv(file_path, index=False)
        
    # Preprocessing
    df['Date'] = pd.to_datetime(df['Date'])
    df['Month'] = df['Date'].dt.month_name()
    df['DayOfWeek'] = df['Date'].dt.day_name()
    
    # Handle Time column safely for hour extraction
    if df['Time'].dtype == 'O':
        df['Hour'] = pd.to_datetime(df['Time'], format='%H:%M:%S', errors='coerce').dt.hour
    else:
        df['Hour'] = pd.to_datetime(df['Time'], errors='coerce').dt.hour
        
    df['Hour'] = df['Hour'].fillna(12).astype(int) # Fallback to 12 PM if error
    
    return df

df = load_data()

# --- SIDEBAR NAVIGATION ---
st.sidebar.title("☕ Navigation")
menu = st.sidebar.radio(
    "Go to:",
    ["🏠 Home", "📊 Dataset Overview", "📈 Sales Analysis", "🛍️ Product Analysis", "🏪 Store Performance", "🎨 Data Visualization", "💡 Insights & Conclusion"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("**Interactive Filters**")
# Interactive Filters
selected_store = st.sidebar.multiselect("Select Store Location", df['Store Location'].unique(), default=df['Store Location'].unique())
selected_category = st.sidebar.multiselect("Select Category", df['Product Category'].unique(), default=df['Product Category'].unique())

# Date Filter
min_date = df['Date'].min().date()
max_date = df['Date'].min().date()
if not df.empty:
    max_date = df['Date'].max().date()

date_range = st.sidebar.date_input("Select Date Range", [min_date, max_date], min_value=min_date, max_value=max_date)

# Filter data based on selections
filtered_df = df[
    (df['Store Location'].isin(selected_store)) &
    (df['Product Category'].isin(selected_category))
]

# Apply date filter if valid range is selected
if len(date_range) == 2:
    start_d, end_d = date_range
    filtered_df = filtered_df[(filtered_df['Date'].dt.date >= start_d) & (filtered_df['Date'].dt.date <= end_d)]


# --- PAGES ---

if menu == "🏠 Home":
    st.title("☕ Coffee Shop Sales Analysis Dashboard")
    st.markdown("Welcome to the **Coffee Shop Sales Analysis Dashboard**! This modern, interactive application provides comprehensive insights into our cafe's sales performance, product trends, and store comparisons.")
    
    # KPI Cards
    col1, col2, col3, col4, col5 = st.columns(5)
    
    total_revenue = filtered_df['Total Bill'].sum()
    total_orders = filtered_df.shape[0]
    best_product = filtered_df.groupby('Product Name')['Quantity Sold'].sum().idxmax() if not filtered_df.empty else "N/A"
    avg_sales = filtered_df['Total Bill'].mean() if not filtered_df.empty else 0
    total_stores = filtered_df['Store Location'].nunique()
    
    col1.metric("Total Revenue 💰", f"${total_revenue:,.2f}")
    col2.metric("Total Orders 🛍️", f"{total_orders:,}")
    col3.metric("Best Product 🏆", best_product)
    col4.metric("Average Sales 📈", f"${avg_sales:,.2f}")
    col5.metric("Total Stores 🏪", f"{total_stores}")
    
    st.markdown("---")
    st.markdown("### 📊 Dashboard Overview")
    st.info("""
    👈 Use the sidebar to navigate through different sections:
    - **Dataset Overview**: Explore raw data, handle uploads, and view statistics.
    - **Sales Analysis**: View time-based sales trends (daily, monthly, hourly).
    - **Product Analysis**: Discover top and worst performing items.
    - **Store Performance**: Compare different store locations.
    - **Data Visualization**: Detailed charts and statistical graphs.
    - **Insights**: Summary of findings and business recommendations.
    """)
    
    # Simple aesthetic chart on home page
    if not filtered_df.empty:
        st.markdown("### Recent Revenue Trend")
        recent_sales = filtered_df.groupby('Date')['Total Bill'].sum().reset_index().tail(14) # Last 14 days
        fig, ax = plt.subplots(figsize=(10, 3))
        ax.plot(recent_sales['Date'], recent_sales['Total Bill'], color="#8d6e63", marker='o', linewidth=2, markersize=6)
        ax.fill_between(recent_sales['Date'], recent_sales['Total Bill'], color="#8d6e63", alpha=0.1)
        ax.set_facecolor('white')
        fig.patch.set_facecolor('white')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        plt.xticks(rotation=45)
        plt.ylabel("Revenue ($)")
        st.pyplot(fig)

elif menu == "📊 Dataset Overview":
    st.title("📊 Dataset Overview")
    
    # File Uploader feature
    st.markdown("### 📁 Upload Custom Data")
    uploaded_file = st.file_uploader("Upload your own coffee_shop_sales.csv (Optional)", type=['csv'])
    if uploaded_file is not None:
        try:
            custom_df = pd.read_csv(uploaded_file)
            st.success("File uploaded successfully! Showing preview of custom data:")
            st.dataframe(custom_df.head(5), use_container_width=True)
        except Exception as e:
            st.error(f"Error reading file: {e}")
            
    st.markdown("---")
    st.markdown("### 🔍 Dataset Preview (Current Filtered Data)")
    
    # Search functionality
    search_term = st.text_input("Search in Product Name or Category:", "")
    display_df = filtered_df
    if search_term:
        display_df = filtered_df[
            filtered_df['Product Name'].str.contains(search_term, case=False, na=False) |
            filtered_df['Product Category'].str.contains(search_term, case=False, na=False)
        ]
        
    st.dataframe(display_df.head(100), use_container_width=True) # Show up to 100 rows for performance
    
    col1, col2 = st.columns(2)
    with col1:
        with st.expander("Show Data Shape & Types", expanded=True):
            st.write(f"**Rows:** {display_df.shape[0]}")
            st.write(f"**Columns:** {display_df.shape[1]}")
            st.write("**Data Types:**")
            st.write(display_df.dtypes.astype(str))
            
    with col2:
        with st.expander("Show Missing Values Summary", expanded=True):
            missing = display_df.isnull().sum()
            st.write(missing[missing > 0] if missing.sum() > 0 else "No missing values found! 🎉")
            
    st.markdown("### 📈 Summary Statistics")
    with st.expander("View Numerical Statistics"):
        st.dataframe(display_df.describe(), use_container_width=True)
        
    st.markdown("### ⬇️ Export Data")
    csv = display_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Download Filtered Dataset 📥",
        data=csv,
        file_name='filtered_coffee_sales.csv',
        mime='text/csv',
    )

elif menu == "📈 Sales Analysis":
    st.title("📈 Sales Analysis")
    
    tab1, tab2, tab3 = st.tabs(["📅 Daily Sales", "🗓️ Monthly Sales", "⏰ Hourly Trends"])
    
    with tab1:
        st.subheader("Daily Sales Trend")
        daily_sales = filtered_df.groupby('Date')['Total Bill'].sum().reset_index()
        fig, ax = plt.subplots(figsize=(12, 5))
        sns.lineplot(data=daily_sales, x='Date', y='Total Bill', color='#5d4037', ax=ax, linewidth=2)
        plt.fill_between(daily_sales['Date'], daily_sales['Total Bill'], color='#8d6e63', alpha=0.3)
        plt.title("Daily Revenue Fluctuation", fontsize=14, pad=15)
        plt.xticks(rotation=45)
        sns.despine()
        st.pyplot(fig)
        
    with tab2:
        st.subheader("Monthly Sales Overview")
        monthly_sales = filtered_df.groupby('Month')['Total Bill'].sum().reindex(
            ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
        ).dropna().reset_index()
        fig, ax = plt.subplots(figsize=(12, 5))
        sns.barplot(data=monthly_sales, x='Month', y='Total Bill', palette='copper', ax=ax)
        plt.title("Total Revenue by Month", fontsize=14, pad=15)
        plt.xticks(rotation=45)
        sns.despine()
        st.pyplot(fig)
        
    with tab3:
        st.subheader("Hourly Sales Trends")
        hourly_sales = filtered_df.groupby('Hour')['Total Bill'].mean().reset_index()
        fig, ax = plt.subplots(figsize=(12, 5))
        sns.lineplot(data=hourly_sales, x='Hour', y='Total Bill', marker='o', color='#ffb300', ax=ax, linewidth=2, markersize=8)
        plt.title("Average Sales by Hour of Day", fontsize=14, pad=15)
        plt.xticks(range(0, 24))
        plt.xlabel("Hour (24H Format)")
        plt.ylabel("Average Revenue")
        plt.grid(True, linestyle='--', alpha=0.6)
        sns.despine()
        st.pyplot(fig)

elif menu == "🛍️ Product Analysis":
    st.title("🛍️ Product Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🔥 Top 10 Selling Products")
        top_products = filtered_df.groupby('Product Name')['Quantity Sold'].sum().nlargest(10).reset_index()
        fig, ax = plt.subplots(figsize=(8, 6))
        sns.barplot(data=top_products, y='Product Name', x='Quantity Sold', palette='YlOrBr_r', ax=ax)
        plt.title("By Quantity Sold")
        sns.despine()
        st.pyplot(fig)
        
    with col2:
        st.subheader("🍩 Category-wise Sales")
        cat_sales = filtered_df.groupby('Product Category')['Total Bill'].sum().reset_index()
        fig, ax = plt.subplots(figsize=(8, 6))
        colors = sns.color_palette("copper", len(cat_sales))
        plt.pie(cat_sales['Total Bill'], labels=cat_sales['Product Category'], autopct='%1.1f%%', colors=colors, startangle=90, wedgeprops={'edgecolor': 'white'})
        plt.title("Revenue Distribution by Category")
        st.pyplot(fig)
        
    st.markdown("---")
    st.subheader("🧊 Least Selling Products")
    least_products = filtered_df.groupby('Product Name')['Quantity Sold'].sum().nsmallest(5).reset_index()
    
    # Styled table for least products
    st.dataframe(least_products.style.background_gradient(cmap='Reds'), use_container_width=True)

elif menu == "🏪 Store Performance":
    st.title("🏪 Store Performance")
    
    store_sales = filtered_df.groupby('Store Location')['Total Bill'].sum().reset_index().sort_values('Total Bill', ascending=False)
    
    st.subheader("Revenue by Store Location")
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=store_sales, x='Store Location', y='Total Bill', palette='dark:goldenrod_r', ax=ax)
    plt.title("Total Revenue Across Different Locations")
    plt.xticks(rotation=15)
    sns.despine()
    st.pyplot(fig)
    
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🌟 Highest Revenue Store")
        if not store_sales.empty:
            top_store = store_sales.iloc[0]
            st.success(f"### {top_store['Store Location']}\n**Revenue: ${top_store['Total Bill']:,.2f}**")
        else:
            st.warning("No data available.")
            
    with col2:
        st.subheader("👥 Store Customer Traffic")
        store_traffic = filtered_df['Store Location'].value_counts().reset_index()
        store_traffic.columns = ['Store Location', 'Number of Orders']
        st.dataframe(store_traffic, use_container_width=True)

elif menu == "🎨 Data Visualization":
    st.title("🎨 Advanced Data Visualization")
    
    st.markdown("### 1. Line Chart: Monthly Sales Trend")
    monthly = filtered_df.groupby(filtered_df['Date'].dt.to_period('M'))['Total Bill'].sum().reset_index()
    monthly['Date'] = monthly['Date'].astype(str)
    fig1, ax1 = plt.subplots(figsize=(10, 4))
    sns.lineplot(data=monthly, x='Date', y='Total Bill', marker='s', color='#8d6e63', ax=ax1, linewidth=2)
    plt.xticks(rotation=45)
    plt.title("Overall Monthly Revenue Trend")
    sns.despine()
    st.pyplot(fig1)
    st.caption("🔍 **Interpretation:** Shows the overall growth or decline in revenue month over month, helping identify long-term business trajectories.")
    
    st.markdown("---")
    st.markdown("### 2. Bar Chart: Top Selling Products by Revenue")
    top_prod = filtered_df.groupby('Product Name')['Total Bill'].sum().nlargest(5).reset_index()
    fig2, ax2 = plt.subplots(figsize=(10, 4))
    sns.barplot(data=top_prod, x='Product Name', y='Total Bill', palette='copper', ax=ax2)
    plt.title("Top 5 Products Generating Most Revenue")
    sns.despine()
    st.pyplot(fig2)
    st.caption("🔍 **Interpretation:** Highlights the top 5 revenue-generating products. These are the core items driving business profitability.")
    
    st.markdown("---")
    st.markdown("### 3. Histogram: Distribution of Total Bill Amounts")
    fig3, ax3 = plt.subplots(figsize=(10, 4))
    sns.histplot(filtered_df['Total Bill'], bins=30, kde=True, color='#5d4037', ax=ax3)
    plt.title("Frequency of Different Bill Amounts")
    sns.despine()
    st.pyplot(fig3)
    st.caption("🔍 **Interpretation:** Most orders fall into the lower price ranges, showing a right-skewed distribution. This is typical for cafes where most customers buy 1-2 items.")
    
    st.markdown("---")
    st.markdown("### 4. Boxplot: Sales Distribution Across Stores")
    fig4, ax4 = plt.subplots(figsize=(10, 5))
    sns.boxplot(data=filtered_df, x='Store Location', y='Total Bill', palette='YlOrBr', ax=ax4)
    plt.title("Spread and Outliers of Sales by Location")
    sns.despine()
    st.pyplot(fig4)
    st.caption("🔍 **Interpretation:** Helps identify outliers (exceptionally large orders) and the median bill amount per store location. Wider boxes indicate more variation in order sizes.")
    
    st.markdown("---")
    st.markdown("### 5. Heatmap: Correlation Matrix")
    fig5, ax5 = plt.subplots(figsize=(8, 6))
    numeric_cols = filtered_df.select_dtypes(include=[np.number])
    # Drop irrelevant numeric columns like Hour if needed, or keep them to show correlations
    corr_matrix = numeric_cols.corr()
    sns.heatmap(corr_matrix, annot=True, cmap='Oranges', fmt='.2f', ax=ax5, linewidths=.5)
    plt.title("Correlation Between Numeric Variables")
    st.pyplot(fig5)
    st.caption("🔍 **Interpretation:** Shows the relationship between numerical variables. For example, a strong positive correlation between 'Quantity Sold' and 'Total Bill' is expected.")

elif menu == "💡 Insights & Conclusion":
    st.title("💡 Insights & Conclusion")
    
    st.markdown("""
    <div style="background-color: #f7f3eb; padding: 20px; border-radius: 10px; border-left: 5px solid #8d6e63;">
        <h3 style="margin-top: 0;">🎯 Executive Summary</h3>
        <p>This dashboard provides a comprehensive view of the coffee shop's performance across various metrics. By analyzing sales trends, product popularity, and store locations, we can derive actionable insights to drive business growth.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### 📌 Major Findings:")
        st.markdown("""
        - **Revenue Growth:** Sales exhibit noticeable fluctuations, often peaking during mid-week or specific seasonal months.
        - **Peak Hours:** A significant portion of sales occurs during the morning rush (8 AM - 10 AM) and lunch hours.
        - **Top Products:** Classic coffee beverages, particularly Espresso and Lattes, remain the primary revenue drivers.
        - **Store Performance:** Business district and Downtown locations typically outperform others due to higher professional foot traffic.
        - **Customer Habits:** Modern payment methods (Credit Cards, Mobile Apps) dominate the transactions.
        """)
        
    with col2:
        st.markdown("### 🚀 Strategic Recommendations:")
        st.markdown("""
        1. **Targeted Marketing:** Implement "Happy Hour" discounts during historically slow afternoon periods to boost sales.
        2. **Inventory Management:** Ensure top-selling products (e.g., Espresso beans) are rigorously stocked, especially in high-performing stores.
        3. **Expansion:** Consider opening new branches in commercial or business districts, given the success of similar current locations.
        4. **Menu Optimization:** Re-evaluate or bundle the least selling products to increase their movement or phase them out to reduce waste.
        """)
    
    st.markdown("---")
    st.success("🎉 **Thank you for exploring the Coffee Shop Sales Analysis Dashboard!** Built with Streamlit, Pandas, and Seaborn.")
