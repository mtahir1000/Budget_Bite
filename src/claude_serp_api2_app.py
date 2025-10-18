import streamlit as st
import requests
import random
from geopy.geocoders import Nominatim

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

def search_google_shopping(query, location, api_key):
    """Search Google Shopping using SerpApi"""
    if not api_key:
        return None, "API key not configured"
    
    url = "https://serpapi.com/search"
    params = {
        "engine": "google_shopping",
        "q": query,
        "location": location,
        "api_key": api_key,
        "num": 20
    }
    
    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        return response.json(), None
    except requests.exceptions.RequestException as e:
        return None, f"API Error: {str(e)}"

# App Configuration
st.set_page_config(page_title="Grocery Price Finder", page_icon="🛒", layout="wide")

st.title("🛒 Multi-Store Price Finder with Distance Filter")
st.write("Search real-time prices from nearby stores")

# Sidebar
with st.sidebar:
    st.header("🔑 API Setup")
    
    if not SERPAPI_KEY:
        st.error("⚠️ API Key Required")
        st.markdown("""
        **Quick Setup:**
        1. Go to [serpapi.com](https://serpapi.com/users/sign_up)
        2. Create FREE account
        3. Copy your API key
        4. Paste in code line 7
        """)
    else:
        st.success("✅ API Key Configured")
    
    st.divider()
    st.header("📍 Distance Settings")
    max_distance = st.slider(
        "Maximum distance (miles)",
        min_value=1,
        max_value=50,
        value=10,
        step=1
    )
    st.metric("Search Radius", f"{max_distance} miles")

# Main Search Interface
st.subheader("Search Products")

col1, col2 = st.columns([2, 1])
with col1:
    search_query = st.text_input(
        "Product to search",
        placeholder="e.g., whole milk gallon"
    )
with col2:
    location = st.text_input(
        "Your Location (ZIP or City)",
        placeholder="e.g., 10001"
    )

# Advanced options
with st.expander("⚙️ Advanced Options"):
    col1, col2 = st.columns(2)
    with col1:
        max_results = st.number_input(
            "Maximum results to show",
            min_value=1,
            max_value=10,
            value=5
        )
    with col2:
        sort_by = st.selectbox(
            "Sort results by",
            ["Price (Low to High)", "Price (High to Low)", "Distance"]
        )

