import streamlit as st
import requests
import re
from geopy.geocoders import Nominatim
from geopy.distance import geodesic

# SerpApi Configuration
SERPAPI_KEY = "cb6c93a87f9cb08c0121364fc5c4eb29b3cf5bb5cae7c0fd4883937a55ae0ff1"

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

# App Configuration - Mobile Friendly
st.set_page_config(
    page_title="The Budget Bite", 
    page_icon="🛒", 
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Custom CSS for mobile-friendly design with dark theme
st.markdown("""
    <style>
    .stApp {
        background-color: #000000;
    }
    
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 800px;
        background-color: #000000;
    }
    
    .stApp, .stApp * {
        color: #ffffff !important;
    }
    
    h1, h2, h3, h4, h5, h6 {
        color: #ffffff !important;
        text-align: center;
    }
    
    p, span, div, label {
        color: #ffffff !important;
        font-size: 14px;
    }
    
    .stButton button {
        width: 100%;
        background-color: #ff4b4b;
        color: #ffffff !important;
        border: none;
        font-weight: bold;
    }
    
    .stTextInput > div > div > input {
        background-color: #1a1a1a !important;
        color: #ffffff !important;
        border: 1px solid #444444;
        font-size: 14px;
        height: 38px;
    }
    
    .stTextInput > label {
        color: #ffffff !important;
        font-size: 13px;
    }
    
    .stNumberInput > div > div > input {
        background-color: #1a1a1a !important;
        color: #ffffff !important;
        border: 1px solid #444444;
        font-size: 14px;
        height: 38px;
    }
    
    .stSelectbox > div > div > select {
        background-color: #1a1a1a !important;
        color: #ffffff !important;
        border: 1px solid #444444;
        font-size: 14px;
        height: 38px;
    }
    
    .stSlider > div > div > div {
        background-color: #ff4b4b;
    }
    
    .stSlider > label {
        color: #ffffff !important;
        font-size: 14px;
        font-weight: bold;
    }
    
    .stSlider > div > div > div > div {
        color: #ffffff !important;
    }
    
    .stExpander {
        background-color: #1a1a1a !important;
        border: 1px solid #444444;
    }
    
    .stExpander > div > div > div {
        color: #ffffff !important;
    }
    
    [data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-size: 20px;
    }
    
    [data-testid="stMetricLabel"] {
        color: #cccccc !important;
        font-size: 13px;
    }
    
    .stCaption {
        color: #cccccc !important;
        font-size: 12px;
    }
    
    .stAlert {
        background-color: #1a1a1a !important;
        border: 1px solid #444444;
    }
    
    hr {
        border-color: #444444 !important;
    }
    
    a {
        color: #ff4b4b !important;
    }
    
    .stProgress > div > div {
        background-color: #ff4b4b !important;
    }
    
    [data-testid="stVerticalBlock"] {
        background-color: transparent;
    }
    
    .stSuccess {
        background-color: #1a4d1a !important;
        color: #ffffff !important;
    }
    
    .stWarning {
        background-color: #4d3a1a !important;
        color: #ffffff !important;
    }
    
    .stError {
        background-color: #4d1a1a !important;
        color: #ffffff !important;
    }
    
    .stInfo {
        background-color: #1a2a4d !important;
        color: #ffffff !important;
    }
    </style>
    """, unsafe_allow_html=True)

# Title
st.markdown("<h1 style='text-align: center; color: #ffffff; margin-bottom: 0.5rem;'>🛒 The Budget Bite</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #cccccc; font-size: 14px;'>Find the best grocery prices near you</p>", unsafe_allow_html=True)

st.divider()

# Main Search Interface
col1, col2 = st.columns([2, 1])
with col1:
    product_name = st.text_input(
        "Product",
        placeholder="e.g., whole milk gallon",
        label_visibility="collapsed"
    )
    st.caption("💡 What are you looking for?")

with col2:
    location = st.text_input(
        "Location",
        placeholder="ZIP: 18104",
        label_visibility="collapsed"
    )
    st.caption("📍 Your ZIP code")

# Advanced options
with st.expander("⚙️ More Options"):
    col1, col2 = st.columns(2)
    with col1:
        max_results = st.number_input(
            "Max stores",
            min_value=1,
            max_value=10,
            value=5
        )
    with col2:
        sort_by = st.selectbox(
            "Sort by",
            ["Distance", "Store Name"]
        )

# Distance Slider
st.markdown("<h3 style='color: #ffffff; font-size: 16px;'>📍 Search Distance</h3>", unsafe_allow_html=True)
max_distance = st.slider(
    "How far are you willing to travel?",
    min_value=1,
    max_value=50,
    value=5,
    step=1,
    help="Show stores within this radius",
    label_visibility="collapsed"
)
st.markdown(f"<p style='color: #cccccc; font-size: 13px;'>Searching within <strong>{max_distance} miles</strong> of your location</p>", unsafe_allow_html=True)

# Search button
search_clicked = st.button("🔍 Search Stores & Prices", type="primary", use_container_width=True)

# Quick help
with st.expander("ℹ️ How to use"):
    st.markdown("""
    **Quick Guide:**
    1. Enter what you're looking for (e.g., "milk")
    2. Enter your ZIP code
    3. Adjust distance if needed
    4. Tap Search!
    
    **Tips:**
    - Be specific: "organic whole milk gallon"
    - Use ZIP codes for best results
    - Some stores may not list prices online
    """)

st.divider()

# Search Logic
if search_clicked:
    
    if not SERPAPI_KEY:
        st.error("❌ API key required")
        
    elif not location:
        st.warning("⚠️ Please enter your location")
        
    elif not product_name:
        st.warning("⚠️ Please enter a product name")
        
    else:
        # Get coordinates
        with st.spinner(f"📍 Locating {location}..."):
            user_coords, error = get_coordinates(location)
        
        if error or not user_coords:
            st.error(f"❌ Location not found: {location}")
            st.info("💡 Try a 5-digit ZIP code (e.g., 18104)")
        else:
            st.success(f"✅ Location found: {user_coords[0]:.4f}, {user_coords[1]:.4f}")
            
            # Find local grocery stores
            with st.spinner(f"🔍 Finding stores near you..."):
                local_results, error = search_local_stores(location, SERPAPI_KEY)
            
            if error:
                st.error(f"Error: {error}")
            elif local_results and 'local_results' in local_results:
                stores = local_results['local_results']
                
                if len(stores) == 0:
                    st.warning(f"No stores found near {location}")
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
                        st.warning(f"No stores within {max_distance} miles")
                        st.info(f"💡 Try increasing the distance slider")
                    else:
                        st.success(f"✅ Found {len(stores_with_distance)} stores within {max_distance} miles")
                        
                        # Search for prices
                        st.markdown(f"### 💰 Prices for '{product_name}'")
                        
                        stores_with_prices = []
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        
                        for idx, item in enumerate(stores_with_distance):
                            store = item['store']
                            store_name = store.get('title', 'Unknown Store')
                            
                            status_text.text(f"Checking {store_name}... ({idx + 1}/{len(stores_with_distance)})")
                            progress_bar.progress((idx + 1) / len(stores_with_distance))
                            
                            # Search for prices
                            price_results, price_error = search_store_product_prices(
                                store_name, 
                                product_name, 
                                location, 
                                SERPAPI_KEY
                            )
                            
                            prices = []
                            if price_results and 'shopping_results' in price_results:
                                for product in price_results['shopping_results']:
                                    source = product.get('source', '').lower()
                                    if store_name.lower().split()[0] in source:
                                        price_str = product.get('price', '')
                                        if price_str:
                                            try:
                                                price_clean = price_str.replace('$', '').replace(',', '')
                                                price_num = float(price_clean)
                                                
                                                # Extract unit/size information
                                                title = product.get('title', 'N/A')
                                                unit_info = "unit"
                                                
                                                # Look for size patterns
                                                size_patterns = [
                                                    r'(\d+\.?\d*\s*gallon)',
                                                    r'(\d+\.?\d*\s*gal)',
                                                    r'(\d+\.?\d*\s*oz)',
                                                    r'(\d+\.?\d*\s*lb)',
                                                    r'(\d+\.?\d*\s*lbs)',
                                                    r'(\d+\s*pack)',
                                                    r'(\d+\s*count)',
                                                    r'(dozen)',
                                                    r'(half gallon)',
                                                    r'(1/2 gallon)',
                                                    r'(quart)',
                                                    r'(pint)',
                                                ]
                                                
                                                for pattern in size_patterns:
                                                    match = re.search(pattern, title, re.IGNORECASE)
                                                    if match:
                                                        unit_info = match.group(1)
                                                        break
                                                
                                                prices.append({
                                                    'price': price_num,
                                                    'title': title,
                                                    'unit': unit_info,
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
                                store_name = store.get('title', 'Unknown Store')
                                st.markdown(f"### {idx}. {store_name}")
                                
                                col1, col2 = st.columns(2)
                                with col1:
                                    if prices:
                                        min_price_item = min(prices, key=lambda x: x['price'])
                                        min_price = min_price_item['price']
                                        unit = min_price_item['unit']
                                        st.metric("💵 Best Price", f"${min_price:.2f}")
                                        st.caption(f"per {unit}")
                                    else:
                                        st.metric("💵 Price", "Not Available")
                                
                                with col2:
                                    st.metric("📍 Distance", f"{distance} mi")
                                
                                address = store.get('address', 'Address not available')
                                st.caption(f"📍 {address}")
                                
                                gps = store.get('gps_coordinates', {})
                                if gps:
                                    lat = gps.get('latitude')
                                    lng = gps.get('longitude')
                                    maps_link = f"https://www.google.com/maps/search/?api=1&query={lat},{lng}"
                                    st.link_button("🗺️ Open in Maps", maps_link, use_container_width=True)
                                
                                if prices:
                                    with st.expander(f"💰 View {len(prices)} price option(s)"):
                                        for price_item in sorted(prices, key=lambda x: x['price']):
                                            st.markdown(f"**{price_item['title']}**")
                                            st.markdown(f"**${price_item['price']:.2f}** per {price_item['unit']}")
                                            if price_item['link'] != '#':
                                                st.markdown(f"[View Product]({price_item['link']})")
                                            st.divider()
                                
                                with st.expander("ℹ️ Store Details"):
                                    phone = store.get('phone', 'N/A')
                                    st.write(f"**📞 Phone:** {phone}")
                                    
                                    hours = store.get('hours', 'N/A')
                                    st.write(f"**🕐 Hours:** {hours}")
                                    
                                    rating = store.get('rating', 'N/A')
                                    reviews = store.get('reviews', 0)
                                    if rating != 'N/A':
                                        st.write(f"**⭐ Rating:** {rating} ({reviews} reviews)")
                                    
                                    website = store.get('website', 'N/A')
                                    if website != 'N/A':
                                        st.write(f"**🌐 Website:** {website}")
                                
                                st.markdown("---")
                        
                        # Price Summary
                        st.markdown("### 📊 Price Summary")
                        
                        all_prices = []
                        for store_data in stores_with_prices:
                            if store_data['prices']:
                                min_price_item = min(store_data['prices'], key=lambda x: x['price'])
                                all_prices.append({
                                    'store': store_data['store_info']['store'].get('title', 'Unknown'),
                                    'price': min_price_item['price'],
                                    'unit': min_price_item['unit'],
                                    'distance': store_data['store_info']['distance']
                                })
                        
                        if all_prices:
                            all_prices.sort(key=lambda x: x['price'])
                            
                            st.success(f"🏆 **Best Deal:** {all_prices[0]['store']} - ${all_prices[0]['price']:.2f} per {all_prices[0]['unit']}")
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                st.metric("💰 Lowest Price", f"${all_prices[0]['price']:.2f}")
                                st.caption(f"per {all_prices[0]['unit']}")
                            with col2:
                                savings = all_prices[-1]['price'] - all_prices[0]['price']
                                st.metric("💵 Max Savings", f"${savings:.2f}")
                            
                            st.markdown("**All Stores:**")
                            for item in all_prices:
                                st.write(f"• **{item['store']}** - ${item['price']:.2f} per {item['unit']} ({item['distance']} mi)")
                        else:
                            st.warning("⚠️ No prices found")
                            st.info("""
                            **Why no prices?**
                            - Stores may not list prices online
                            - Try a more specific product name
                            - Call stores directly for prices
                            """)
            else:
                st.error("Unexpected response from search")

st.divider()
st.caption("Powered by SerpApi 🔍")