import streamlit as st
from spellchecker import SpellChecker
import re
import time
from datetime import datetime

# --- 1. UI CONFIGURATION ---
# Using "centered" instead of "wide" to make it look like a focused writing app (like Grammarly)
st.set_page_config(page_title="Lexicon AI Auto-Fix", page_icon="📝", layout="centered")

st.markdown("""
    <style>
    /* Premium SaaS Violet/Slate Theme */
    .stApp { background-color: #f8f9fe; color: #1e293b; }
    
    .app-header {
        background: linear-gradient(135deg, #6366f1 0%, #a855f7 100%);
        padding: 30px;
        border-radius: 12px;
        color: white;
        text-align: center;
        box-shadow: 0 10px 15px -3px rgba(99, 102, 241, 0.3);
        margin-bottom: 25px;
    }
    .app-header h1 { font-family: 'Segoe UI', sans-serif; font-weight: 800; margin: 0; color: white; letter-spacing: -0.5px;}
    .app-header p { margin: 8px 0 0 0; font-size: 1.1rem; color: #e0e7ff; }

    /* Output Canvas Styling */
    .output-canvas {
        font-size: 1.15rem; 
        line-height: 1.7; 
        padding: 20px; 
        background-color: #ffffff; 
        border: 1px solid #e2e8f0;
        border-radius: 8px; 
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);
        color: #334155;
    }
    
    /* Highlight corrected words with a soft violet pill */
    .fixed-word { 
        background-color: #f3e8ff; 
        color: #7e22ce; 
        padding: 2px 8px; 
        border-radius: 12px; 
        font-weight: 700; 
        border: 1px solid #d8b4fe;
    }
    
    /* Log Styling */
    .log-item { background-color: #ffffff; padding: 12px; border-left: 4px solid #a855f7; margin-bottom: 8px; border-radius: 4px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); font-family: 'Consolas', monospace; font-size: 0.9rem;}
    .log-time { color: #94a3b8; font-weight: bold; }
    .log-old { color: #ef4444; text-decoration: line-through; margin-right: 10px;}
    .log-new { color: #10b981; font-weight: bold;}
    </style>
""", unsafe_allow_html=True)

# --- 2. SESSION STATE (Memory) ---
if 'log_history' not in st.session_state:
    st.session_state.log_history = []
if 'total_corrections' not in st.session_state:
    st.session_state.total_corrections = 0
if 'words_checked' not in st.session_state:
    st.session_state.words_checked = 0
if 'accuracy' not in st.session_state:
    st.session_state.accuracy = 100.0

@st.cache_resource
def load_spellchecker():
    return SpellChecker()

spell = load_spellchecker()

# --- 3. HEADER & METRICS (TOP LAYOUT) ---
st.markdown("""
<div class="app-header">
    <h1>📝 Lexicon AI: Syntax Auto-Fix</h1>
    <p><b>Developer:</b> NWAFOR MICHEAL KOSARACHI | <b>Reg:</b> 20231410322 | FUTO CSC 309 (Task 15)</p>
</div>
""", unsafe_allow_html=True)

# Metrics in a 4-column row at the top
m1, m2, m3, m4 = st.columns(4)
with m1: st.metric("Words Scanned", st.session_state.words_checked)
with m2: st.metric("Auto-Fixes", st.session_state.total_corrections)
with m3: st.metric("System Accuracy", f"{st.session_state.accuracy:.1f}%")
with m4:
    if st.button("🗑️ Clear Cache", use_container_width=True):
        st.session_state.log_history = []
        st.session_state.total_corrections = 0
        st.session_state.words_checked = 0
        st.session_state.accuracy = 100.0
        st.rerun()

st.divider()

# --- 4. MAIN WORKSPACE (STACKED LAYOUT) ---
st.markdown("### ✍️ Document Input")
# Auto-triggers when the user clicks outside the box
raw_text = st.text_area("Type or paste your draft here. Lexicon AI will correct it automatically.", height=200, label_visibility="collapsed")

st.markdown("### ✨ Processed Output")

if raw_text.strip():
    start_time = time.time()
    
    matches = list(re.finditer(r'\b[A-Za-z]+\b', raw_text))
    all_words = [match.group() for match in matches]
    
    if len(all_words) > 0:
        st.session_state.words_checked += len(all_words)
        misspelled = spell.unknown(all_words)
        
        corrections_this_run = 0
        final_html = raw_text
        
        for original_word, start, end in reversed([(m.group(), m.start(), m.end()) for m in matches]):
            if original_word.lower() in misspelled:
                correction = spell.correction(original_word.lower())
                
                if correction and correction != original_word.lower():
                    corrections_this_run += 1
                    
                    # New Violet Pill styling for corrected words
                    replacement = f'<span class="fixed-word">{correction}</span>'
                    final_html = final_html[:start] + replacement + final_html[end:]
                    
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    log_entry = f"""
                    <div class="log-item">
                        <span class="log-time">[{timestamp}]</span> 
                        <span class="log-old">{original_word}</span> ➡️ 
                        <span class="log-new">{correction}</span>
                    </div>
                    """
                    st.session_state.log_history.insert(0, log_entry)

        st.session_state.total_corrections += corrections_this_run
        if st.session_state.words_checked > 0:
            st.session_state.accuracy = max(0, 100 - ((st.session_state.total_corrections / st.session_state.words_checked) * 10))

        cpu_time = (time.time() - start_time) * 1000

        # Display the result in the new canvas style
        st.markdown(f'<div class="output-canvas">{final_html}</div>', unsafe_allow_html=True)
        
        st.caption(f"⚡ Scan completed in {cpu_time:.0f}ms. {corrections_this_run} syntactical errors resolved.")
        
else:
    st.info("The output canvas is empty. Start typing above to see the AI in action.")

# --- 5. LOGS (COLLAPSIBLE ACCORDION) ---
st.markdown("<br>", unsafe_allow_html=True)
with st.expander("🛠️ View Detailed Correction Logs", expanded=False):
    if not st.session_state.log_history:
        st.write("No corrections made yet in this session.")
    else:
        for log in st.session_state.log_history[:15]:
            st.markdown(log, unsafe_allow_html=True)