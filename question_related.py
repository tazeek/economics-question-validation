import streamlit as st

CRITERIA = {
    "undergraduate_level":
        "Does the question fit the level of undergraduate economics students?",

    "terminology_accuracy":
        "Are the terminologies used in the question accurate?",

    "bloom_clarity":
        "Is the question clear and understandable enough, in accordance with the given Bloom's taxonomy?",

    "dimension_alignment":
        "Does the question accurately reflect the dimension specified?",

    "learning_alignment":
        "Does the question fit the learning outcome and target?"
}

OPTIONS = [
    "Yes",
    "No",
    "Partially"
]

def _index(options: list, value):

    try:
        return options.index(value)
    except ValueError:
        return None

def render_navigation(questions, annotations, current_index):

    st.subheader("Select a question")

    # Show completion status for every comment.
    options = [
        f"{'✅' if annotations.get(question['question_id'], {}).get('completed') else '🟡'}  "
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
        st.markdown(f"**Knowledge Dimension:** {question['knowledge_dimension']}")
        st.markdown(f"**Bloom Aspect:** {question['bloom']}")
        st.markdown(f"**Question Target:** {question['evaluate']}")
        st.markdown(f"**Key Criteria:** {question['key_aspect']}")

    return None

def render_options(question, saved):

    st.markdown("## Validation")
    question_id = question['question_id']

    undergrad_level_ok = st.radio(
        f"Does the question fit the level of undergraduate economics students?",
        OPTIONS, key=f"undergrad_level_{question_id}",
        index=_index(OPTIONS, saved.get("undergrad_level_verdict")),
        horizontal=True
    )

    terminology_acc_ok = st.radio(
        f"Are the terminologies used in the question accurate?",
        OPTIONS, key=f"terminology_acc_{question_id}",
        index=_index(OPTIONS, saved.get("terminology_acc_verdict")),
        horizontal=True
    )

    bloom_clarity_ok = st.radio(
        f"Is the question clear and understandable enough, in accordance with the given Bloom's taxonomy?",
        OPTIONS, key=f"bloom_clarity_{question_id}",
        index=_index(OPTIONS, saved.get("bloom_clarity_verdict")),
        horizontal=True
    )

    dimension_alignment_ok = st.radio(
        f"Does the question accurately reflect the dimension specified?",
        OPTIONS, key=f"dimension_alignment_{question_id}",
        index=_index(OPTIONS, saved.get("dimension_alignment_verdict")),
        horizontal=True
    )

    learning_alignment_ok = st.radio(
        f"Does the question fit the learning outcome and target?",
        OPTIONS, key=f"learning_alignment_{question_id}",
        index=_index(OPTIONS, saved.get("learning_alignment_verdict")),
        horizontal=True
    )

    comment = st.text_area(
        "Suggest reasons for answering",
        value=saved.get("answering_reasons", "")
    )

    revision = st.text_area(
        "Suggestions for revision",
        value=saved.get("suggestions_reasons", "")
    )

    return {
        "undergrad_level_verdict": undergrad_level_ok,
        "terminology_acc_verdict": terminology_acc_ok,
        "bloom_clarity_verdict": bloom_clarity_ok,
        "dimension_alignment_verdict": dimension_alignment_ok,
        "learning_alignment_verdict": learning_alignment_ok,
        "answering_reasons": comment,
        "suggestions_reasons": revision
    }

def _index(options: list, value):

    try:
        return options.index(value)
    except ValueError:
        return None
