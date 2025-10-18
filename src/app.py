import streamlit as st
from components.ui import create_input_fields
from services.store_finder import find_grocery_stores

def main():
    st.title("Budget Bite")
    st.header("Find Grocery Stores Near You")

    grocery_item, location, distance = create_input_fields()

    if st.button("Find Stores"):
        if grocery_item and location and distance:
            stores = find_grocery_stores(grocery_item, location, distance)
            if stores:
                st.success("Stores found:")
                for store in stores:
                    st.write(store)
            else:
                st.warning("No stores found.")
        else:
            st.error("Please fill in all fields.")

if __name__ == "__main__":
    main()