from streamlit_scroll_to_top import scroll_to_here

from question_related import *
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

def render_app(questions):

    # Get the current index of the previous session
    index = st.session_state.current_index
    question = questions[index]
    question_id = str(question["question_id"])

    # For the sidebar
    with st.sidebar:

        render_navigation(questions, index)

    # Question information
    render_question(question)

    #with st.form(f"annotation_form_{question_id}"):

        # Create the render
    #    question_stage = render_question(question)

        # Save once all done
    #    save_clicked = st.form_submit_button("Save results", type="primary", use_container_width=True)

    return None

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

def main():

    init_state()
    print(st.secrets)

    if "scroll_to_top" not in st.session_state:
        st.session_state.scroll_to_top = False

    # Login
    if not st.session_state.active_annotator:
        login_screen()
        return

    # Load the questions data
    user_id = st.session_state.active_annotator
    questions = load_question_list()
    print(questions)

    # Get the next selected index (For progress update)
    st.session_state.current_index = 0
    
    # Create the app layout
    render_app(questions)

if __name__ == "__main__":
    main()