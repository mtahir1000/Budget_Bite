import streamlit as st
import requests
import json

# SerpApi Configuration
SERPAPI_KEY = "cb6c93a87f9cb08c0121364fc5c4eb29b3cf5bb5cae7c0fd4883937a55ae0ff1"  # Get free key from https://serpapi.com

def search_google_shopping(query, location, api_key):
    """
    Search Google Shopping for product prices using SerpApi
    Returns prices from multiple stores
    """
    if not api_key:
        return None, "API key not configured"
    
    # SerpApi endpoint
    url = "https://serpapi.com/search"
    
    params = {
        "engine": "google_shopping",
        "q": query,
        "location": location,
        "api_key": api_key,
        "num": 10  # Number of results
    }
    
    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        return response.json(), None
    except requests.exceptions.RequestException as e:
        return None, f"API Error: {str(e)}"

# App Configuration
st.set_page_config(page_title="Grocery Price Finder", page_icon="🛒", layout="wide")

# Title
st.title("🛒 Multi-Store Price Finder")
st.write("Search real-time prices from Walmart, Target, and local stores using Google Shopping")

# Sidebar - API Setup
with st.sidebar:
    st.header("🔑 API Setup")
    
    if not SERPAPI_KEY:
        st.error("⚠️ API Key Required")
        st.markdown("""
        **Quick Setup (2 minutes):**
        1. Go to [serpapi.com](https://serpapi.com/users/sign_up)
        2. Create FREE account
        3. Copy your API key
        4. Paste in code (line 6)
        
        **Free Tier:**
        - 100 searches/month
        - No credit card needed
        """)
        
        with st.expander("📝 Step-by-step guide"):
            st.code("""
# In code, line 6, replace:
SERPAPI_KEY = "your_api_key_here"

# Example:
SERPAPI_KEY = "abc123xyz..."
            """, language="python")
    else:
        st.success("✅ API Key Configured")
    
    st.divider()
    st.info("""
    **What you'll get:**
    - Walmart prices
    - Target prices  
    - Local store prices
    - Store locations
    - Product images
    """)

# Main Search Interface
st.subheader("Search Products")

col1, col2 = st.columns([2, 1])

with col1:
    search_query = st.text_input(
        "Product to search",
        placeholder="e.g., whole milk gallon",
        help="Be specific for better results"
    )

with col2:
    location = st.text_input(
        "Location (ZIP or City)",
        placeholder="e.g., 10001 or New York",
        help="Enter ZIP code or city name"
    )

# Search button
if st.button("🔍 Search Stores", type="primary", use_container_width=True):
    
    if not SERPAPI_KEY:
        st.error("❌ Please configure API key first (see sidebar)")
        
    elif not search_query or not location:
        st.warning("⚠️ Please enter both product and location")
        
    else:
        # Perform search
        with st.spinner(f"Searching for '{search_query}' near {location}..."):
            results, error = search_google_shopping(search_query, location, SERPAPI_KEY)
        
        if error:
            st.error(error)
            
        elif results and 'shopping_results' in results:
            shopping_results = results['shopping_results']
            
            if len(shopping_results) == 0:
                st.warning(f"No results found for '{search_query}' near {location}")
                st.info("💡 Try:\n- More specific terms (e.g., 'organic whole milk gallon')\n- Different location")
            else:
                st.success(f"✅ Found {len(shopping_results)} results from multiple stores")
                
                # Display results
                st.subheader("🏪 Available at These Stores:")
                
                for idx, item in enumerate(shopping_results, 1):
                    with st.container():
                        # Create columns for layout
                        col1, col2, col3 = st.columns([3, 2, 1])
                        
                        with col1:
                            # Product info
                            title = item.get('title', 'N/A')
                            source = item.get('source', 'Unknown Store')
                            st.markdown(f"**{idx}. {title}**")
                            st.caption(f"🏪 Sold by: **{source}**")
                        
                        with col2:
                            # Price
                            price = item.get('price', 'N/A')
                            if price != 'N/A':
                                # Extract numeric price
                                price_clean = price.replace('$', '').replace(',', '')
                                try:
                                    price_num = float(price_clean)
                                    st.metric("Price", f"${price_num:.2f}")
                                except:
                                    st.metric("Price", price)
                            else:
                                st.metric("Price", "Not available")
                        
                        with col3:
                            # Link to product
                            link = item.get('link', '#')
                            st.markdown(f"[View Product →]({link})")
                        
                        # Additional details in expander
                        with st.expander(f"📋 More details"):
                            col_a, col_b = st.columns(2)
                            
                            with col_a:
                                # Delivery info
                                delivery = item.get('delivery', 'N/A')
                                st.write(f"**Delivery:** {delivery}")
                                
                                # Rating
                                rating = item.get('rating', 'N/A')
                                reviews = item.get('reviews', 'N/A')
                                st.write(f"**Rating:** {rating} ({reviews} reviews)")
                            
                            with col_b:
                                # Product ID
                                product_id = item.get('product_id', 'N/A')
                                st.write(f"**Product ID:** {product_id}")
                                
                                # Extensions (shipping info, etc)
                                extensions = item.get('extensions', [])
                                if extensions:
                                    st.write(f"**Info:** {', '.join(extensions)}")
                            
                            # Thumbnail
                            thumbnail = item.get('thumbnail')
                            if thumbnail:
                                st.image(thumbnail, width=100)
                        
                        st.divider()
                
                # Find cheapest option
                st.subheader("💰 Price Summary")
                
                prices = []
                for item in shopping_results:
                    price = item.get('price', '')
                    if price and price != 'N/A':
                        try:
                            price_clean = price.replace('$', '').replace(',', '')
                            prices.append(float(price_clean))
                        except:
                            pass
                
                if prices:
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Lowest Price", f"${min(prices):.2f}")
                    with col2:
                        st.metric("Highest Price", f"${max(prices):.2f}")
                    with col3:
                        savings = max(prices) - min(prices)
                        st.metric("Potential Savings", f"${savings:.2f}")
                
                # Show raw API response for debugging
                with st.expander("🔍 View Raw API Response"):
                    st.json(results)
        else:
            st.error("Unexpected response format from API")
            with st.expander("🔍 View Response"):
                st.json(results)

# Instructions
with st.expander("ℹ️ How to use this app"):
    st.markdown("""
    ### Getting Started
    1. **Get free API key** from [serpapi.com](https://serpapi.com/users/sign_up)
    2. **Add API key** to code (line 6: `SERPAPI_KEY = "your_key"`)
    3. **Search products** with location
    4. **Compare prices** across stores
    
    ### Search Tips
    - Be specific: "organic whole milk gallon" vs "milk"
    - Include brand: "great value milk" or "horizon organic milk"
    - Add quantity: "eggs dozen" or "bread loaf"
    
    ### What Stores Are Included?
    - Walmart
    - Target
    - Local grocery stores
    - Online retailers
    - Pharmacy chains
    
    ### Features
    ✅ Real-time pricing
    ✅ Multiple stores at once
    ✅ Store locations
    ✅ Product ratings
    ✅ Delivery information
    """)

# Footer
st.divider()
st.caption("Powered by SerpApi • Data from Google Shopping")