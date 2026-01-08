import streamlit as st
import os
import time
from dotenv import load_dotenv
import google.generativeai as genai
from audio_utils import download_audio

# --- 1. SETUP & CONFIGURATION ---
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
if api_key:
    genai.configure(api_key=api_key)

st.set_page_config(page_title="YouTube Content Generator", layout="wide", page_icon="🎬")

# --- CUSTOM CSS FOR "BETTER UI" ---
st.markdown("""
<style>
    /* 1. Bigger App Title */
    .main-header {font-size: 3rem; font-weight: 800; color: #FF0000; margin-bottom: 0;}
    .sub-header {font-size: 1.2rem; color: #666; margin-top: -15px; margin-bottom: 30px;}
    
    /* 2. Chat Box Styling (Wider & Cleaner) */
    .stChatMessage { 
        padding: 1.5rem; 
        border-radius: 10px; 
        margin-bottom: 1rem;
    }
    div[data-testid="stChatMessageContent"] {
        max-width: 85% !important; /* Forces chat bubbles to be wider */
    }
    
    /* 3. Input Box Styling */
    .stChatInput {
        padding-bottom: 20px;
    }
    
    /* 4. Custom Video Title Card */
    .video-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #FF0000;
        margin-bottom: 20px;
    }
    .video-card h3 {
        margin: 0;
        color: #000;
        font-size: 1.3rem;
    }
    .video-card p {
        margin: 0;
        color: #555;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)

# --- 2. MEMORY INITIALIZATION ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "transcript" not in st.session_state:
    st.session_state.transcript = None
if "video_title" not in st.session_state:
    st.session_state.video_title = ""

# --- 3. SIDEBAR (INPUT) ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/1384/1384060.png", width=60)
    st.markdown("### **Video Loader**")
    
    video_url = st.text_input("Paste YouTube Link:", placeholder="https://youtube.com/...")
    
    if video_url:
        st.video(video_url)

    if st.button("📥 Load & Analyze Video", type="primary"):
        if not video_url:
            st.warning("Please paste a link first.")
        else:
            with st.spinner("🎧 Processing Audio..."):
                audio_path, video_title = download_audio(video_url)
            
            if audio_path:
                try:
                    myfile = genai.upload_file(audio_path)
                    while myfile.state.name == "PROCESSING":
                        time.sleep(1)
                        myfile = genai.get_file(myfile.name)

                    model = genai.GenerativeModel("gemini-flash-latest")
                    result = model.generate_content([myfile, "Transcribe this audio exactly as spoken."])
                    
                    st.session_state.transcript = result.text
                    st.session_state.video_title = video_title
                    st.session_state.messages = [] 
                    st.session_state.messages.append({"role": "assistant", "content": f"✅ **Analysis Complete.** I have memorized the transcript. Ask me anything!"})
                    
                except Exception as e:
                    st.error(f"Error: {e}")

    st.markdown("---")
    
    # Guidance Section
    with st.expander("💡 What can I do?"):
        st.markdown("""
        - "Translate this script to Hindi."
        - "Summarize in 5 bullet points."
        - "Rewrite the hook to be funny."
        - "Extract the best quotes."
        """)

    if st.session_state.transcript:
        with st.expander("📄 View Raw Transcript"):
            st.text_area("Transcript", st.session_state.transcript, height=200)

# --- 4. MAIN WORKSPACE ---

# [UI UPDATE] Big Header
st.markdown('<p class="main-header">YouTube Content Generator</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Professional AI Scripting & Translation</p>', unsafe_allow_html=True)

# [UI UPDATE] Display Video Title nicely if loaded
if st.session_state.video_title:
    st.markdown(f"""
    <div class="video-card">
        <p>CURRENT PROJECT</p>
        <h3>{st.session_state.video_title}</h3>
    </div>
    """, unsafe_allow_html=True)

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        # Download Button logic
        if message["role"] == "assistant" and "Analysis Complete" not in message["content"]:
            st.download_button(
                label="💾 Download This",
                data=message["content"],
                file_name=f"content_{int(time.time())}.txt",
                mime="text/plain"
            )

# Handle User Input
if prompt := st.chat_input("Ask for edits, translation, or summaries..."):
    
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    if st.session_state.transcript:
        with st.chat_message("assistant"):
            with st.spinner("Generating..."):
                model = genai.GenerativeModel("gemini-flash-latest")
                
                # System Prompt
                system_instruction = f"""
                You are an expert Script Editor.
                
                SOURCE TRANSCRIPT:
                "{st.session_state.transcript}"
                
                USER REQUEST:
                "{prompt}"
                
                RULES:
                1. If translating, translate ONLY the spoken dialogue. Keep visual cues/instructions in English.
                2. Maintain professional script format.
                3. Be direct. No filler words.
                """
                
                response = model.generate_content(system_instruction)
                st.markdown(response.text)
                
                st.session_state.messages.append({"role": "assistant", "content": response.text})
                st.rerun() 
    else:
        st.warning("⚠️ Please load a video in the sidebar first!")