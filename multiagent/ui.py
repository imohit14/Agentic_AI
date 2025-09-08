# import streamlit as st
# import asyncio
# from main import run_multi_agent
# import time

# st.title("Multi-Agent Assistant")

# # Initialize session state
# if "message_history" not in st.session_state:
#     st.session_state["message_history"] = []

# # Display past messages
# for message in st.session_state["message_history"]:
#     with st.chat_message(message["role"]):
#         st.text(message["content"])

# # Chat input
# user_input = st.chat_input("Your prompt")
# if user_input:
#     # Save user input
#     st.session_state["message_history"].append(
#         {"role": "user", "content": user_input}
#     )
#     with st.chat_message("user"):
#         st.text(user_input)

#     # Run agent (async)
#     assistant_response = asyncio.run(run_multi_agent(user_input))

#     # Save assistant response
#     st.session_state["message_history"].append(
#         {"role": "assistant", "content": assistant_response}
#     )
#     with st.chat_message("assistant"):
#         st.text(assistant_response)




#--------------------  NEW UI -------------------#

import streamlit as st
import asyncio
from main import run_multi_agent
import time

st.set_page_config(page_title="💬 Multi-Agent Assistant", page_icon="🤖", layout="wide")

# ---- Custom CSS for Styling ----
st.markdown("""
    <style>
    .chat-bubble-user {
        background-color: #DCF8C6;
        color: black;
        padding: 10px 15px;
        border-radius: 20px;
        margin: 5px;
        display: inline-block;
        max-width: 70%;
        text-align: right;
        float: right;
    }
    .chat-bubble-assistant {
        background-color: #F1F0F0;
        color: black;
        padding: 10px 15px;
        border-radius: 20px;
        margin: 5px;
        display: inline-block;
        max-width: 70%;
        text-align: left;
        float: left;
    }
    .clear-fix {
        clear: both;
    }
    </style>
""", unsafe_allow_html=True)

# ---- Title & Sidebar ----
st.title("🤖 Multi-Agent Assistant")
st.sidebar.header("⚙️ Options")
st.sidebar.write("This assistant can handle:")
st.sidebar.markdown("- 🌦️ Weather Queries\n- 💱 Currency Conversions\n- 👋 Greetings")
st.sidebar.info("Type something like: *Weather in Delhi* or *Convert 100 USD to INR*")

# ---- Session State ----
if "message_history" not in st.session_state:
    st.session_state["message_history"] = []

# ---- Display Chat Messages ----
for message in st.session_state["message_history"]:
    if message["role"] == "user":
        st.markdown(f"<div class='chat-bubble-user'>{message['content']}</div><div class='clear-fix'></div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='chat-bubble-assistant'>{message['content']}</div><div class='clear-fix'></div>", unsafe_allow_html=True)

# ---- Chat Input ----
user_input = st.chat_input("Type your question...")

if user_input:
    # Save user input
    st.session_state["message_history"].append({"role": "user", "content": user_input})
    st.markdown(f"<div class='chat-bubble-user'>{user_input}</div><div class='clear-fix'></div>", unsafe_allow_html=True)

    # Placeholder for assistant response
    response_placeholder = st.empty()
    response_placeholder.markdown("<div class='chat-bubble-assistant'>🤖 Thinking...</div><div class='clear-fix'></div>", unsafe_allow_html=True)
    time.sleep(1)  # Fake delay for typing effect

    # Run agent
    assistant_response = asyncio.run(run_multi_agent(user_input))

    # Replace "typing..." with actual response
    st.session_state["message_history"].append({"role": "assistant", "content": assistant_response})
    response_placeholder.markdown(f"<div class='chat-bubble-assistant'>{assistant_response}</div><div class='clear-fix'></div>", unsafe_allow_html=True)
