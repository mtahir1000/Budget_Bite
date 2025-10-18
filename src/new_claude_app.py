import streamlit as st
import pandas as pd

# Mock store database
STORES_DATA = {
    'store_name': ['Walmart', 'Walmart', 'Walmart', 'Target', 'Target', 'Target', 
                   'Kroger', 'Kroger', 'Kroger', 'Whole Foods', 'Whole Foods', 'Whole Foods'],
    'location': ['10001', '10001', '10001', '10001', '10001', '10001',
                '10002', '10002', '10002', '10002', '10002', '10002'],
    'city': ['New York', 'New York', 'New York', 'New York', 'New York', 'New York',
            'New York', 'New York', 'New York', 'New York', 'New York', 'New York'],
    'item': ['milk', 'bread', 'eggs', 'milk', 'bread', 'eggs',
            'milk', 'bread', 'eggs', 'milk', 'bread', 'eggs'],
    'price': [3.99, 2.50, 4.25, 4.29, 2.75, 4.50,
             3.79, 2.25, 3.99, 5.99, 3.50, 6.25],
    'unit': ['gallon', 'loaf', 'dozen', 'gallon', 'loaf', 'dozen',
            'gallon', 'loaf', 'dozen', 'gallon', 'loaf', 'dozen']
}

# Convert to DataFrame
stores_df = pd.DataFrame(STORES_DATA)

# App title and description
st.title("🛒 Grocery Price Finder")
st.write("Find the best prices for your groceries at nearby stores!")

# Create a simple input form
st.subheader("Enter Your Details")

# Input for grocery items (now supports multiple)
grocery_item = st.text_area(
    "What grocery items are you looking for?", 
    placeholder="Enter one item per line:\nmilk\nbread\neggs",
    height=100
)

# Input for location
location = st.text_input("Enter your ZIP code or city", 
                        placeholder="e.g., 10001 or New York")

# Search button
if st.button("Search Prices", type="primary"):
    if grocery_item and location:
        # Parse multiple items (split by newlines and commas)
        items_list = [item.strip().lower() for item in grocery_item.replace(',', '\n').split('\n') if item.strip()]
        
        if not items_list:
            st.warning("Please enter at least one grocery item!")
        else:
            # Filter by location (check both ZIP and city, case-insensitive)
            location_filter = (
                (stores_df['location'].str.contains(location, case=False, na=False)) |
                (stores_df['city'].str.contains(location, case=False, na=False))
            )
            
            # Process each item
            all_results = []
            for item in items_list:
                item_filter = stores_df['item'].str.lower() == item
                filtered_results = stores_df[item_filter & location_filter]
                
                if len(filtered_results) > 0:
                    all_results.append((item, filtered_results))
            
            if len(all_results) > 0:
                st.success(f"Found results for {len(all_results)} out of {len(items_list)} items near '{location}'")
                
                # Calculate total best price
                total_best_price = 0
                total_comparison_price = 0
                
                # Display results for each item
                for item, filtered_results in all_results:
                    filtered_results = filtered_results.sort_values('price')
                    best_deal = filtered_results.iloc[0]
                    
                    total_best_price += best_deal['price']
                    total_comparison_price += filtered_results['price'].max()
                    
                    with st.container():
                        st.subheader(f"🛒 {item.title()}")
                        
                        # Best deal card
                        col1, col2, col3 = st.columns([2, 1, 1])
                        with col1:
                            st.markdown(f"**🏆 Best Deal:** {best_deal['store_name']}")
                            st.caption(f"📍 {best_deal['city']}, {best_deal['location']}")
                        with col2:
                            st.metric("Price", f"${best_deal['price']:.2f}")
                        with col3:
                            st.write(f"**Unit:** {best_deal['unit']}")
                        
                        # Show all options in expander
                        with st.expander(f"See all options for {item} ({len(filtered_results)} stores)"):
                            filtered_results_display = filtered_results.copy()
                            filtered_results_display['savings'] = filtered_results_display['price'] - best_deal['price']
                            filtered_results_display['savings'] = filtered_results_display['savings'].apply(
                                lambda x: f"+${x:.2f}" if x > 0 else "Best Price"
                            )
                            st.dataframe(
                                filtered_results_display[['store_name', 'price', 'unit', 'savings']], 
                                use_container_width=True,
                                hide_index=True
                            )
                        
                        st.divider()
                
                # Shopping summary
                st.subheader("💰 Shopping Summary")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Items Found", len(all_results))
                with col2:
                    st.metric("Best Total Price", f"${total_best_price:.2f}")
                with col3:
                    savings = total_comparison_price - total_best_price
                    st.metric("Potential Savings", f"${savings:.2f}", 
                             help="Compared to buying at most expensive store")
                
                # Items not found
                items_not_found = [item for item in items_list if item not in [r[0] for r in all_results]]
                if items_not_found:
                    st.warning(f"Items not found: {', '.join(items_not_found)}")
                    
            else:
                st.error(f"No results found for any items in '{location}'")
                st.info("Try searching for: milk, bread, or eggs in ZIP codes 10001 or 10002")
    else:
        st.warning("Please enter both grocery items and location!")

# Instructions for user
with st.expander("ℹ️ How to use this app"):
    st.write("""
    1. Enter the grocery item you want to find (try: milk, bread, or eggs)
    2. Enter your ZIP code or city name (try: 10001, 10002, or New York)
    3. Click 'Search Prices' to find the best deals
    4. Compare prices across different stores near you
    """)