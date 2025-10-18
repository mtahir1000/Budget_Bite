import streamlit as st
import requests
import random
from geopy.geocoders import Nominatim
from geopy.distance import geodesic

# SerpApi Configuration
SERPAPI_KEY = "cb6c93a87f9cb08c0121364fc5c4eb29b3cf5bb5cae7c0fd4883937a55ae0ff1"  # Get free key from https://serpapi.com

def get_coordinates(location):
    """Convert ZIP code or city name to coordinates"""
    try:
        geolocator = Nominatim(user_agent="grocery_price_finder")
        location_data = geolocator.geocode(location)
        if location_data:
            return (location_data.latitude, location_data.longitude), None
        else:
            return None, "Location not found"
    except Exception as e:
        return None, f"Error: {str(e)}"

def search_local_stores(location, api_key):
    """Search local grocery stores using Google Maps via SerpApi"""
    if not api_key:
        return None, "API key not configured"
    
    url = "https://serpapi.com/search"
    
    # Search for grocery stores near location
    search_query = f"grocery stores near {location}"
    
    params = {
        "engine": "google_maps",
        "q": search_query,
        "type": "search",
        "api_key": api_key
    }
    
    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        return response.json(), None
    except requests.exceptions.RequestException as e:
        return None, f"API Error: {str(e)}"

def search_store_product_prices(store_name, product_name, location, api_key):
    """Search for product prices at specific store using Google Shopping"""
    if not api_key:
        return None, "API key not configured"
    
    url = "https://serpapi.com/search"
    
    # Search for product at specific store
    search_query = f"{product_name} {store_name} {location}"
    
    params = {
        "engine": "google_shopping",
        "q": search_query,
        "location": location,
        "api_key": api_key,
        "num": 10
    }
    
    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        return response.json(), None
    except requests.exceptions.RequestException as e:
        return None, f"API Error: {str(e)}"

def calculate_real_distance(user_coords, store_coords):
    """Calculate actual distance between user and store"""
    try:
        distance = geodesic(user_coords, store_coords).miles
        return round(distance, 1)
    except:
        return None

# App Configuration
st.set_page_config(page_title="The Budget Bite", page_icon="🛒", layout="centered")

# Custom CSS for styling - borders, background, and font sizes
st.markdown("""
<style>
    /* Light blue background for the entire page */
    .stApp {
        background-color: #E3F2FD !important;
    }
    
    section[data-testid="stMain"] {
        background-color: #E3F2FD !important;
    }
    
    /* Black border around the main content container */
    div.block-container {
        border: 4px solid #000000 !important;
        border-radius: 12px !important;
        background-color: #FFE5CC !important;
        padding: 2.5rem !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15) !important;
        max-width: 650px !important;
    }
    
    header[data-testid="stHeader"] {
        background-color: #E3F2FD !important;
    }
    
    /* Reduce title font size */
    h1 {
        font-size: 2.3rem !important;
    }
    
    /* Reduce subheading font sizes */
    h2, h3 {
        font-size: 1.4rem !important;
    }
    
    /* Reduce "15 miles" metric text size */
    div[data-testid="stMetricValue"] {
        font-size: 1.2rem !important;
    }
    
    /* Reduce button width */
    div.stButton > button {
        width: 80% !important;
        margin: 0 auto !important;
        display: block !important;
    }
</style>
""", unsafe_allow_html=True)

st.title("🛒 The Budget Bite")
st.write("Find grocery stores near you and compare prices for your items")

# Create tabs
tab1, tab2 = st.tabs(["🛒 Grocery Search", "🍳 Recipe Search"])

# TAB 1: Grocery Search
with tab1:
    # API Key Check
    if not SERPAPI_KEY:
        st.error("⚠️ API Key Required")
        st.markdown("""
        **Quick Setup:**
        1. Go to [serpapi.com](https://serpapi.com/users/sign_up)
        2. Create FREE account
        3. Copy your API key
        4. Paste in code line 8
        """)
        st.stop()

    # Main Search Interface
    st.subheader("🔍 Search Local Grocery Stores")

col1, col2 = st.columns([2, 1])
with col1:
    product_name = st.text_input(
        "Product to search",
        placeholder="e.g., whole milk gallon, organic eggs dozen",
        help="Enter the product you want to find prices for"
    )
