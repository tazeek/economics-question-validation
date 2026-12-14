import streamlit as st

def authenticate(user_id, password):

    if user_id not in st.secrets:
        return False

    real_password = st.secrets[user_id]['password']

    if real_password != password:
        return False

    return True

    