import sys
import streamlit as st
from google import genai
from google.genai import types
import json

# --- PAGE CONFIG ---
st.set_page_config(page_title="ZenFlow AI", page_icon="✨", layout="centered")

# --- HUMANA-STYLE LIGHT THEME CSS ---
st.markdown("""
    <style>
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Light, fresh background */
    .stApp {
        background-color: #F8F9FA; 
    }
    
    /* Hide Streamlit Header/Footer */
    header {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Main Container */
    .block-container {
        padding-top: 4rem !important;
        max-width: 750px;
    }
    
    /* Clean Input Field */
    .stTextArea textarea {
        background-color: #FFFFFF !important;
        color: #111827 !important;
        border-radius: 16px !important;
        border: 1px solid #E5E7EB !important;
        padding: 20px !important;
        font-size: 15px !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05) !important;
        transition: all 0.2s ease;
    }
    .stTextArea textarea:focus {
        border-color: #22C55E !important;
        box-shadow: 0 0 0 4px rgba(34, 197, 94, 0.1) !important;
    }
    
    /* Humana Dark Pill Button */
    .stButton>button {
        background-color: #111827 !important; /* Almost black */
        color: white !important;
        border-radius: 50px !important;
        height: 55px !important;
        width: 100% !important;
        font-weight: 600 !important;
        font-size: 16px !important;
        border: none !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15) !important;
        transition: all 0.2s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        background-color: #1F2937 !important;
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.2) !important;
    }
    
    /* White Cards with soft shadows (Humana style) */
    .task-card {
        background: #FFFFFF;
        padding: 20px;
        border-radius: 16px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.04);
        margin-bottom: 12px;
        font-size: 15px;
        font-weight: 500;
        color: #374151;
        border: 1px solid #F3F4F6;
        display: flex;
        align-items: center;
        transition: transform 0.2s ease;
    }
    .task-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.08);
    }
    
    /* Vibrant Green Accents for urgent/high energy */
    .urgent-card { border-left: 6px solid #22C55E; } /* Lime Green */
    .high-energy-card { border-left: 6px solid #10B981; } /* Emerald */
    .low-energy-card { border-left: 6px solid #D1D5DB; } /* Grey */
    
    /* Typography */
    h1 { 
        font-weight: 700; 
        letter-spacing: -1px; 
        color: #111827; 
        margin-bottom: 0px;
        font-size: 3rem !important;
    }
    .subtitle { 
        font-size: 18px; 
        color: #6B7280; 
        margin-bottom: 2rem; 
        font-weight: 400;
    }
    
    /* Risk Badges (Humana Style) */
    .badge-high { 
        background: #DCFCE7; /* Very light green */
        color: #166534; 
        border: 1px solid #BBF7D0;
        padding: 10px 20px; 
        border-radius: 50px; 
        font-weight: 600; 
        font-size: 14px; 
        display: inline-block;
    }
    .badge-med { 
        background: #FEF3C7; 
        color: #92400E; 
        border: 1px solid #FDE68A;
        padding: 10px 20px; 
        border-radius: 50px; 
        font-weight: 600; 
        font-size: 14px; 
        display: inline-block;
    }
    .badge-low { 
        background: #F3F4F6; 
        color: #374151; 
        border: 1px solid #E5E7EB;
        padding: 10px 20px; 
        border-radius: 50px; 
        font-weight: 600; 
        font-size: 14px; 
        display: inline-block;
    }
    
    /* AI Advice Bubble (Soft Green glow) */
    .advice-box {
        background: linear-gradient(135deg, #F0FDF4 0%, #DCFCE7 100%);
        border: 1px solid #BBF7D0;
        padding: 24px;
        border-radius: 20px;
        color: #166534;
        font-size: 16px;
        font-weight: 500;
        line-height: 1.6;
        box-shadow: 0 10px 25px rgba(34, 197, 94, 0.1);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #E5E7EB;
    }
    [data-testid="stSidebar"] * {
        color: #374151 !important;
    }
    </style>
""", unsafe_allow_html=True)

