"""Very small Streamlit demo UI for the Enterprise QnA Agent.

This file provides a minimal interactive interface to send a single
question to the backend and display the answer. It is intentionally
lightweight for quick demos; production UIs should handle sessions,
streaming, and error states more robustly.
"""

import streamlit as st

from agents.supervisor import answer


st.set_page_config(page_title="Enterprise QnA Agent")
st.title("Enterprise FMCG QnA Agent")
question = st.text_input("Ask about sales, inventory, campaigns, or internal reports")
if question:
    result = answer(question, st.session_state.get("session_id"))
    st.session_state["session_id"] = result["session_id"]
    st.markdown(result["answer"])
    if result["sources"]:
        st.caption("Sources: " + ", ".join(result["sources"]))
