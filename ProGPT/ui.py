import streamlit as st
from main import get_assistant_response
import asyncio
st.title("MY Assistant")
if 'message_history' not in st.session_state: # 
    st.session_state['message_history'] = []

for message in st.session_state['message_history']:
    with st.chat_message(message["role"]):
        st.text(message["content"])

user_input = st.chat_input("Your prompt")
if user_input:
    #saving user message to history
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message("user"):
        st.text(user_input)
    # saving assistant message to history
    # st.session_state['message_history'].append({'role': 'assistant', 'content': user_input})
    # with st.chat_message("assistant"):
    #     st.text(user_input)
#--------------------caht gpt response w/o internet access--------------------
    assistant_response = asyncio.run(get_assistant_response(user_input))
    st.session_state['message_history'].append({'role': 'assistant', 'content': assistant_response})
    with st.chat_message("assistant"):
        st.text(assistant_response)
