import streamlit as st

st.set_page_config(page_title="Road Safety GPT - Multi Server", page_icon="🚦")

st.title("🚦 Road Safety GPT – Multi-Server Access")
st.write("""
To ensure reliable access even if one server is overloaded,
four independent Road Safety GPT servers are available.
Each server runs on a separate Groq API key.
""")

st.warning("If one server fails or rate-limits, try another.")


# -------------------------
# Server Links
# -------------------------

SERVER_1 = "https://fddh9bwnsjk256ehwrn6wf.streamlit.app/"
SERVER_2 = "https://dd8q9dvfkbj6hve9ujmjpe.streamlit.app/"
SERVER_3 = "https://your-streamlit-app-3-url"
SERVER_4 = "https://your-streamlit-app-4-url"


# -------------------------
# UI Buttons
# -------------------------

st.subheader("Select a Server")

col1, col2 = st.columns(2)
col3, col4 = st.columns(2)

with col1:
    if st.button("🚧 Road Safety GPT – Server 1"):
        st.markdown(f"[Open Server 1]({SERVER_1})")

with col2:
    if st.button("🚨 Road Safety GPT – Server 2"):
        st.markdown(f"[Open Server 2]({SERVER_2})")

with col3:
    if st.button("🛑 Road Safety GPT – Server 3"):
        st.markdown(f"[Open Server 3]({SERVER_3})")

with col4:
    if st.button("⚠️ Road Safety GPT – Server 4"):
        st.markdown(f"[Open Server 4]({SERVER_4})")


# Footer
st.write("---")
st.info("Use any of the four servers. Each runs independently with its own Groq API key.")
    
