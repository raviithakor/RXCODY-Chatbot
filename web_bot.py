import streamlit as st
import google.generativeai as genai

# ==========================================
# 1. PAGE SETUP & GLOSSY CSS THEME (RXCODY)
# ==========================================
st.set_page_config(page_title="RXCODY AI", page_icon="🤖", layout="wide", initial_sidebar_state="collapsed")

# Custom CSS for Glassmorphism & Glossy Vibe
st.markdown("""
<style>
    /* Global Background - Dark Blue/Black Gradient */
    .stApp {
        background: radial-gradient(circle at top, #141b29 0%, #0a0d14 100%);
        color: #E0E0E0;
    }
    
    /* Top Header Styling */
    .rxcody-header {
        text-align: center;
        font-family: 'Arial', sans-serif;
        margin-bottom: 2rem;
    }
    .rxcody-header h1 {
        font-size: 3.5rem;
        background: -webkit-linear-gradient(#ffffff, #5ebdf0);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        margin-bottom: 0;
    }
    .rxcody-header p {
        color: #8fa3b8;
        font-size: 1.1rem;
    }

    /* Glassmorphism Chat Bubbles */
    .stChatMessage {
        background: rgba(255, 255, 255, 0.03) !important;
        backdrop-filter: blur(12px) !important;
        -webkit-backdrop-filter: blur(12px) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 16px !important;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.3) !important;
        padding: 1.5rem !important;
        margin-bottom: 1rem !important;
    }

    /* User Message distinct style */
    div[data-testid="stChatMessage"]:nth-child(odd) {
        background: rgba(94, 189, 240, 0.05) !important;
        border: 1px solid rgba(94, 189, 240, 0.2) !important;
    }

    /* Sleek Input Box at the bottom */
    .stChatInputContainer {
        padding-bottom: 20px !important;
    }
    .stChatInputContainer > div {
        background: rgba(20, 25, 40, 0.7) !important;
        backdrop-filter: blur(10px) !important;
        border: 1px solid rgba(94, 189, 240, 0.4) !important;
        border-radius: 20px !important;
        box-shadow: 0 0 15px rgba(94, 189, 240, 0.1) !important;
    }
    
    /* Hide Default Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. SESSION STATE MANAGEMENT
# ==========================================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_mode" not in st.session_state:
    st.session_state.user_mode = None 
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "system_instruction" not in st.session_state:
    st.session_state.system_instruction = "You are RXCODY, an advanced and highly professional AI assistant. Give clear and concise answers."

# API Key (Paste your real key here)
GOOGLE_API_KEY = st.secrets["GOOGLE_API_KEY"]
genai.configure(api_key=GOOGLE_API_KEY)

# ==========================================
# 3. LOGIN PAGE UI
# ==========================================
def login_page():
    st.markdown("""
        <div class="rxcody-header">
            <h1>RXCODY</h1>
            <p>Chat with AI - Simply ask your AI chatbot assistant to generate!</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        tab1, tab2, tab3 = st.tabs(["📧 Email", "📱 Phone", "🕵️ Guest (No Save)"])
        
        with tab1:
            st.text_input("Enter Email ID", placeholder="user@example.com")
            st.text_input("Password", type="password", placeholder="••••••••")
            if st.button("Login to RXCODY"):
                st.session_state.logged_in = True
                st.session_state.user_mode = "registered"
                st.rerun()
                
        with tab2:
            st.text_input("Enter Mobile Number", placeholder="+91 00000 00000")
            st.text_input("OTP", placeholder="1234")
            if st.button("Verify & Login"):
                st.session_state.logged_in = True
                st.session_state.user_mode = "registered"
                st.rerun()
                
        with tab3:
            st.info("Guest Mode: Your chat history will NOT be saved.")
            if st.button("Try With Demo"):
                st.session_state.logged_in = True
                st.session_state.user_mode = "guest"
                st.rerun()

# ==========================================
# 4. MAIN APP UI (After Login)
# ==========================================
def main_app():
    # ---- SIDEBAR (Left Menu) ----
    with st.sidebar:
        st.markdown("### ⚙️ RXCODY Settings")
        
        # User Instruction Panel
        st.markdown("#### 🧠 AI Instructions")
        new_instruction = st.text_area(
            "Give custom instructions to AI:", 
            value=st.session_state.system_instruction,
            height=100
        )
        if new_instruction != st.session_state.system_instruction:
            st.session_state.system_instruction = new_instruction
            st.success("Instructions Updated!")
            
        st.write("---")
        
        # Chat History Panel
        st.markdown("#### 🕒 Saved Chats")
        if st.session_state.user_mode == "guest":
            st.warning("History saving is disabled in Guest Mode.")
        else:
            st.button("📝 Project Notes")
            st.button("💻 UI Error Debugging")
            if st.button("➕ Clear Chat"):
                st.session_state.chat_session.history.clear()
                st.rerun()
            
        st.write("---")
        if st.button("🚪 Logout"):
            st.session_state.logged_in = False
            st.session_state.chat_history = []
            st.rerun()

    # ---- MAIN CHAT AREA ----
    st.markdown("""
        <div class="rxcody-header">
            <h1>Chat with AI</h1>
            <p>Powered by RXCODY Engine</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Initialize the AI Model dynamically
    model = genai.GenerativeModel(
        model_name='gemini-3.1-flash-lite',
        system_instruction=st.session_state.system_instruction
    )
    
    # Initialize chat session
    if "chat_session" not in st.session_state:
        st.session_state.chat_session = model.start_chat(history=[])

    # Add a container to make the chat look boxed in the middle
    chat_container = st.container()
    
    with chat_container:
        # Initial greeting if history is empty
        if len(st.session_state.chat_session.history) == 0:
            with st.chat_message("assistant"):
                st.markdown("Hello! How can I help you today? I am RXCODY.")

        # Display History
        for message in st.session_state.chat_session.history:
            role = "user" if message.role == "user" else "assistant"
            with st.chat_message(role):
                st.markdown(message.parts[0].text)

    # Input Box
    user_input = st.chat_input("Enter Your Message...")

    if user_input:
        with st.chat_message("user"):
            st.markdown(user_input)
        
        with st.chat_message("assistant"):
            try:
                response = st.session_state.chat_session.send_message(user_input)
                st.markdown(response.text)
                
                if st.session_state.user_mode == "registered":
                    st.session_state.chat_history.append({"user": user_input, "ai": response.text})
            except Exception as e:
                st.error(f"❌ Connection Error: {e}")

# ==========================================
# 5. APP ROUTING
# ==========================================
if not st.session_state.logged_in:
    login_page()
else:
    main_app()