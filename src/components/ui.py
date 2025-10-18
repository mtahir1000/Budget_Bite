import streamlit as st

def create_input_fields():
    grocery_item = st.text_input("Enter grocery item:")
    location = st.text_input("Enter zip code or city:")
    distance = st.number_input("Enter distance in miles from home:", min_value=0.0, step=0.1)
    return grocery_item, location, distance

def create_search_button(callback):
    if st.button("Find Grocery Stores"):
        callback()