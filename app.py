
# import os
# import tempfile

# import streamlit as st

# from shopping_agent import agent

# # ---------------------------------------------------------------------------
# # Page config
# # ---------------------------------------------------------------------------
# st.set_page_config(page_title="AI Shopping Assistant", page_icon="🛒", layout="wide")

# st.title("🛒 AI Shopping Assistant")
# st.caption("Tell me what you want — I'll search, rate, and order the best match for you.")

# # ---------------------------------------------------------------------------
# # Sidebar — shop by image
# # ---------------------------------------------------------------------------
# with st.sidebar:
#     st.header("Shop by Image")
#     st.caption("Upload a photo of a product and I'll find similar items in our store.")

#     uploaded_file = st.file_uploader(
#         "Upload product image", type=["jpg", "jpeg", "png", "webp"]
#     )

#     if uploaded_file:
#         st.image(uploaded_file, use_container_width=True)

#     if uploaded_file and st.button("Find similar products", use_container_width=True):
#         suffix = os.path.splitext(uploaded_file.name)[1] or ".jpg"
#         with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
#             tmp.write(uploaded_file.getvalue())
#             image_path = tmp.name

#         prompt = f"I uploaded a product image. Please analyze it and find similar products in the store. Image path: {image_path}"
#         st.session_state.messages.append({"role": "user", "content": prompt})
#         st.session_state.pending_image = uploaded_file.name
#         st.rerun()

# # ---------------------------------------------------------------------------
# # Chat state
# # ---------------------------------------------------------------------------
# if "messages" not in st.session_state:
#     st.session_state.messages = []

# # Render history — show a friendlier label for image-search messages
# for msg in st.session_state.messages:
#     with st.chat_message(msg["role"]):
#         if msg["role"] == "user" and msg["content"].startswith("I uploaded a product image"):
#             filename = msg["content"].split("Image path:")[-1].strip()
#             st.markdown(f"Searching by image: **{os.path.basename(filename)}**")
#         else:
#             st.markdown(msg["content"].replace("$", r"\$"))

# # ---------------------------------------------------------------------------
# # Run agent if there's an unprocessed message (image upload triggers this)
# # ---------------------------------------------------------------------------
# if (
#     st.session_state.messages
#     and st.session_state.messages[-1]["role"] == "user"
#     and "pending_image" in st.session_state
# ):
#     with st.chat_message("assistant"):
#         with st.spinner("Analyzing image and searching…"):
#             result = agent.invoke({"messages": st.session_state.messages})
#             response = result["messages"][-1].content.replace("`", "")
#         st.markdown(response.replace("$", r"\$"))

#     st.session_state.messages.append({"role": "assistant", "content": response})
#     del st.session_state.pending_image
#     st.rerun()

# # ---------------------------------------------------------------------------
# # Text input
# # ---------------------------------------------------------------------------
# if prompt := st.chat_input("e.g. I want organic honey under $15 with 4+ rating"):
#     st.session_state.messages.append({"role": "user", "content": prompt})
#     with st.chat_message("user"):
#         st.markdown(prompt)

#     with st.chat_message("assistant"):
#         with st.spinner("Thinking…"):
#             result = agent.invoke({"messages": st.session_state.messages})
#             response = result["messages"][-1].content.replace("`", "")
#         st.markdown(response.replace("$", r"\$"))

#     st.session_state.messages.append({"role": "assistant", "content": response})
#     st.rerun()

import os
import tempfile

import streamlit as st

from shopping_agent import agent

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(page_title="AI Shopping Assistant", page_icon="🛒", layout="wide")