with col2:
    location = st.text_input(
        "Your Location (ZIP or City)",
        placeholder="e.g., 18104"
    )

# Distance Settings (moved from sidebar)
st.markdown("### 📍 Distance Settings")
col1, col2 = st.columns([3, 1])
with col1:
    max_distance = st.slider(
        "Maximum distance (miles)",
        min_value=1,
        max_value=50,
        value=10,
        step=1,
        help="Show stores within this radius"
    )
with col2:
    st.metric("Search Radius", f"{max_distance} miles")

# Advanced options
with st.expander("⚙️ Advanced Options"):
    col1, col2 = st.columns(2)
    with col1:
        max_results = st.number_input(
            "Maximum stores to show",
            min_value=1,
            max_value=10,
            value=5
        )
    with col2:
        sort_by = st.selectbox(
            "Sort results by",
            ["Distance", "Store Name"]
        )

# Search button
if st.button("🔍 Search Stores & Prices", type="primary", use_container_width=True):
    
    if not SERPAPI_KEY:
        st.error("❌ Please configure API key first")
        
    elif not location:
        st.warning("⚠️ Please enter your location")
        
    elif not product_name:
        st.warning("⚠️ Please enter a product name to search for prices")
        
    else:
        # Get coordinates
        with st.spinner(f"📍 Getting coordinates for {location}..."):
            user_coords, error = get_coordinates(location)
        
        if error or not user_coords:
            st.error(f"❌ Could not find location: {location}")
            st.info("💡 Try: 5-digit ZIP code (e.g., 18104) or City, State")
        else:
            st.success(f"✅ Location found: {user_coords[0]:.4f}, {user_coords[1]:.4f}")
            
            # Step 1: Find local grocery stores
            st.markdown("---")
            with st.spinner(f"🔍 Finding grocery stores near {location}..."):
                local_results, error = search_local_stores(location, SERPAPI_KEY)
            
            if error:
                st.error(f"Error finding stores: {error}")
            elif local_results and 'local_results' in local_results:
                stores = local_results['local_results']
                
                if len(stores) == 0:
                    st.warning(f"No local stores found near {location}")
                else:
                    # Filter by distance
                    stores_with_distance = []
                    for store in stores:
                        gps = store.get('gps_coordinates', {})
                        if gps and 'latitude' in gps and 'longitude' in gps:
                            store_coords = (gps['latitude'], gps['longitude'])
                            distance = calculate_real_distance(user_coords, store_coords)
                            if distance and distance <= max_distance:
                                stores_with_distance.append({
                                    'store': store,
                                    'distance': distance
                                })
                    
                    # Sort stores
                    if sort_by == "Distance":
                        stores_with_distance.sort(key=lambda x: x['distance'])
                    else:
                        stores_with_distance.sort(key=lambda x: x['store'].get('title', ''))
                    
                    stores_with_distance = stores_with_distance[:max_results]
                    
                    if len(stores_with_distance) == 0:
                        st.warning(f"No stores found within {max_distance} miles")
                        st.info(f"💡 Try increasing the distance slider")
                    else:
                        st.success(f"✅ Found {len(stores_with_distance)} stores within {max_distance} miles")
                        
                        # Step 2: Search for product prices at each store
                        st.subheader(f"💰 Prices for '{product_name}' at Local Stores")
                        
                        stores_with_prices = []
                        
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        
                        for idx, item in enumerate(stores_with_distance):
                            store = item['store']
                            store_name = store.get('title', 'Unknown Store')
                            
                            status_text.text(f"Searching prices at {store_name}... ({idx + 1}/{len(stores_with_distance)})")
                            progress_bar.progress((idx + 1) / len(stores_with_distance))
                            
                            # Search for product prices at this store
                            price_results, price_error = search_store_product_prices(
                                store_name, 
                                product_name, 
                                location, 
                                SERPAPI_KEY
                            )
                            
                            prices = []
                            if price_results and 'shopping_results' in price_results:
                                for product in price_results['shopping_results']:
                                    # Check if product source matches store
                                    source = product.get('source', '').lower()
                                    if store_name.lower().split()[0] in source:
                                        price_str = product.get('price', '')
                                        if price_str:
                                            try:
                                                price_clean = price_str.replace('$', '').replace(',', '')
                                                price_num = float(price_clean)
                                                prices.append({
                                                    'price': price_num,
                                                    'title': product.get('title', 'N/A'),
                                                    'link': product.get('link', '#')
                                                })
                                            except:
                                                pass
                            
                            stores_with_prices.append({
                                'store_info': item,
                                'prices': prices
                            })
                        
                        progress_bar.empty()
                        status_text.empty()
                        
                        # Display stores with prices
                        st.markdown("---")
                        
                        for idx, store_data in enumerate(stores_with_prices, 1):
                            store = store_data['store_info']['store']
                            distance = store_data['store_info']['distance']
                            prices = store_data['prices']
                            
                            with st.container():
                                col1, col2, col3, col4 = st.columns([2.5, 1.5, 1, 1])
                                
                                with col1:
                                    store_name = store.get('title', 'Unknown Store')
                                    address = store.get('address', 'Address not available')
                                    st.markdown(f"**{idx}. {store_name}**")
                                    st.caption(f"📍 {address}")
                                
                                with col2:
                                    if prices:
                                        min_price = min([p['price'] for p in prices])
                                        st.metric("Best Price", f"${min_price:.2f}", help=f"{len(prices)} option(s) found")
                                    else:
                                        st.metric("Price", "Not Available", help="No prices found")
                                
                                with col3:
                                    st.metric("Distance", f"{distance} mi")
                                
                                with col4:
                                    gps = store.get('gps_coordinates', {})
                                    if gps:
                                        lat = gps.get('latitude')
                                        lng = gps.get('longitude')
                                        maps_link = f"https://www.google.com/maps/search/?api=1&query={lat},{lng}"
                                        st.link_button("📍 Map", maps_link, use_container_width=True)
                                
                                # Show price details
                                if prices:
                                    with st.expander(f"💰 View {len(prices)} price option(s)"):
                                        for price_item in sorted(prices, key=lambda x: x['price']):
                                            col_a, col_b = st.columns([3, 1])
                                            with col_a:
                                                st.write(f"**{price_item['title']}**")
                                                if price_item['link'] != '#':
                                                    st.markdown(f"[View Product]({price_item['link']})")
                                            with col_b:
                                                st.write(f"**${price_item['price']:.2f}**")
                                            st.divider()
                                
                                # Store details
                                with st.expander("📋 Store Details"):
                                    col_a, col_b = st.columns(2)
                                    with col_a:
                                        phone = store.get('phone', 'N/A')
                                        st.write(f"**📞 Phone:** {phone}")
                                        
                                        store_type = store.get('type', 'N/A')
                                        st.write(f"**Type:** {store_type}")
                                        
                                        hours = store.get('hours', 'N/A')
                                        st.write(f"**Hours:** {hours}")
                                        
                                        rating = store.get('rating', 'N/A')
                                        reviews = store.get('reviews', 0)
                                        if rating != 'N/A':
                                            st.write(f"**Rating:** ⭐ {rating} ({reviews} reviews)")
                                        
                                        website = store.get('website', 'N/A')
                                        if website != 'N/A':
                                            st.write(f"**Website:** {website}")
                                    
                                    with col_b:
                                        thumbnail = store.get('thumbnail')
                                        if thumbnail:
                                            st.image(thumbnail, width=150)
                                
                                st.divider()
                        
                        # Price Summary
                        st.subheader("📊 Price Comparison Summary")
                        
                        all_prices = []
                        for store_data in stores_with_prices:
                            if store_data['prices']:
                                min_store_price = min([p['price'] for p in store_data['prices']])
                                all_prices.append({
                                    'store': store_data['store_info']['store'].get('title', 'Unknown'),
                                    'price': min_store_price,
                                    'distance': store_data['store_info']['distance']
                                })
                        
                        if all_prices:
                            # Sort by price
                            all_prices.sort(key=lambda x: x['price'])
                            
                            col1, col2, col3, col4 = st.columns(4)
                            with col1:
                                st.metric("Cheapest Store", all_prices[0]['store'])
                                st.caption(f"${all_prices[0]['price']:.2f}")
                            with col2:
                                st.metric("Lowest Price", f"${all_prices[0]['price']:.2f}")
                            with col3:
                                st.metric("Highest Price", f"${all_prices[-1]['price']:.2f}")
                            with col4:
                                savings = all_prices[-1]['price'] - all_prices[0]['price']
                                st.metric("Max Savings", f"${savings:.2f}")
                            
                            # Show price comparison chart
                            st.markdown("### 📈 Price Comparison Chart")
                            for item in all_prices:
                                col_a, col_b, col_c = st.columns([2, 1, 1])
                                with col_a:
                                    st.write(f"**{item['store']}**")
                                with col_b:
                                    st.write(f"${item['price']:.2f}")
                                with col_c:
                                    st.write(f"{item['distance']} mi")
                        else:
                            st.warning("⚠️ No prices found at any stores")
                            st.info("""
                            **Why no prices?**
                            - Stores may not list prices online
                            - Product may not be available
                            - Try a more specific product name
                            
                            **Suggestions:**
                            - Visit store websites directly
                            - Call stores for current prices
                            - Try different product descriptions
                            """)
            else:
                st.error("Unexpected response from store search")
                with st.expander("🔍 View Response"):
                    st.json(local_results)

    # Instructions
    with st.expander("ℹ️ How to use this app"):
        st.markdown("""
        ### Setup
        1. Get API key from [serpapi.com](https://serpapi.com/users/sign_up)
        2. Add to code line 8: `SERPAPI_KEY = "your_key"`
        
        ### How to Search
        1. **Enter Product:** Be specific (e.g., "organic whole milk gallon")
        2. **Enter Location:** Use ZIP code (e.g., 18104) or city name
        3. **Set Distance:** Adjust the maximum distance slider
        4. **Click Search:** App will find stores and check prices
        
        ### Understanding Results
        - **Local stores** are found using Google Maps
        - **Prices** are searched for each store
        - **Best Price** shows the lowest price found at that store
        - Some stores may not have online pricing
        
        ### Tips for Better Results
        - Use specific product names: "Great Value Whole Milk Gallon"
        - Include brand names when possible
        - Use standard sizes: "dozen eggs", "gallon milk"
        - Adjust distance slider if no stores found
        
        ### Limitations
        ⚠️ **Important:** Many local grocery stores (including Wegmans) do not publish prices online, so results may be limited. For best results:
        - Call stores directly for prices
        - Visit store websites
        - Use store apps if available
        
        ### Features
        ✅ Find local grocery stores (Wegmans, Giant, Weis, etc.)
        ✅ Real distances using GPS
        ✅ Price comparison when available
        ✅ Store details (hours, phone, ratings)
        ✅ Google Maps integration
        """)

