import streamlit as st
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate

# Load environment variables
load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("gemini")

st.set_page_config(page_title="Domain Expert Chatbot", page_icon="🤖")

# ---------------- SESSION STATE ----------------
if "page" not in st.session_state:
    st.session_state.page = "form"

if "messages" not in st.session_state:
    st.session_state.messages = []

if "topic" not in st.session_state:
    st.session_state.topic = ""

if "experience" not in st.session_state:
    st.session_state.experience = 0

# ---------------- PAGE 1 : FORM ----------------
if st.session_state.page == "form":

    st.title("🎯 Domain Expert Chatbot Setup")

    topic = st.text_input("Enter Topic Name")
    experience = st.number_input(
        "Experience (in years)",
        min_value=0,
        max_value=50,
        step=1
    )

    if st.button("Start Chat"):
        if topic.strip() == "":
            st.error("Please enter a topic")
        else:
            st.session_state.topic = topic
            st.session_state.experience = experience
            st.session_state.page = "chat"
            st.rerun()

# ---------------- PAGE 2 : CHATBOT ----------------
elif st.session_state.page == "chat":

    st.title("🤖 Domain Expert Chatbot")
    st.caption(
        f"Topic: **{st.session_state.topic}** | "
        f"Experience: **{st.session_state.experience} years**"
    )

    # Display previous messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Prompt Template (REQ TYPE PROMPT)
    prompt = PromptTemplate(
        input_variables=["topic", "experience", "chat_history", "question"],
        template="""
You are an expert with {experience} years of experience in {topic}.

Chat history:
{chat_history}

Rules:
- Answer only questions related to {topic}
- Be clear, professional, and interview-ready
- If the question is outside the topic, politely refuse

User question:
{question}
"""
    )

    model = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

    user_input = st.chat_input("Ask your question here...")

    if user_input:
        # Add user message
        st.session_state.messages.append(
            {"role": "user", "content": user_input}
        )

        # Build chat history for prompt
        history_text = ""
        for m in st.session_state.messages:
            history_text += f"{m['role']}: {m['content']}\n"

        formatted_prompt = prompt.format(
            topic=st.session_state.topic,
            experience=st.session_state.experience,
            chat_history=history_text,
            question=user_input
        )

        response = model.invoke(formatted_prompt).content

        # Add assistant message
        st.session_state.messages.append(
            {"role": "assistant", "content": response}
        )

        st.rerun()

    # ---------------- DOWNLOAD CHAT ----------------
    if st.session_state.messages:
        chat_text = ""
        for m in st.session_state.messages:
            chat_text += f"{m['role'].capitalize()}: {m['content']}\n\n"

        st.download_button(
            label="⬇️ Download Chat History",
            data=chat_text,
            file_name="chat_history.txt",
            mime="text/plain"
        )

    if st.button("⬅️ Back to Setup"):
        st.session_state.page = "form"
        st.session_state.messages = []
        st.rerun()
