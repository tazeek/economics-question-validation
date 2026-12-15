from streamlit_scroll_to_top import scroll_to_here

from database import *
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

def find_next_incomplete(questions, annotations, current_index):

    for idx, question in enumerate(questions):
        question_id = question["question_id"]
        state = annotations.get(question_id, {})

        if not state.get("completed", False):
            return idx

    # All comments are completed so we stay on the current page
    return current_index

def render_app(questions):

    # Get the current index of the previous session
    index = st.session_state.current_index
    question = questions[index]
    question_id = str(question["question_id"])

    # For the sidebar
    with st.sidebar:

        possible_new_index = render_navigation(questions, index)

        # Re-run if it is different
        # We also need to ensure that this new index is not overwritten
        if possible_new_index != index:
            st.session_state.current_index = possible_new_index
            st.session_state.can_ignore = True
            st.rerun()

    # Question information
    render_question(question)

    with st.form(f"annotation_form_{question_id}"):

        # Create the render
        question_stage = render_options(question)

        # Save once all done
        save_clicked = st.form_submit_button("Save results", type="primary", use_container_width=True)

        if save_clicked:

            # Prepare database storage

            # Check for completion

            # Save to the database

            # Find the next incomplete one
            pass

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
                progress = load_progress(user_id.strip())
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

    if "scroll_to_top" not in st.session_state:
        st.session_state.scroll_to_top = False

    # Login
    if not st.session_state.active_annotator:
        login_screen()
        return

    # Load the questions data
    user_id = st.session_state.active_annotator
    questions = load_question_list()

    # Get the next selected index (For progress update)
    if ('can_ignore' in st.session_state) and st.session_state.can_ignore:
        pass
    else:
        st.session_state.current_index = find_next_incomplete(questions,st.session_state.progress['annotations'],0)
    
    # Check for active annotator from the database
    # Load the progress from what was completed
    if st.session_state.get("active_annotator") != st.session_state.get("progress", {}).get("user_id"):
        st.session_state.progress = load_progress(st.session_state.active_annotator)
    
    # Create the app layout
    render_app(questions)

if __name__ == "__main__":
    main()