# --- HEADER ---
st.title("ZenFlow.")
st.markdown("<p class='subtitle'>Stop burning out. Let AI clear the clutter.</p>", unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    st.header("Configuration")
    
    # Check if the key exists in Streamlit secrets (for deployment)
    if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]
        st.success("API Key loaded securely ✅")
    else:
        # Fallback for local testing
        api_key = st.text_input("Gemini API Key", type="password", placeholder="Paste your key here...")
    
    st.markdown("---")
    st.caption("Built for Hackday Dec 2026 🏆")

# --- INPUT ---
user_input = st.text_area("Brain Dump:", 
                          placeholder="e.g., Finish math assignment, reply to boss, buy groceries, fix bug in code, sleep...",
                          height=120,
                          label_visibility="collapsed")

st.write("") # Spacer

# --- BUTTON & LOGIC ---
if st.button("De-stress & Prioritize"):
    if not api_key:
        st.error("Please enter your API Key in the sidebar.")
    elif not user_input:
        st.warning("Please enter some tasks first.")
    else:
        with st.spinner("Analyzing your workload..."):
            try:
                client = genai.Client(api_key=api_key)
                
                prompt = f"""
                You are an empathetic AI Workload Manager. Prevent user burnout while maximizing productivity.
                Output ONLY a raw JSON object:
                {{
                "burnout_risk": "Low/Medium/High",
                "top_3_priority": ["Task 1", "Task 2", "Task 3"],
                "high_energy_tasks": ["Task A", "Task B"],
                "low_energy_tasks": ["Task C"],
                "advice": "A short, empathetic 2-sentence message."
                }}
                Tasks: {user_input}
                """

                response = client.models.generate_content(
                    model='gemini-3.5-flash-lite',
                    contents=prompt,
                    config=types.GenerateContentConfig(response_mime_type="application/json")
                )

                result = json.loads(response.text)
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                # --- RISK METER ---
                risk = result.get("burnout_risk", "Medium")
                if risk == "High":
                    st.markdown(f"<div class='badge-high'>🚨 Burnout Risk: {risk}</div>", unsafe_allow_html=True)
                elif risk == "Medium":
                    st.markdown(f"<div class='badge-med'>⚠️ Burnout Risk: {risk}</div>", unsafe_allow_html=True)
                else:
                    st.markdown(f"<div class='badge-low'>✅ Burnout Risk: {risk}</div>", unsafe_allow_html=True)
                
                st.write("")
                st.write("")

                # --- TOP 3 ---
                st.markdown("<h3 style='font-size: 20px; color: #111827; margin-bottom: 15px;'>Top 3 Priorities</h3>", unsafe_allow_html=True)
                for task in result.get("top_3_priority", []):
                    st.markdown(f"<div class='task-card urgent-card'>🎯 {task}</div>", unsafe_allow_html=True)
                
                st.write("")
                
                # --- ENERGY SPLIT ---
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("<h3 style='font-size: 20px; color: #111827; margin-bottom: 15px;'>High Energy</h3>", unsafe_allow_html=True)
                    for task in result.get("high_energy_tasks", []):
                        st.markdown(f"<div class='task-card high-energy-card'>⚡ {task}</div>", unsafe_allow_html=True)
                        
                with col2:
                    st.markdown("<h3 style='font-size: 20px; color: #111827; margin-bottom: 15px;'>Low Energy</h3>", unsafe_allow_html=True)
                    for task in result.get("low_energy_tasks", []):
                        st.markdown(f"<div class='task-card low-energy-card'>☕ {task}</div>", unsafe_allow_html=True)
                
                st.write("")
                st.write("")
                
                # --- ADVICE ---
                st.markdown("<h3 style='font-size: 20px; color: #111827; margin-bottom: 15px;'>AI Coach</h3>", unsafe_allow_html=True)
                st.markdown(f"<div class='advice-box'>\"{result.get('advice')}\"</div>", unsafe_allow_html=True)

            except Exception as e:
                st.error(f"Error: {e}")