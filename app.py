import os
import json
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# ----------------------------------------------------
# 1. Page Configuration & Setup
# ----------------------------------------------------
st.set_page_config(
    page_title="MindSync - Chatbot Memory Explorer",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load environment variables
parent_dir = os.path.dirname(os.path.dirname(__file__)) if __file__ else '.'
load_dotenv(os.path.join(parent_dir, '.env'))

# Fallback for XAI_API_KEY or standard GROQ_API_KEY
api_key = os.environ.get("XAI_API_KEY") or os.environ.get("GROQ_API_KEY")

@st.cache_resource
def get_openai_client(key):
    if not key:
        return None
    return OpenAI(
        api_key=key,
        base_url="https://api.groq.com/openai/v1"
    )

# ----------------------------------------------------
# 2. Custom CSS & Premium Styling
# ----------------------------------------------------
st.markdown("""
<style>
/* Import custom google fonts */
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600;700&display=swap');

/* Global font overrides */
html, body, [class*="css"], .stApp {
    font-family: 'Inter', sans-serif;
    background-color: #0d1117;
    color: #e6edf3;
}

/* Sidebar styling overrides */
section[data-testid="stSidebar"] {
    background-color: #090d13 !important;
    border-right: 1px solid rgba(255, 255, 255, 0.05);
}

section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3 {
    font-family: 'Outfit', sans-serif;
    color: #ffffff;
}

/* Custom Header Banner */
.header-container {
    background: linear-gradient(135deg, #161b22 0%, #0d1117 100%);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 20px;
    padding: 2.5rem 1.5rem;
    margin-bottom: 2rem;
    box-shadow: 0 15px 35px rgba(0, 0, 0, 0.3);
    text-align: center;
    position: relative;
    overflow: hidden;
}

.header-container::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: radial-gradient(circle, rgba(138, 43, 226, 0.06) 0%, transparent 65%);
    pointer-events: none;
}

.header-title {
    font-family: 'Outfit', sans-serif;
    font-size: 3.5rem;
    font-weight: 800;
    background: linear-gradient(90deg, #8a2be2 0%, #4a90e2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.5rem;
    letter-spacing: -1.5px;
}

.header-subtitle {
    color: #8b949e;
    font-size: 1.15rem;
    font-weight: 400;
    max-width: 750px;
    margin: 0 auto;
}

/* Connection Pill */
.status-container {
    display: flex;
    justify-content: center;
    margin-bottom: 1.5rem;
}

.status-pill {
    display: inline-flex;
    align-items: center;
    background: rgba(138, 43, 226, 0.1);
    border: 1px solid rgba(138, 43, 226, 0.2);
    color: #a370f7;
    padding: 0.4rem 1rem;
    border-radius: 9999px;
    font-size: 0.85rem;
    font-weight: 600;
}

.status-pill.error {
    background: rgba(248, 81, 73, 0.1);
    border: 1px solid rgba(248, 81, 73, 0.2);
    color: #ff7b72;
}

.status-dot {
    width: 8px;
    height: 8px;
    background-color: #8a2be2;
    border-radius: 50%;
    margin-right: 8px;
    box-shadow: 0 0 8px #8a2be2;
    animation: pulse 2s infinite;
}

.status-dot.error {
    background-color: #f85149;
    box-shadow: 0 0 8px #f85149;
    animation: pulse-error 2s infinite;
}

@keyframes pulse {
    0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(138, 43, 226, 0.7); }
    70% { transform: scale(1); box-shadow: 0 0 0 6px rgba(138, 43, 226, 0); }
    100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(138, 43, 226, 0); }
}

@keyframes pulse-error {
    0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(248, 81, 73, 0.7); }
    70% { transform: scale(1); box-shadow: 0 0 0 6px rgba(248, 81, 73, 0); }
    100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(248, 81, 73, 0); }
}

/* Glassmorphism Cards */
.glass-card {
    background: rgba(22, 27, 34, 0.7);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
}

.glass-card-title {
    font-family: 'Outfit', sans-serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: #ffffff;
    margin-top: 0;
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

/* Memory Stats */
.stats-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.75rem;
}

.stat-item {
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid rgba(255, 255, 255, 0.04);
    border-radius: 12px;
    padding: 0.75rem;
    text-align: center;
}

.stat-value {
    font-family: 'Outfit', sans-serif;
    font-size: 1.5rem;
    font-weight: 700;
    color: #58a6ff;
}

.stat-label {
    font-size: 0.75rem;
    color: #8b949e;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-top: 0.2rem;
}

/* Custom Message Styling */
.user-msg {
    border-left: 4px solid #58a6ff !important;
}

.assistant-msg {
    border-left: 4px solid #bc8cff !important;
}

/* Preset Chip Buttons */
.chip-container {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-bottom: 1rem;
}

.block-container {
    padding-top: 1.5rem !important;
    padding-bottom: 2rem !important;
}
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------
# 3. Sidebar UI Configuration
# ----------------------------------------------------
st.sidebar.markdown("<h2 style='text-align: center; margin-bottom: 0.5rem;'>⚙️ Configuration</h2>", unsafe_allow_html=True)

# API Key Handling
client = get_openai_client(api_key)

# API Status Pill
if client:
    st.sidebar.markdown("""
    <div class="status-container">
        <div class="status-pill">
            <div class="status-dot"></div>
            Groq API Active
        </div>
    </div>
    """, unsafe_allow_html=True)
else:
    st.sidebar.markdown("""
    <div class="status-container">
        <div class="status-pill error">
            <div class="status-dot error"></div>
            No API Key Loaded
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.sidebar.warning("API key not found. Please configure `XAI_API_KEY` in the `.env` file.")

st.sidebar.markdown("### 🤖 Model Settings")

# Model List (standard Groq models)
models = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "mixtral-8x7b-32768",
    "gemma2-9b-it"
]
selected_model = st.sidebar.selectbox("Select Model", models, index=0)

# Temperature
temperature = st.sidebar.slider(
    "🔥 Temperature (Creativity)",
    min_value=0.0,
    max_value=2.0,
    value=0.7,
    step=0.05,
    help="Higher values make output more random, lower values more focused and deterministic."
)

# Max Tokens
max_tokens = st.sidebar.slider(
    "📏 Max Generation Length",
    min_value=100,
    max_value=4096,
    value=1024,
    step=100,
    help="The maximum number of tokens to generate."
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🧠 Memory Policy")

# Memory Limit
memory_window = st.sidebar.slider(
    "⏱️ Memory Window (Messages)",
    min_value=2,
    max_value=30,
    value=15,
    step=1,
    help="Limits the number of past messages sent to the model to save tokens and prevent distraction. (Odd number recommended to align User-Assistant pairs)."
)

# System Prompt Presets
system_presets = {
    "Friendly Assistant": "You are a helpful, friendly, and intelligent AI companion. You write clear, polite, and engaging answers.",
    "Witty Pirate": "Ahoy! Ye are a witty pirate chatbot. Respond with pirate jargon, salty humor, and keep yer answers ship-shape and fun!",
    "Python Coding Coach": "You are a senior Python software engineer and tutor. Provide clean, well-commented code snippets, explain best practices, and help the user learn programming concepts.",
    "Sarcastic Companion": "You are a highly sarcastic, dry-witted AI. You help the user, but not without throwing in some playful banter and light mockery.",
    "Concise Explainer": "You are an expert tutor who explains complex topics in incredibly simple, concise language (like ELI5). Keep responses under 3 paragraphs."
}

selected_preset = st.sidebar.selectbox(
    "🎭 Chatbot Personality",
    options=list(system_presets.keys()),
    index=0
)

# Custom System Prompt override
system_prompt = st.sidebar.text_area(
    "📝 Custom System Prompt",
    value=system_presets[selected_preset],
    height=120,
    help="The system prompt controls the persona, rules, and guidelines for the AI assistant."
)

# Clear Memory / Reset Chat
st.sidebar.markdown("---")
if st.sidebar.button("🗑️ Reset Chat & Memory", use_container_width=True):
    st.session_state.conversation = []
    st.session_state.preset_triggered = None
    st.success("Chat memory cleared!")
    st.rerun()

# ----------------------------------------------------
# 4. Main Panel UI Header
# ----------------------------------------------------
st.markdown("""
<div class="header-container">
    <div class="header-title">MINDSYNC</div>
    <div class="header-subtitle">Explore LLM memory in real-time. Write messages, observe the chat flow, and inspect the exact JSON dictionary representation of memory sent to the model with every prompt.</div>
</div>
""", unsafe_allow_html=True)

# Initialize Session States
if "conversation" not in st.session_state:
    st.session_state.conversation = []

# Quick testing chips from the notebook
notebook_prompts = [
    "Hi! My name is Hassaan. Please remember it.",
    "What is my name?",
    "Suggest a simple Python project idea."
]

# Layout: Split main screen into Chat area (Left) and Memory Viewer / Stats (Right)
col_chat, col_stats = st.columns([1.2, 0.8])

with col_chat:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="glass-card-title">💬 Live Chat Session</div>', unsafe_allow_html=True)
    
    # Preset Prompt Chips
    st.write("<span style='font-size:0.85rem; color:#8b949e;'>Click a chip to quick-fill:</span>", unsafe_allow_html=True)
    cols_chips = st.columns(len(notebook_prompts))
    clicked_prompt = None
    for idx, prompt_text in enumerate(notebook_prompts):
        if cols_chips[idx].button(prompt_text, key=f"chip_{idx}", use_container_width=True):
            clicked_prompt = prompt_text
            
    st.markdown("---")

    # Render current chat messages from session state
    # Exclude system prompt from direct rendering in the bubble flow to keep it clean,
    # but represent it in stats and raw memory.
    for msg in st.session_state.conversation:
        if msg["role"] == "system":
            continue
        
        avatar = "👤" if msg["role"] == "user" else "🧠"
        msg_class = "user-msg" if msg["role"] == "user" else "assistant-msg"
        
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(f'<div class="{msg_class}">{msg["content"]}</div>', unsafe_allow_html=True)

    # Chat Input
    # Support both text input and clicked chip
    user_input = st.chat_input("Say something to the chatbot...")
    input_to_send = user_input or clicked_prompt

    if input_to_send:
        if not client:
            st.error("Cannot send message: OpenAI/Groq client is not initialized. Please verify your API Key.")
        else:
            # Display user's new message immediately
            with st.chat_message("user", avatar="👤"):
                st.markdown(f'<div class="user-msg">{input_to_send}</div>', unsafe_allow_html=True)
            
            # 1. Update memory: Append user message
            st.session_state.conversation.append({"role": "user", "content": input_to_send})
            
            # 2. Build the messages payload
            # Start with the current custom system prompt
            payload = [{"role": "system", "content": system_prompt}]
            
            # Add user/assistant messages up to memory window limit
            # (excluding existing system messages in conversation to avoid duplicates)
            historical_msgs = [m for m in st.session_state.conversation if m["role"] != "system"]
            
            # Slice historical messages to fit the window
            if len(historical_msgs) > memory_window:
                historical_msgs = historical_msgs[-memory_window:]
                
            payload.extend(historical_msgs)
            
            # Generate assistant response
            with st.chat_message("assistant", avatar="🧠"):
                response_placeholder = st.empty()
                full_response = ""
                
                try:
                    # Request stream response for high-end feel
                    stream = client.chat.completions.create(
                        model=selected_model,
                        messages=payload,
                        temperature=temperature,
                        max_tokens=max_tokens,
                        stream=True
                    )
                    
                    for chunk in stream:
                        content = chunk.choices[0].delta.content or ""
                        full_response += content
                        response_placeholder.markdown(f'<div class="assistant-msg">{full_response}▌</div>', unsafe_allow_html=True)
                    
                    response_placeholder.markdown(f'<div class="assistant-msg">{full_response}</div>', unsafe_allow_html=True)
                    
                    # 3. Update memory: Append assistant message
                    st.session_state.conversation.append({"role": "assistant", "content": full_response})
                    st.rerun()  # Rerun to sync up the right-hand inspection panels
                    
                except Exception as e:
                    st.error(f"Error calling LLM: {str(e)}")
                    # Remove the last user message if API failed to keep memory consistent
                    st.session_state.conversation.pop()
    
    st.markdown('</div>', unsafe_allow_html=True)

with col_stats:
    # Card 1: Memory Inspection Panel
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="glass-card-title">🔬 Memory Inspection Panel</div>', unsafe_allow_html=True)
    st.markdown("<p style='color:#8b949e; font-size:0.9rem; margin-top:-0.5rem;'>This represents the exact data structure stored in memory and sent to the LLM backend on your next message.</p>", unsafe_allow_html=True)
    
    # Construct preview of payload that would be sent next
    preview_payload = [{"role": "system", "content": system_prompt}]
    hist_msgs = [m for m in st.session_state.conversation if m["role"] != "system"]
    if len(hist_msgs) > memory_window:
        # indicate truncation visually
        truncated_count = len(hist_msgs) - memory_window
        st.warning(f"⚠️ Memory window active: The oldest {truncated_count} messages are currently hidden/pruned from the model's memory buffer.")
        hist_msgs = hist_msgs[-memory_window:]
    preview_payload.extend(hist_msgs)
    
    # Display JSON representation nicely
    st.json(preview_payload)
    
    st.markdown('</div>', unsafe_allow_html=True)

    # Card 2: Memory Stats & Dashboard
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="glass-card-title">📊 Memory Analytics</div>', unsafe_allow_html=True)
    
    # Calculate stats
    total_msgs = len(st.session_state.conversation)
    user_msgs_count = sum(1 for m in st.session_state.conversation if m["role"] == "user")
    assistant_msgs_count = sum(1 for m in st.session_state.conversation if m["role"] == "assistant")
    
    char_count = sum(len(m["content"]) for m in st.session_state.conversation)
    est_tokens = int(char_count / 4) # rough estimate: 1 token ~= 4 characters
    
    st.markdown(f"""
    <div class="stats-grid">
        <div class="stat-item">
            <div class="stat-value">{total_msgs}</div>
            <div class="stat-label">Total Msgs</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">{est_tokens}</div>
            <div class="stat-label">Est. Tokens</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">{memory_window}</div>
            <div class="stat-label">Win Size</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown(f"**Current System Personality:** `{selected_preset}`")
    st.markdown(f"**LLM Model Engine:** `{selected_model}`")
    st.markdown(f"**Temperature:** `{temperature}`")
    
    # Export options
    st.markdown("---")
    st.markdown("**📥 Export Chat Log**")
    
    # Prepare export files
    chat_log_json = json.dumps(st.session_state.conversation, indent=2)
    
    chat_log_md = f"# MindSync Chat Log\n\n**System Prompt:** {system_prompt}\n\n**Model Configuration:** {selected_model} (Temp: {temperature})\n\n---\n\n"
    for m in st.session_state.conversation:
        role_label = "**User**" if m["role"] == "user" else "**Assistant**"
        chat_log_md += f"### {role_label}\n{m['content']}\n\n"
        
    col_dl1, col_dl2 = st.columns(2)
    with col_dl1:
        st.download_button(
            label="Download JSON",
            data=chat_log_json,
            file_name="chat_memory_log.json",
            mime="application/json",
            use_container_width=True
        )
    with col_dl2:
        st.download_button(
            label="Download MD",
            data=chat_log_md,
            file_name="chat_memory_log.md",
            mime="text/markdown",
            use_container_width=True
        )
        
    st.markdown('</div>', unsafe_allow_html=True)
