
import streamlit as st

def apply_styling():

    st.markdown("""
        <style>

        /* Main page background */
        .stApp {
            background-color: #F8F5F0;
        }

        /* Dashboard title */
        .stApp h1 {
            color: #513B35 !important;
            font-size: 40px !important;
            font-weight: bold !important;
        }

        /* Section headings */
        .stApp h2, .stApp h3 {
            color: #513B35 !important;
        }

        /* Sidebar background */
        [data-testid="stSidebar"] {
            background-color: #E8DED5;
        }

        /* Sidebar headings */
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            color: #513B35 !important;
        }

        /* Buttons */
        .stButton button {
            background-color: #513B35;
            color: white;
            border-radius: 8px;
        }

        </style>
    """, unsafe_allow_html=True)
