from streamlit_scroll_to_top import scroll_to_here

from utils import *

import streamlit as st

st.set_page_config(
    page_title="Economics Question Validity Annotation",
    page_icon="📝",
    layout="wide",
)

if "scroll_to_top" in st.session_state:
    scroll_to_here(0, key="top_anchor")  # 0 ms delay
    st.session_state.scroll_to_top = False  # Reset state

def init_state():
    defaults = {"active_annotator": None, "progress": None, "current_index": 0, "login_error": ""}

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

def login_screen():

    st.title("Economics Essays Question Validation")
    st.markdown("## Welcome Back!")

    st.markdown("""
        Insert introductory information
    """)

    comments = None

    with st.form("login_form"):
        st.write("Sign-in with the annotator ID and password provided")

        user_id = st.text_input("Annotator ID")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)

    if submitted:

        if authenticate(user_id.strip(), password):

            progress = None

            try:
                progress = ... #load_progress(user_id.strip())
            except Exception as exc:
                st.error(f"Could not connect to the database: {exc}")
                return

            st.session_state.active_annotator = user_id.strip()
            st.session_state.progress = progress
            st.rerun()
        else:
            st.error("The annotator ID or password is incorrect")
    ...

def main():

    init_state()

    if "scroll_to_top" not in st.session_state:
        st.session_state.scroll_to_top = False

    # Login
    if not st.session_state.active_annotator:
        login_screen()
        return

    ...

if __name__ == "__main__":
    main()