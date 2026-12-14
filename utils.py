
from pathlib import Path

import pandas as pd
import streamlit as st

import json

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

    