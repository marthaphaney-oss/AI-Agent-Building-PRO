import streamlit as st
import os
from tavily import TavilyClient
from groq import Groq
from dotenv import load_dotenv
from streamlit.errors import StreamlitSecretNotFoundError


load_dotenv()


def get_secret_or_env(key: str) -> str | None:
    try:
        return st.secrets.get(key) or os.getenv(key)
    except StreamlitSecretNotFoundError:
        return os.getenv(key)


TAVILY_API_KEY = get_secret_or_env("TAVILY_API_KEY")
GROQ_API_KEY = get_secret_or_env("GROQ_API_KEY")


def validate_api_keys() -> bool:
    missing_keys = []
    if not TAVILY_API_KEY:
        missing_keys.append("TAVILY_API_KEY")
    if not GROQ_API_KEY:
        missing_keys.append("GROQ_API_KEY")

    if missing_keys:
        st.error(f"Missing API key(s): {', '.join(missing_keys)}")
        st.info("Add them in Streamlit secrets or as environment variables.")
        return False
    return True


def get_research_text(topic: str) -> str:
    tavily = TavilyClient(api_key=TAVILY_API_KEY)
    research = tavily.search(query=topic, search_depth="advanced")
    results = research.get("results", [])
    contents = [item.get("content", "") for item in results if item.get("content")]
    return "\n".join(contents)


def build_prompt(topic: str, research_text: str) -> str:
    return f"""
You are a team of 3 AI agents:
1. Researcher - You have found this information: {research_text}
2. Content Creator - Write a detailed blog post about: {topic}
3. SEO Optimizer - Optimize the blog post with keywords, meta description and SEO tips

Please provide:
- A full blog post
- Meta description
- Recommended keywords
- SEO tips
"""


def generate_content(topic: str) -> str:
    client = Groq(api_key=GROQ_API_KEY)
    research_text = get_research_text(topic)
    prompt = build_prompt(topic, research_text)

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content


st.set_page_config(page_title="Klugekopf TechBridge AI Agent", page_icon="🤖")
st.title("🤖 Klugekopf TechBridge AI Agent")
st.subheader("Researcher | Content Creator | SEO Optimizer")

with st.sidebar:
    st.markdown("### API Configuration")
    st.caption("You can set keys in Streamlit secrets, .env, environment variables, or directly here.")
    tavily_input = st.text_input("TAVILY_API_KEY", type="password")
    groq_input = st.text_input("GROQ_API_KEY", type="password")

if tavily_input.strip():
    TAVILY_API_KEY = tavily_input.strip()
if groq_input.strip():
    GROQ_API_KEY = groq_input.strip()

topic = st.text_input("Enter a topic to research and write about:")

if st.button("Generate Content"):
    if topic:
        if validate_api_keys():
            with st.spinner("Agents are working..."):
                try:
                    content = generate_content(topic)
                    st.success("Done!")
                    st.markdown("### Generated Content")
                    st.write(content)
                except Exception as exc:
                    st.error(f"Failed to generate content: {exc}")
    else:
        st.warning("Please enter a topic first!")