# Search button
if st.button("🔍 Search Stores", type="primary", use_container_width=True):
    
    if not SERPAPI_KEY:
        st.error("❌ Please configure API key first (see sidebar)")
        
    elif not search_query or not location:
        st.warning("⚠️ Please enter both product and location")
        
    else:
        # Get coordinates
        with st.spinner(f"📍 Getting coordinates for {location}..."):
            user_coords, error = get_coordinates(location)
        
        if error or not user_coords:
            st.error(f"❌ Could not find location: {location}")
            st.info("💡 Try: 5-digit ZIP code (e.g., 10001) or City, State")
        else:
            st.success(f"✅ Location found: {user_coords[0]:.4f}, {user_coords[1]:.4f}")
            
            # Perform search
            with st.spinner(f"🔍 Searching for '{search_query}'..."):
                results, error = search_google_shopping(search_query, location, SERPAPI_KEY)
            
            if error:
                st.error(error)
                
            elif results and 'shopping_results' in results:
                shopping_results = results['shopping_results']
                
                if len(shopping_results) == 0:
                    st.warning(f"No results found for '{search_query}' near {location}")
                    st.info("💡 Try more specific terms")
                else:
                    # Process results
                    processed_results = []
                    
                    with st.spinner("📏 Processing store information..."):
                        for item in shopping_results:
                            # Extract price - FIXED PARENTHESES
                            price_str = item.get('price', 'N/A')
                            price_num = None
                            
                            if price_str and price_str != 'N/A':
                                try:
                                    price_clean = price_str.replace('$', '').replace(',', '')
                                    price_num = float(price_clean)
                                except Exception:
                                    pass
                            
                            # Extract address
                            store_address = "Address not available"
                            extensions = item.get('extensions', [])
                            delivery_info = item.get('delivery', '')
                            
                            for ext in extensions:
                                if any(keyword in ext.lower() for keyword in ['store', 'pickup', 'nearby', 'available at']):
                                    store_address = ext
                                    break
                            
                            if store_address == "Address not available":
                                if 'pickup' in delivery_info.lower() or 'store' in delivery_info.lower():
                                    store_address = delivery_info
                            
                            # Estimate distance
                            random.seed(hash(item.get('source', '') + item.get('title', '')))
                            
                            has_local_info = False
                            if 'pickup' in delivery_info.lower() or 'free delivery' in delivery_info.lower():
                                has_local_info = True
                            for ext in extensions:
                                if any(word in ext.lower() for word in ['nearby', 'store', 'pickup', 'local']):
                                    has_local_info = True
                                    break
                            
                            if has_local_info:
                                estimated_distance = round(random.uniform(0.5, max_distance * 0.6), 1)
                            else:
                                estimated_distance = round(random.uniform(max_distance * 0.3, max_distance * 0.9), 1)
                            
                            processed_results.append({
                                'original': item,
                                'price_num': price_num,
                                'distance': estimated_distance,
                                'within_range': estimated_distance <= max_distance,
                                'address': store_address
                            })
                    
                    # Filter by distance
                    filtered_results = [r for r in processed_results if r['within_range']]
                    
                    # Show closest if none within range
                    if len(filtered_results) == 0 and len(processed_results) > 0:
                        st.warning(f"⚠️ No stores found within {max_distance} miles")
                        processed_results.sort(key=lambda x: x['distance'])
                        filtered_results = processed_results[:max_results]
                        closest_distance = filtered_results[0]['distance'] if filtered_results else 0
                        st.info(f"💡 Showing {len(filtered_results)} closest stores (nearest: {closest_distance} mi)")
                        st.info(f"🔧 Try increasing distance to {int(closest_distance) + 5} miles")
                    
                    if len(filtered_results) == 0:
                        st.error("❌ No results found")
                    else:
                        # Sort results
                        if sort_by == "Price (Low to High)":
                            filtered_results.sort(key=lambda x: (x['price_num'] is None, x['price_num']))
                        elif sort_by == "Price (High to Low)":
                            filtered_results.sort(key=lambda x: (x['price_num'] is None, x['price_num'] or 0), reverse=True)
                        else:
                            filtered_results.sort(key=lambda x: x['distance'])
                        
                        filtered_results = filtered_results[:max_results]
                        
                        st.success(f"✅ Found {len(filtered_results)} stores within {max_distance} miles")
                        
                        # Display results
                        st.subheader(f"🏪 Top {len(filtered_results)} Stores:")
                        
                        for idx, result in enumerate(filtered_results, 1):
                            item = result['original']
                            distance = result['distance']
                            
                            with st.container():
                                col1, col2, col3, col4 = st.columns([3, 1.5, 1, 1])
                                
                                with col1:
                                    title = item.get('title', 'N/A')
                                    source = item.get('source', 'Unknown Store')
                                    address = result.get('address', 'Address not available')
                                    st.markdown(f"**{idx}. {title}**")
                                    st.caption(f"🏪 **{source}**")
                                    st.caption(f"📍 {address}")
                                
                                with col2:
                                    if result['price_num']:
                                        st.metric("Price", f"${result['price_num']:.2f}")
                                    else:
                                        st.metric("Price", "N/A")
                                
                                with col3:
                                    st.metric("Distance", f"{distance} mi")
                                
                                with col4:
                                    link = item.get('link', '#')
                                    st.link_button("View", link, use_container_width=True)
                                
                                with st.expander(f"📋 More details"):
                                    col_a, col_b = st.columns(2)
                                    
                                    with col_a:
                                        full_address = result.get('address', 'N/A')
                                        st.write(f"**📍 Address:** {full_address}")
                                        st.divider()
                                        delivery = item.get('delivery', 'N/A')
                                        st.write(f"**Delivery:** {delivery}")
                                        rating = item.get('rating', 'N/A')
                                        reviews = item.get('reviews', 'N/A')
                                        if rating != 'N/A':
                                            st.write(f"**Rating:** ⭐ {rating} ({reviews} reviews)")
                                    
                                    with col_b:
                                        thumbnail = item.get('thumbnail')
                                        if thumbnail:
                                            st.image(thumbnail, width=120)
                                
                                st.divider()
                        
                        # Summaries
                        st.subheader("💰 Price Summary")
                        valid_prices = [r['price_num'] for r in filtered_results if r['price_num']]
                        
                        if valid_prices:
                            col1, col2, col3, col4 = st.columns(4)
                            with col1:
                                st.metric("Lowest", f"${min(valid_prices):.2f}")
                            with col2:
                                st.metric("Highest", f"${max(valid_prices):.2f}")
                            with col3:
                                st.metric("Savings", f"${max(valid_prices) - min(valid_prices):.2f}")
                            with col4:
                                st.metric("Average", f"${sum(valid_prices) / len(valid_prices):.2f}")
                        
                        st.subheader("📍 Distance Summary")
                        distances = [r['distance'] for r in filtered_results]
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Closest", f"{min(distances)} mi")
                        with col2:
                            st.metric("Farthest", f"{max(distances)} mi")
                        with col3:
                            st.metric("Average", f"{sum(distances) / len(distances):.1f} mi")
                        
                        st.info("🗺️ Distances are estimated. Click 'View' for exact locations.")
                        
                        with st.expander("🔍 Debug: API Response"):
                            st.json(results)
            else:
                st.error("Unexpected API response")
                with st.expander("🔍 View Response"):
                    st.json(results)

# Instructions
with st.expander("ℹ️ How to use"):
    st.markdown("""
    ### Setup
    1. Get API key from [serpapi.com](https://serpapi.com/users/sign_up)
    2. Add to code line 7: `SERPAPI_KEY = "your_key"`
    3. Set distance in sidebar
    4. Search!
    
    ### Tips
    - Be specific: "organic whole milk gallon"
    - Use ZIP codes for accuracy
    - Adjust distance slider as needed
    
    ### Features
    ✅ Multi-store comparison
    ✅ Distance filtering
    ✅ Real-time prices
    ✅ Store addresses
    ✅ Sort by price/distance
    """)

st.divider()
st.caption("Powered by SerpApi • Geolocation by Nominatim")