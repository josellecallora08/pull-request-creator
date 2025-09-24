# app.py
import os
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

BYTEPLUS_TOKEN = os.getenv("BYTEPLUS_TOKEN")
ENDPOINT = "https://ark.ap-southeast.bytepluses.com/api/v3/chat/completions"

def generate_pr(commit_text: str):
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {BYTEPLUS_TOKEN}"
    }
    payload = {
        "model": "seed-1-6-250915",
        "messages": [
            {
                "role": "system",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "You are an assistant that writes GitHub pull request titles and descriptions. "
                            "Always output strictly in markdown format with two sections:\n\n"
                            "## PR Title\n<one-line title>\n\n"
                            "## PR Description\n<detailed multiline description with bullet points>"
                        )
                    }
                ]
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": f"Generate a pull request title and description for these commits:\n\n{commit_text}"
                    }
                ]
            }
        ]
    }
    response = requests.post(ENDPOINT, headers=headers, json=payload)
    response.raise_for_status()
    data = response.json()

    choice = data["choices"][0]["message"]["content"]
    if isinstance(choice, list):
        text_output = "".join([c.get("text", "") for c in choice if c.get("type") == "text"])
    elif isinstance(choice, str):
        text_output = choice
    else:
        raise ValueError(f"Unexpected response format: {choice}")

    # Split sections
    title, description = None, None
    parts = text_output.split("## PR Description")
    if len(parts) == 2:
        title_block = parts[0].replace("## PR Title", "").strip()
        description_block = parts[1].strip()
        title = f"## PR Title\n{title_block}"
        description = f"## PR Description\n{description_block}"
    else:
        # fallback to raw output
        title, description = text_output, ""

    return title, description

# Streamlit UI
st.title("📌 PR Title & Description Generator (BytePlus Ark)")

commit_text = st.text_area("Paste commit messages or code diff:")

if st.button("Generate PR"):
    if not commit_text.strip():
        st.warning("Please enter commit messages or a diff.")
    else:
        with st.spinner("Generating with BytePlus..."):
            try:
                title, description = generate_pr(commit_text)

                if title:
                    st.subheader("PR Title (Markdown)")
                    st.code(title, language="markdown")

                if description:
                    st.subheader("PR Description (Markdown)")
                    st.code(description, language="markdown")

            except Exception as e:
                st.error(f"Error: {e}")