# ---------------------------------------------------------------------------
# Look & feel — forest / honey / berry palette
# ---------------------------------------------------------------------------
st.html("""
<style>
:root{
  --forest:#1E5631;
  --forest-dark:#123D22;
  --honey:#EFA300;
  --berry:#D6336C;
  --surface:#EAF2E3;
  --ink:#1C2B22;
}

.hero-bar{
  height:6px;
  border-radius:999px;
  margin:0 0 1.1rem 0;
  background:linear-gradient(90deg,var(--forest) 0%,var(--honey) 50%,var(--berry) 100%);
}

h1, h2, h3{ color:var(--forest) !important; }

[data-testid="stSidebarContent"] h1,
[data-testid="stSidebarContent"] h2,
[data-testid="stSidebarContent"] h3{ color:var(--honey) !important; }

div[data-testid="stChatMessageContent"][aria-label^="Chat message from"]{
  padding:0.85rem 1.1rem;
}

div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]{
  background:var(--berry);
  color:#fff;
  border-radius:18px 18px 4px 18px;
}
div[data-testid="stChatMessageContent"][aria-label="Chat message from user"] p,
div[data-testid="stChatMessageContent"][aria-label="Chat message from user"] li,
div[data-testid="stChatMessageContent"][aria-label="Chat message from user"] strong{
  color:#fff !important;
}

div[data-testid="stChatMessageContent"][aria-label="Chat message from assistant"]{
  background:var(--surface);
  color:var(--ink);
  border:1px solid rgba(30,86,49,0.18);
  border-left:4px solid var(--forest);
  border-radius:4px 18px 18px 18px;
}
div[data-testid="stChatMessageContent"][aria-label="Chat message from assistant"] p,
div[data-testid="stChatMessageContent"][aria-label="Chat message from assistant"] li,
div[data-testid="stChatMessageContent"][aria-label="Chat message from assistant"] strong,
div[data-testid="stChatMessageContent"][aria-label="Chat message from assistant"] span{
  color:var(--ink) !important;
}

[data-testid="stFileUploaderDropzone"]{
  background:rgba(239,163,0,0.10);
  border:2px dashed var(--honey);
  border-radius:14px;
}

[data-testid="stImageContainer"] img{
  border-radius:14px;
  box-shadow:0 4px 14px rgba(0,0,0,0.25);
}

div[data-testid="stButton"] button{
  background:var(--honey);
  color:var(--forest-dark);
  border:none;
  font-weight:600;
}
div[data-testid="stButton"] button:hover{
  background:#ffb81c;
  color:var(--forest-dark);
}

[data-testid="stChatInput"]{ border-radius:16px; }
</style>
<div class="hero-bar"></div>
""")

st.title("🛒 AI Shopping Assistant")
st.caption("Tell me what you want — I'll search, rate, and order the best match for you.")

# ---------------------------------------------------------------------------
# Sidebar — shop by image
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("Shop by Image")
    st.caption("Upload a photo of a product and I'll find similar items in our store.")

    uploaded_file = st.file_uploader(
        "Upload product image", type=["jpg", "jpeg", "png", "webp"]
    )

    if uploaded_file:
        st.image(uploaded_file, use_container_width=True)

    if uploaded_file and st.button("Find similar products", use_container_width=True):
        suffix = os.path.splitext(uploaded_file.name)[1] or ".jpg"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded_file.getvalue())
            image_path = tmp.name

        prompt = f"I uploaded a product image. Please analyze it and find similar products in the store. Image path: {image_path}"
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.session_state.pending_image = uploaded_file.name
        st.rerun()

# ---------------------------------------------------------------------------
# Chat state
# ---------------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# Render history — show a friendlier label for image-search messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "user" and msg["content"].startswith("I uploaded a product image"):
            filename = msg["content"].split("Image path:")[-1].strip()
            st.markdown(f"Searching by image: **{os.path.basename(filename)}**")
        else:
            st.markdown(msg["content"].replace("$", r"\$"))

# ---------------------------------------------------------------------------
# Run agent if there's an unprocessed message (image upload triggers this)
# ---------------------------------------------------------------------------
if (
    st.session_state.messages
    and st.session_state.messages[-1]["role"] == "user"
    and "pending_image" in st.session_state
):
    with st.chat_message("assistant"):
        with st.spinner("Analyzing image and searching…"):
            result = agent.invoke({"messages": st.session_state.messages})
            response = result["messages"][-1].content.replace("`", "")
        st.markdown(response.replace("$", r"\$"))

    st.session_state.messages.append({"role": "assistant", "content": response})
    del st.session_state.pending_image
    st.rerun()

# ---------------------------------------------------------------------------
# Text input
# ---------------------------------------------------------------------------
if prompt := st.chat_input("e.g. I want organic honey under $15 with 4+ rating"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            result = agent.invoke({"messages": st.session_state.messages})
            response = result["messages"][-1].content.replace("`", "")
        st.markdown(response.replace("$", r"\$"))

    st.session_state.messages.append({"role": "assistant", "content": response})
    st.rerun()