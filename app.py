from streamlit_scroll_to_top import scroll_to_here

from database import *
from question_related import *
from utils import *

import streamlit as st
import uuid

st.set_page_config(
    page_title="Economics Question Validity Annotation",
    page_icon="📝",
    layout="wide",
)

if "scroll_to_top" in st.session_state:
    scroll_to_here(0, key="top_anchor")  # 0 ms delay
    st.session_state.scroll_to_top = False  # Reset state

def persist_current(show_success: bool = False):

    # For saving progress
    user_id = st.session_state.active_annotator
    progress = st.session_state.progress

    if not user_id or not progress or progress.get("status") == "completed":
        return
    
    save_progress(user_id, progress)

    if show_success:
        st.success("Progress saved to the database.")

def submit_all(comments: list[dict]):
    user_id = st.session_state.active_annotator
    progress = st.session_state.progress

    # Check if completed
    count = completed_count(comments, progress["annotations"])

    if count != len(comments):
        st.error(f"Please complete all comments before submitting. Completed: {count}/{len(comments)}.")
        return

    # Prepare the final submission
    final_json = build_final_submission(
        user_id=user_id, comments=comments, annotations=progress["annotations"],
        submission_reference=str(uuid.uuid4()), submitted_at=datetime.now(timezone.utc).isoformat(),
    )

    # Send the submission
    try:
        saved = finalize_submission(user_id, final_json)
    except Exception as exc:
        st.error(f"Could not save the final submission: {exc}")
        return
    
    st.session_state.progress = saved
    snapshot = saved.get("final_submission")

    if not snapshot:
        st.error("The finalized JSON snapshot is missing from the database record.")
        return

    # Send the email
    if saved.get("email_status") != "sent":
        attempt_email(snapshot)

    st.rerun()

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

def attempt_email(final_json: dict):
    user_id = st.session_state.active_annotator

    try:
        send_submission_email(user_id, final_json["submission_reference"], final_json)
        update_email_status(user_id, "sent")

        st.session_state.progress["email_status"] = "sent"
        st.success("Final JSON emailed to the researcher.")

    except Exception as exc:

        update_email_status(user_id, "failed")
        st.session_state.progress["email_status"] = "failed"
        st.error(f"The submission is safely stored in MongoDB, but the email could not be confirmed: {exc}")

def retry_email():
    user_id = st.session_state.active_annotator
    snapshot = get_final_submission(user_id)
    if not snapshot:
        st.error("No finalized submission was found to email.")
        return
    attempt_email(snapshot)
    st.rerun()

def render_completed():

    progress = st.session_state.progress
    st.title("Submission completed")
    st.success("Your final annotation snapshot is stored in the database.")

    snapshot = progress.get("final_submission") or {}
    st.write(f"Submission reference: `{snapshot.get('submission_reference', 'Unavailable')}`")
    st.write(f"Email status: **{progress.get('email_status', 'unknown')}**")

    if progress.get("email_status") == "failed":
        if st.button("Retry email to researcher", type="primary"):
            retry_email()
    
    st.info("This account's submission is locked after final submission. Contact the researcher if a correction is needed.")
    if st.button("Sign out"):
        st.session_state.active_annotator = None
        st.session_state.progress = None
        st.session_state.current_index = 0
        st.rerun()

