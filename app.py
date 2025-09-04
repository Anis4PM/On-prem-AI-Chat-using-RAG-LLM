import streamlit as st
from ai_agent import CourseBot  # Ensure ai_agent.py uses the robust retrieval code

st.set_page_config(page_title="CourseBot Chatbot", page_icon="🤖", layout="centered")

# Initialize the bot once in session state
@st.cache_resource
def load_bot():
    return CourseBot()

if "bot" not in st.session_state:
    st.session_state.bot = load_bot()
if "messages" not in st.session_state:
    st.session_state.messages = []

st.title("CourseBot 🤖 - AI Business Strategy Assistant")
st.info("Ask any question related to AI Business Strategy using your uploaded course materials.")

# Display chat history with metadata (if available)
for message in st.session_state.messages:
    if message["role"] == "user":
        st.markdown(f"**You:** {message['content']}")
    else:
        st.markdown(f"**CourseBot:** {message['content']}")
        if "time" in message:
            st.markdown(f"- *Time taken*: {message['time']}")
            st.markdown(f"- *Tokens*: Input {message['input_tokens']}, Output {message['output_tokens']}")
            st.markdown(f"- *LLM Used*: {message['model_name']}")

user_input = st.text_input("Type your question:")

if st.button("Send") and user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.spinner("CourseBot is thinking..."):
        reply = st.session_state.bot.chat(user_input)
    if reply:
        metadata = getattr(reply, "response_metadata", {})
        usage = getattr(reply, "usage_metadata", {})
        total_ns = metadata.get('total_duration', 0)
        time_seconds = total_ns / 1e9
        st.session_state.messages.append({
            "role": "bot",
            "content": reply.content,
            "time": f"{time_seconds:.2f} seconds",
            "input_tokens": usage.get('input_tokens', 0),
            "output_tokens": usage.get('output_tokens', 0),
            "model_name": metadata.get('model_name', 'Unknown')
        })
    st.rerun()
