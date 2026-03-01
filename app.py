import streamlit as st
from gtts import gTTS
import os
import random
import fitz  # PyMuPDF: Resume photo extraction
import google.generativeai as genai

# 1. AI Guru (Gemini) Configuration
# Inga unga API Key-a podunga
genai.configure(api_key="YOUR_GEMINI_API_KEY")
model = genai.GenerativeModel('gemini-1.5-flash')

# 2. Page Config
st.set_page_config(page_title="HireVibe AI | Doubt Solver", layout="wide")

if 'step' not in st.session_state:
    st.session_state.step = 0
    st.session_state.total_marks = 100
    st.session_state.current_q = ""
    st.session_state.candidate_img = None

# 3. Resume Photo Extractor
def extract_photo(pdf_file):
    try:
        doc = fitz.open(stream=pdf_file.read(), filetype="pdf")
        for page in doc:
            images = page.get_images(full=True)
            if images:
                xref = images[0][0]
                base_image = doc.extract_image(xref)
                return base_image["image"]
        return None
    except: return None

# 4. Sidebar: Candidate Info & Doubt Solver
st.sidebar.title("🧠 HireVibe AI")
name = st.sidebar.text_input("Candidate Name")
role = st.sidebar.selectbox("Role", ["Python Developer", "Tally Accountant"])

st.sidebar.divider()
st.sidebar.subheader("💬 Ask AI Guru a Doubt")
user_query = st.sidebar.text_area("Enna doubt-nu kelunga:")
if st.sidebar.button("Ask AI"):
    if user_query:
        with st.sidebar:
            with st.spinner("Thinking..."):
                response = model.generate_content(user_query)
                st.info(response.text) # AI theliva badhil sollum

st.title("🎓 HireVibe AI: Live Interview & Doubt Solver")

# --- UI Layout ---
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.header("📂 Profile & Interview")
    res_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])
    
    if res_file and st.session_state.candidate_img is None:
        img_data = extract_photo(res_file)
        st.session_state.candidate_img = img_data if img_data else "https://cdn-icons-png.flaticon.com/512/3774/3774299.png"

    if st.button("Get Next Question"):
        if res_file and name:
            st.session_state.step += 1
            questions = {
                "Python Developer": ["What is PEP 8?", "Explain Decorators.", "List vs Tuple?", "What is OOPS?", "What is Lambda?"],
                "Tally Accountant": ["What is GST?", "Golden Rules?", "What is BRS?", "Trial Balance?", "Debit vs Credit Note?"]
            }
            if st.session_state.step <= len(questions[role]):
                st.session_state.current_q = questions[role][st.session_state.step - 1]
                
                # Random Voice Accent (US/UK/India)
                tlds = ['com', 'co.uk', 'co.in']
                tts = gTTS(text=st.session_state.current_q, lang='en', tld=random.choice(tlds))
                tts.save("q.mp3")
                st.audio("q.mp3", autoplay=True)
            else: st.success("Interview Over!")

    if st.session_state.candidate_img:
        st.image(st.session_state.candidate_img, width=250, caption="Candidate View")

with col2:
    st.header("⌨️ Answer Section")
    if st.session_state.step > 0:
        st.subheader(f"Question {st.session_state.step}")
        st.info(st.session_state.current_q)
        
        user_ans = st.text_area("Your Answer:", key=f"ans_{st.session_state.step}")
        
        if st.button("Submit & Score"):
            if len(user_ans.strip()) > 10:
                st.success("✅ Recorded!")
            else:
                st.session_state.total_marks -= 10
                st.error("❌ Too short! -10 Marks")
    
    st.divider()
    st.subheader(f"Total Marks: {st.session_state.total_marks} / 100")
    st.progress(max(0, st.session_state.total_marks))