
from pathlib import Path

import pandas as pd
import streamlit as st

import json
import smtplib
from email.message import EmailMessage
from typing import Any

def is_comment_complete(annotation: dict) -> bool:

    # Check for Stage A
    stage_a = annotation.get("question_results", {})
    required_a = ["undergrad_level_verdict", "terminology_acc_verdict", "bloom_clarity_verdict", "dimension_alignment_verdict", "learning_alignment_verdict"]

    if any(not stage_a.get(key) for key in required_a):
        return False
        
    return True

def get_annotation(annotations: dict, question_id: str) -> dict:

    # Get the annotation of the current question
    return annotations.get(str(question_id), {})

def completed_count(questions: list[dict], annotations: dict) -> int:

    # Find the number of comments completed
    return sum(bool(annotations.get(str(c["question_id"]), {}).get("completed")) for c in questions)


def authenticate(user_id, password):

    if user_id not in st.secrets:
        return False

    real_password = st.secrets[user_id]['password']

    if real_password != password:
        return False

    return True

def load_question_list():

    path = Path('question_list.json')

    if not path.exists():
        raise FileNotFoundError(f"Could not find {path.resolve()}")

    with open(f'question_list.json', "r", encoding="utf-8") as f:
        all_comments = json.load(f) 

    # Convert to Dataframe and add the ID
    df = pd.DataFrame(all_comments)
    df["question_id"] = [f"QUES_{i}" for i in range(1, len(df) + 1)]

    return df.to_dict(orient="records")

def send_submission_email(user_id: str, submission_reference: str, final_json: dict) -> None:
    
    config = st.secrets["email"]
    recipients = list(config["recipients"])
    
    if not recipients:
        raise ValueError("No email recipients are configured in Streamlit secrets.")

    # Prepare the email subjects
    message = EmailMessage()
    message["Subject"] = f"Annotation submission completed — {user_id}"
    message["From"] = config["smtp_user"]
    message["To"] = ", ".join(recipients)

    # Prepare the message content
    message.set_content(
        "An annotation submission has been completed.\n\n"
        f"Annotator ID: {user_id}\nSubmission reference: {submission_reference}\n\n"
        "The finalized annotation data is attached as a JSON file.\n"
    )

    # Attach the JSON file
    payload = json.dumps(final_json, ensure_ascii=False, indent=2, default=str).encode("utf-8")
    safe_user_id = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in user_id)
    message.add_attachment(payload, maintype="application", subtype="json", filename=f"{safe_user_id}_annotations.json")

    # Send the email
    with smtplib.SMTP(config["smtp_host"], int(config["smtp_port"]), timeout=30) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(config["smtp_user"], config["smtp_password"])
        server.send_message(message)

def build_final_submission(user_id: str, comments: list[dict], annotations: dict, submission_reference: str, submitted_at: str) -> dict[str, Any]:
    
    return {
        "schema_version": "1.0",
        "annotator_id": user_id,
        "submission_reference": submission_reference,
        "submitted": True,
        "submitted_at": submitted_at,
        "total_comments": len(comments),
        "completed_comments": completed_count(comments, annotations),
        "annotations": annotations,
    }

    