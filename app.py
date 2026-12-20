from __future__ import annotations

from pathlib import Path

import streamlit as st

from src.gemini_service import DEFAULT_MODEL, generate_and_review

st.set_page_config(page_title="Policy-grounded support checker", page_icon="🧾", layout="wide")
st.title("Policy-grounded support checker")
st.caption("Draft a customer-support answer from a policy, then review each claim against that policy.")
st.warning(
    "Gemini Free-tier requests may be used by Google to improve its products. Use only fictional, public, or synthetic policies and questions here; do not enter confidential company material or personal customer data."
)

sample_path = Path(__file__).parent / "examples" / "company_policy.md"
sample_policy = sample_path.read_text(encoding="utf-8")

with st.sidebar:
    st.header("Policy source")
    uploaded = st.file_uploader("Load a .txt or .md policy", type=["txt", "md"])
    if uploaded:
        try:
            sample_policy = uploaded.getvalue().decode("utf-8")
        except UnicodeDecodeError:
            st.error("The policy file must be UTF-8 text.")
    st.caption("The policy stays in this local app and is sent to Gemini when you generate and review an answer.")
    policy = st.text_area("Company policy", value=sample_policy, height=320)
    model = st.text_input("Gemini model", value=DEFAULT_MODEL, help="Defaults to the Gemini Hydrogen model ID. Change only if your AI Studio key supports another model.")

st.subheader("Customer question")
question = st.text_area("What did the customer ask?", height=100, placeholder="Can I return an opened item after 20 days?")
run = st.button("Draft answer and check grounding", type="primary", disabled=not question.strip() or not policy.strip())

if run:
    with st.spinner("Gemini is drafting and reviewing the answer…"):
        try:
            result = generate_and_review(policy, question, model=model.strip() or DEFAULT_MODEL)
        except Exception as exc:
            st.error(f"Could not complete the Gemini request: {exc}")
        else:
            st.subheader("Draft answer")
            st.write(result.answer)
            st.subheader("Claim review")
            if not result.claims:
                st.info("No claims were found in the answer.")
            for item in result.claims:
                with st.container(border=True):
                    st.markdown(f"**{item.verdict.upper()}** · {item.claim}")
                    if item.evidence:
                        st.markdown(f"> Policy evidence: {item.evidence}")
                    st.caption(item.reason)
            st.caption("Model reviews are fallible. Read every claim and its quoted evidence before sending an answer to a customer.")

with st.expander("How this works"):
    st.markdown(
        "1. Gemini drafts an answer using the policy and question.\n"
        "2. Gemini reviews each answer sentence as supported, contradicted, unsupported, or uncertain.\n"
        "3. The app checks that every evidence quote appears exactly in the policy; missing or invalid quotes are downgraded to uncertain.\n\n"
        "This is a review aid, not an automatic approval system. A matching quote may still fail to prove the whole claim."
    )
