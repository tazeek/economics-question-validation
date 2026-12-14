from streamlit_scroll_to_top import scroll_to_here

import streamlit as st

st.set_page_config(
    page_title="Economics Question Validity Annotation",
    page_icon="📝",
    layout="wide",
)

if "scroll_to_top" in st.session_state:
    scroll_to_here(0, key="top_anchor")  # 0 ms delay
    st.session_state.scroll_to_top = False  # Reset state

def main():

    ...

if __name__ == "__main__":
    main()