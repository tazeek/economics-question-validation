import streamlit as st

def render_navigation(questions):

    st.subheader("Select a question")

    options = []

    selected_pos = st.selectbox()

    return selected_pos

def render_question(question):

    st.markdown(f"### Question `{question['question_id']}`")

    st.markdown(f"**Question:** {question['prompt']}")

    with st.expander("Information about the question", expanded=True):
        st.mardown(f"**Knowledge Dimension:**")
        st.mardown(f"**Bloom Aspect:**")
        st.markdown(f"**Question Target:**")
        st.markdown(f"**Key Criteria:**")

    return None

def render_options():

    ...