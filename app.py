"""DocuMind: a small customer-support chat page."""
import streamlit as st

from assistant import ask
from order_assistant import answer_order_question
from order_dashboard import render_dashboard

st.title("DocuMind")

if "messages" not in st.session_state:
    st.session_state.messages = []

support_tab, dashboard_tab = st.tabs(["Support Chat", "Order Dashboard"])

with support_tab:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            content = message["text"]
            if isinstance(content, dict) and content.get("type") == "order_card":
                st.subheader(f"Order {content['order_id']}")
                st.write(f"**Product:** {content['product']}")
                st.write(f"**Status:** {content['status']}")
                st.write(f"**Placed:** {content['placed']}")
                for policy in content["policies"]:
                    st.write(f"**{policy['title']}**")
                    st.write(policy["text"])
            else:
                st.write(content)

    question = st.chat_input("Ask about returns, delivery or products")
    if question:
        st.chat_message("user").write(question)
        answer = answer_order_question(question)
        if answer is None:
            answer = ask(question)
        with st.chat_message("assistant"):
            if isinstance(answer, dict) and answer.get("type") == "order_card":
                st.subheader(f"Order {answer['order_id']}")
                st.write(f"**Product:** {answer['product']}")
                st.write(f"**Status:** {answer['status']}")
                st.write(f"**Placed:** {answer['placed']}")
                for policy in answer["policies"]:
                    st.write(f"**{policy['title']}**")
                    st.write(policy["text"])
            else:
                st.write(answer)
        st.session_state.messages.append({"role": "user", "text": question})
        st.session_state.messages.append({"role": "assistant", "text": answer})

with dashboard_tab:
    render_dashboard()
