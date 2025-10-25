import json
import streamlit as st

@st.cache_data
def load_chats(file):
    """Load threads and messages from JSON export."""
    data = json.load(file)
    messages = data.get("messages", [])
    threads = {}
    for t in data.get("threads", []):
        threads[t["threadId"]] = t
    # Group messages by thread ID
    thread_map = {}
    for msg in messages:
        tid = msg.get("threadId")
        thread_map.setdefault(tid, []).append(msg)
    # Sort message order within each thread
    for tid in thread_map:
        thread_map[tid].sort(key=lambda m: m.get("created_at", 0))
    return messages, threads, thread_map

st.set_page_config(page_title="T3 Chat Search", layout="wide")
st.title("💬 T3 Chat Search")

uploaded_file = st.file_uploader(
    "Upload your chat export JSON file",
    type=["json"],
    accept_multiple_files=False,
)

if uploaded_file:
    messages, threads, thread_map = load_chats(uploaded_file)

    query = st.text_input(
        "Search for text...",
        placeholder="e.g. image generation prompt or 'test chat'",
    )

    if query:
        query_lower = query.lower()
        results = [
            msg
            for msg in messages
            if query_lower in msg.get("content", "").lower()
        ]

        st.subheader(f"Found {len(results)} result(s)")

        for msg in results:
            thread_id = msg.get("threadId")
            preview = (msg.get("content") or "")[:120].replace("\n", " ")
            st.markdown("---")
            with st.expander(
                f"🗨️ [{msg.get('role')}] {preview} "
                f"(Thread: {thread_id[:8]}…) "
            ):
                # Show the full conversation of this match
                thread_msgs = thread_map.get(thread_id, [])
                st.markdown(f"#### Conversation (Thread: `{thread_id}`)")
                for m in thread_msgs:
                    role = "👤 User" if m.get("role") == "user" else "🤖 Assistant"
                    bubble = (
                        f"**{role}:**  \n"
                        f"{m.get('content','').strip() or '_[empty message]_'}"
                    )
                    # Highlight the matching message
                    if m.get("id") == msg.get("id"):
                        st.markdown(
                            f"<div style='background-color:#f0f0f5;"
                            f"padding:8px;border-left:5px solid #6c63ff;'>"
                            f"{bubble}</div>",
                            unsafe_allow_html=True,
                        )
                    else:
                        st.markdown(bubble)
    else:
        st.info("Type in the search box to find messages.")
else:
    st.info("Upload your exported T3 JSON file to begin.")