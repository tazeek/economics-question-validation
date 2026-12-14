import streamlit as st

def render_navigation(questions, current_index):

    st.subheader("Select a question")

    options = [
        f"{question['question_id']}"
        for question in questions
    ]

    selected_pos = st.selectbox(
        "✅ complete · 🟡 incomplete",
        options=range(len(questions)),
        format_func=lambda pos: options[pos],
        index=current_index,
    )

    return selected_pos

def render_question(question):

    st.markdown(f"### Question `{question['question_id']}`")

    st.markdown(f"**Question:** {question['prompt']}")

    with st.expander("Information about the question", expanded=True):
        st.markdown(f"**Knowledge Dimension:**")
        st.markdown(f"**Bloom Aspect:**")
        st.markdown(f"**Question Target:**")
        st.markdown(f"**Key Criteria:**")

    return None

def render_options():

    ...