# TAB 2: Recipe Search
with tab2:
    st.subheader("🍳 Recipe Search")
    st.write("Enter grocery items to find recipes you can make!")
    
    # Text box for user input
    grocery_items = st.text_area(
        "Enter your grocery items (one per line or comma-separated)",
        placeholder="e.g., chicken breast, tomatoes, onions, garlic, rice",
        height=150,
        help="List the ingredients you have available"
    )
    
    # Search button for recipes
    if st.button("🔍 Generate Recipes", type="primary", use_container_width=True):
        if not grocery_items:
            st.warning("⚠️ Please enter at least one grocery item")
        else:
            # Show progress message
            st.info("🚧 **Recipe Generation in Progress**")
            st.write("This feature is currently under development.")
            st.write("")
            st.write("**Your entered items:**")
            st.text_area("Grocery Items", value=grocery_items, height=100, disabled=True)
            st.write("")
            st.write("**Coming soon:**")
            st.markdown("""
            - 🔍 AI-powered recipe suggestions based on your ingredients
            - 📝 Detailed cooking instructions with step-by-step guide
            - ⏱️ Cooking time and difficulty level
            - 🛒 Missing ingredients list with store suggestions
            - 💰 Estimated cost for missing ingredients
            - 🍽️ Nutritional information
            """)
    
    # Additional info
    st.markdown("---")
    st.info("""
    **How it will work:**
    1. Enter the grocery items you have at home
    2. Click "Generate Recipes" 
    3. Get personalized recipe suggestions
    4. See what additional ingredients you might need
    5. Find local stores to buy missing items
    """)

st.divider()
st.caption("Powered by SerpApi • Geolocation by Nominatim • Local Store & Price Data")