def render_app(questions):

    # Load the progress
    user_id = st.session_state.active_annotator
    progress = st.session_state.progress

    if progress.get("status") == "completed":
        render_completed()
        return

    # Load the annotations and display
    annotations = progress.setdefault("annotations", {})
    total = len(questions)
    done = completed_count(questions, annotations)

    st.title("Economics Essay: Question Annotation")
    st.markdown(f"Signed in as `{user_id}`")
    st.progress(done / total, text=f"Completed {done} of {total} questions")

    if st.button("Submit all annotations", type="primary", use_container_width=True):
        submit_all(questions)

    # Get the current index of the previous session
    index = st.session_state.current_index

    # For the sidebar
    with st.sidebar:

        possible_new_index = render_navigation(questions, annotations, index)

        # Re-run if it is different
        # We also need to ensure that this new index is not overwritten
        if possible_new_index != index:
            st.session_state.current_index = possible_new_index
            st.session_state.can_ignore = True
            st.rerun()

        # Add information: Bloom and Knowledge
        st.markdown("""
        ### Bloom's Taxonomy

        Bloom's Taxonomy describes the level of thinking or cognitive skill required to answer a question.

        - **Knowledge:** Recall or recognise previously learned facts, concepts, or information.
        - **Comprehension:** Explain, interpret, or summarise information to demonstrate understanding.
        - **Application:** Use learned knowledge, concepts, or methods to solve a problem or address a situation.
        - **Analysis:** Break information into parts and examine relationships, patterns, or underlying causes.
        - **Synthesis:** Combine ideas or information to develop something new, such as a solution, argument, or proposal.
        - **Evaluation:** Make judgements or assess information based on criteria, evidence, or standards.

        ### Knowledge Dimension

        The Knowledge Dimension describes the type of knowledge that a question expects students to demonstrate.

        - **Factual:** Basic information, terminology, details, or specific facts that students need to know.
        - **Conceptual:** Understanding of principles, theories, categories, and relationships between ideas.
        - **Procedural:** Knowledge of methods, techniques, processes, or steps required to perform a task.
        - **Metacognitive:** Awareness and understanding of one's own thinking, learning strategies, and approaches to solving problems.
        """)

        # For signing out
        if st.button("Sign out", use_container_width=True):
            try:
                persist_current()
            except Exception as exc:
                st.error(f"Could not save progress before signing out: {exc}")
                return
            
            st.session_state.active_annotator = None
            st.session_state.progress = None
            st.session_state.current_index = 0
            st.rerun()

    # Get the current index of the previous session
    index = st.session_state.current_index
    question = questions[index]
    question_id = str(question["question_id"])

    # Old annotations
    current_labels = get_annotation(annotations, question_id)

    # Question information
    render_question(question)

    with st.form(f"annotation_form_{question_id}"):

        # Create the render
        question_stage = render_options(question, current_labels.get('question_results', {}))

        # Save once all done
        save_clicked = st.form_submit_button("Save results", type="primary", use_container_width=True)

        if save_clicked:

            # Prepare database storage
            candidate = {
                "question_results": question_stage,
                "completed": False,
                "last_saved_at": datetime.now(timezone.utc).isoformat()
            }

            # Check for completion
            incomplete = False

            if not is_comment_complete(candidate):
                st.error("This annotation cannot be marked complete yet. Fill all required fields.")
                incomplete = True

            if not incomplete:
                candidate["completed"] = True

                # Save to the database
                annotations[question_id] = candidate
                progress["annotations"] = annotations

            # Save to the database
                try:
                    save_progress(user_id, progress)
                    st.session_state.progress = progress
                    st.success("Comment saved to MongoDB.")

                    next_index = find_next_incomplete(questions, annotations, st.session_state.current_index)
                    st.session_state.current_index = next_index
                    st.session_state.can_ignore = False
                    st.session_state.scroll_to_top = True
                    st.rerun()

                except Exception as exc:
                    st.error(f"Could not save this comment: {exc}")

            pass

    return None

def login_screen():

    st.title("Economics Essays Question Validation")

    st.markdown("""
    ### Introduction to the Annotation Task

    Thank you for participating in this annotation exercise. The purpose of this exercise is to evaluate the validity and alignment of a set of undergraduate Economics questions based on **Bloom's Taxonomy** and the **Knowledge Dimension**.

    Each question is accompanied by:
    - Its intended learning target
    - Learning outcome
    - Bloom's Taxonomy level
    - Knowledge Dimension

    For each question, please assess whether it appropriately reflects:
    - The specified Bloom's Taxonomy level
    - The specified Knowledge Dimension
    - The expected level of undergraduate Economics knowledge

    You will also be asked to evaluate:
    - Accuracy of the terminology
    - Clarity of the question
    - Alignment with the stated learning target and learning outcome

    Please select **Yes**, **No**, or **Partially** for each evaluation criterion.

    ### Note on Bloom's Taxonomy and Knowledge Dimension

    Some questions may involve overlapping Bloom's Taxonomy levels or Knowledge Dimensions. This is expected, as a single question may require students to use multiple cognitive processes or types of knowledge.

    When evaluating such questions, please consider the **most dominant cognitive process** required to answer the question for Bloom's Taxonomy, and the **most dominant type of knowledge** being assessed for the Knowledge Dimension. 
    
    Focus on what students are primarily expected to demonstrate rather than every possible skill or type of knowledge involved.

    You may provide additional comments, explanations, or suggestions wherever necessary. In particular, if you identify any ambiguity, misalignment, or area for improvement, please explain your reasoning and suggest how the question could be revised.

    Your feedback will help identify potential weaknesses in the questions and improve their clarity, accuracy, and alignment with the intended learning objectives.
    """)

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

    return None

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