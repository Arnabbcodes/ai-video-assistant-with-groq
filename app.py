import base64
import tempfile
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

load_dotenv()

from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarize import summarize, generate_title
from core.extractor import extract_action_items, extract_key_decisions, extract_questions
from core.rag_engine import build_rag_chain, ask_questions

st.set_page_config(page_title="AI Video Assistant", page_icon="🎬", layout="wide")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&display=swap');
.stApp {background: radial-gradient(ellipse 55% 35% at 15% 5%, #3a3a3a 0%, transparent 70%), #121212;}
.stApp, .stApp p, .stApp label, .stApp input, .stApp button {font-family: 'Archivo', sans-serif;}
header[data-testid="stHeader"] {background: transparent;}
.block-container {max-width: 1180px; padding-top: 3rem;}
.hero h1 {font-family: 'Archivo', sans-serif; font-stretch: 125%; font-weight: 900;
  font-size: clamp(2.6rem, 6vw, 5rem); line-height: 1.02; margin: 3rem 0 1rem; padding: 0;}
.hero p {color: #bbb; max-width: 30rem;}
.art {width: 100%; max-width: 460px; display: block; margin: auto;}
.title {font-stretch: 125%; font-weight: 800; font-size: 2rem; margin: 2.5rem 0 1rem;}
.stButton button, .stDownloadButton button {border-radius: 999px; padding: .7rem 2rem;
  border: 2px solid #fff; background: transparent; color: #fff; font-weight: 700;}
.stButton button[kind="primary"] {border: 0; box-shadow: 0 8px 30px rgba(40,30,220,.45);
  background: linear-gradient(115deg, #0a1fbf 30%, #c026d3 62%, #6ee7b7 100%);}
.stButton button:hover, .stDownloadButton button:hover {filter: brightness(1.2); color: #fff;}
.stTabs [data-baseweb="tab"] {font-weight: 700; margin-right: 1.5rem;}
.stApp::before {content: ""; position: fixed; inset: 0; pointer-events: none; opacity: .5;
  background: repeating-radial-gradient(circle at 108% 12%, transparent 0 70px, #262626 71px 100px);
  -webkit-mask-image: linear-gradient(255deg, #000, transparent 55%);
  mask-image: linear-gradient(255deg, #000, transparent 55%);}
[data-testid="stVerticalBlockBorderWrapper"] {border-radius: 24px; background: rgba(255,255,255,.035);
  backdrop-filter: blur(12px);}
.stButton button {transition: transform .2s, filter .2s;}
.stButton button:hover {transform: translateY(-3px);}
.stTextInput input {border-radius: 999px; padding: .8rem 1.3rem;}
[data-testid="stMetric"] {padding: 1rem 1.4rem; border-radius: 20px; border: 1px solid transparent;
  background: linear-gradient(#181818, #181818) padding-box,
  linear-gradient(120deg, #3b46e0, #c026d3, #6ee7b7) border-box;}
.nav {display: flex; justify-content: space-between; align-items: center; font-weight: 800;
  padding: .9rem 1.6rem; border-radius: 999px; background: rgba(255,255,255,.05);
  border: 1px solid rgba(255,255,255,.12); backdrop-filter: blur(14px);}
.nav span:last-child {font-weight: 500; color: #aaa;}
.hero h1 {font-size: clamp(3rem, 7.5vw, 6.4rem); letter-spacing: -.02em;
  background: linear-gradient(100deg, #fff 40%, #a78bfa, #f9a8d4, #6ee7b7, #fff 80%);
  background-size: 250% 100%; -webkit-background-clip: text; background-clip: text;
  -webkit-text-fill-color: transparent; animation: shine 9s linear infinite alternate;}
@keyframes shine {to {background-position: 100% 0;}}
.art {max-width: 560px; filter: drop-shadow(0 30px 60px rgba(120,50,230,.45));}
.cards {display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 1rem; margin-top: 2.5rem;}
.cards div {padding: 1.5rem; border-radius: 24px; background: rgba(255,255,255,.04);
  border: 1px solid rgba(255,255,255,.1); transition: transform .25s, border-color .25s;}
.cards div:hover {transform: translateY(-6px); border-color: #a78bfa;}
.cards b {display: block; font-size: 1.15rem; font-stretch: 115%; margin-bottom: .4rem;}
.cards span {color: #aaa;}
@media (prefers-reduced-motion: reduce) {.hero h1 {animation: none;}}
.hero h1 {font-size: min(4.5rem, 5.5vw); white-space: nowrap; line-height: 1.08;
  background-image: linear-gradient(100deg, #fff 25%, #67e8f9, #a78bfa, #f472b6, #fde68a, #fff 85%);
  filter: drop-shadow(0 4px 0 #3b1d8f) drop-shadow(0 0 22px rgba(167,139,250,.8));
  animation: shine 6s linear infinite alternate, glow 3s ease-in-out infinite alternate;}
@media (max-width: 640px) {.hero h1 {font-size: 9.5vw;}}
@keyframes glow {to {filter: drop-shadow(0 6px 0 #831866) drop-shadow(0 0 38px rgba(244,114,182,.9));}}
@media (prefers-reduced-motion: reduce) {.hero h1 {animation: none;}}
.stApp::after {content: ""; position: fixed; inset: -20%; pointer-events: none; opacity: .28;
  background: radial-gradient(circle at 20% 30%, #3b2bff, transparent 30%),
  radial-gradient(circle at 80% 70%, #d01fb8, transparent 30%),
  radial-gradient(circle at 55% 15%, #0fbf8f, transparent 25%);
  filter: blur(50px); mix-blend-mode: screen; animation: aurora 14s ease-in-out infinite alternate;}
@keyframes aurora {to {transform: translate(8%, -6%) rotate(12deg) scale(1.1);}}
.nav, .cards div {box-shadow: 0 0 30px rgba(139,92,246,.18), inset 0 1px 0 rgba(255,255,255,.14);}
@media (prefers-reduced-motion: reduce) {.stApp::after {animation: none;}}
.nav {animation: drop .8s ease-out both;}
[data-testid="stColumn"]:has(.hero) {animation: zoom 1.1s cubic-bezier(.2,.8,.2,1) both;}
.cards div {animation: rise .9s .5s ease-out backwards;}
@keyframes drop {from {opacity: 0; transform: translateY(-30px);}}
@keyframes zoom {from {opacity: 0; transform: scale(1.25); filter: blur(14px);}}
@keyframes rise {from {opacity: 0; translate: 0 40px;}}
.stTextInput input:focus {box-shadow: 0 0 0 2px #67e8f9, 0 0 28px #67e8f9;}
.stButton button[kind="primary"] {background-size: 220% 100%; animation: flow 3s linear infinite alternate;
  text-transform: uppercase; box-shadow: 0 0 18px #7c3aed, 0 0 45px rgba(236,72,153,.55);}
@keyframes flow {to {background-position: 100% 0;}}
@media (prefers-reduced-motion: reduce) {
  .nav, [data-testid="stColumn"]:has(.hero), .cards div, .stButton button[kind="primary"] {animation: none;}}
</style>
"""

# Original abstract artwork: iridescent blob, sound bars and a tilted ring
BARS = "".join(
    f'<rect class="bar" style="animation-delay:-{i * 0.23:.2f}s" x="{130 + i * 22}" y="{250 - h / 2}" width="9" height="{h}" rx="4.5" fill="#fff"/>'
    for i, h in enumerate([40, 90, 150, 70, 200, 120, 170, 60, 110, 45, 25])
)
ART = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 500">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#6ee7b7"/><stop offset=".4" stop-color="#1d24c9"/>
<stop offset=".75" stop-color="#c026d3"/><stop offset="1" stop-color="#f9a8d4"/>
</linearGradient></defs>
<style>
.blob{{animation:spin 18s ease-in-out infinite alternate;transform-origin:250px 250px}}
.bar{{animation:beat 1.4s ease-in-out infinite alternate;transform-origin:250px 250px}}
.float{{animation:float 5s ease-in-out infinite alternate}}
@keyframes spin{{to{{transform:rotate(25deg) scale(1.06)}}}}
@keyframes beat{{to{{transform:scaleY(.45)}}}}
@keyframes float{{to{{translate:0 18px}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<path class="blob" fill="url(#g)" d="M260 40C360 30 380 130 440 190S450 340 370 370 300 480 200 450 140 360 80 310 50 180 140 140 170 50 260 40Z"/>
{BARS}
<g class="float"><ellipse cx="150" cy="120" rx="95" ry="42" fill="none" stroke="#e8e8e8" stroke-width="30" transform="rotate(-22 150 120)"/></g>
<radialGradient id="ball" cx=".32" cy=".28" r=".8">
<stop offset="0" stop-color="#fff"/><stop offset=".35" stop-color="#a78bfa"/>
<stop offset="1" stop-color="#1b0b5e"/></radialGradient>
<g class="float" style="animation-delay:-2s"><circle cx="418" cy="360" r="46" fill="url(#ball)"/></g>
<g class="float" style="animation-delay:-4s"><circle cx="85" cy="385" r="24" fill="url(#ball)"/></g>
<path fill="#fff" d="M430 50Q434 86 470 90Q434 94 430 130Q426 94 390 90Q426 86 430 50Z"/>
</svg>"""


# Artwork with a 3D particle orbit that follows the mouse
STAGE = """
<style>
body{margin:0;overflow:hidden}
#s{position:relative;width:100vw;height:520px}
img,canvas{position:absolute;inset:0;width:100%;height:100%}
img{object-fit:contain;padding:40px;box-sizing:border-box;transition:transform .2s ease-out;
filter:drop-shadow(0 25px 45px rgba(130,60,240,.5))}
</style>
<div id="s"><img alt="" src="data:image/svg+xml;base64,__ART__"><canvas></canvas></div>
<script>
const box=document.getElementById('s'),img=box.querySelector('img'),
c=box.querySelector('canvas'),g=c.getContext('2d');
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
let mx=0,my=0,t=0;
box.onpointermove=e=>{mx=e.clientX/c.clientWidth-.5;my=e.clientY/520-.5;
 img.style.transform=`perspective(700px) rotateY(${mx*22}deg) rotateX(${-my*22}deg)`;};
box.onpointerleave=()=>{mx=my=0;img.style.transform='';};
const dots=Array.from({length:140},(_,i)=>({a:i*2.4,y:(i/140-.5)*1.5}));
function draw(){
 const w=c.width=c.clientWidth,h=c.height=520,r=Math.min(w,h)*.46;
 for(const d of dots){
  const a=d.a+t+mx*2,x=Math.cos(a),z=Math.sin(a),k=Math.sqrt(1-d.y*d.y*.6);
  g.globalAlpha=.15+(z+1)*.35;
  g.fillStyle=['#fff','#a78bfa','#6ee7b7','#f9a8d4'][d.a*10%4|0];
  g.beginPath();g.arc(w/2+x*k*r,h/2+d.y*r+z*r*(.15+my*.4),1+(z+1),0,7);g.fill();
 }
 if(!still){t+=.004;requestAnimationFrame(draw);}
}
draw();
</script>
"""


def as_text(value):
    """Turn a list or string from the extractors into Markdown."""
    if isinstance(value, (list, tuple)):
        return "\n".join(f"- {item}" for item in value) or "Nothing found."
    return str(value or "Nothing found.")


def run_pipeline(source, language):
    with st.status("Processing your video...", expanded=True) as status:
        st.write("Preparing audio")
        chunks = process_input(source)
        st.write("Transcribing")
        transcript = transcribe_all(chunks, language=language)
        st.write("Writing the summary")
        result = {"transcript": transcript,
                  "title": generate_title(transcript),
                  "summary": summarize(transcript)}
        st.write("Finding action items, decisions and questions")
        result["action_items"] = extract_action_items(transcript)
        result["decisions"] = extract_key_decisions(transcript)
        result["questions"] = extract_questions(transcript)
        st.write("Setting up chat")
        result["rag_chain"] = build_rag_chain(transcript)
        status.update(label="Done", state="complete", expanded=False)
    return result


st.markdown(CSS, unsafe_allow_html=True)

# Drifting starfield
STARS = ",".join(f"{i * 137 % 100}vw {i * 61 % 100}vh {'#fff' if i % 3 else '#a78bfa'}"
                 for i in range(90))
st.markdown(
    "<style>.stars{position:fixed;top:0;left:0;width:2px;height:2px;border-radius:50%;"
    f"pointer-events:none;box-shadow:{STARS};animation:twinkle 4s ease-in-out infinite alternate}}"
    "@keyframes twinkle{from{opacity:.15}to{opacity:.8;translate:0 -18px}}"
    "@media (prefers-reduced-motion:reduce){.stars{animation:none;opacity:.4}}</style>"
    '<div class="stars"></div>',
    unsafe_allow_html=True,
)

st.markdown('<div class="nav"><span>AI Video Assistant</span>'
            '<span>English and Hinglish</span></div>', unsafe_allow_html=True)

left, right = st.columns([1.15, 1], vertical_alignment="center")
with left:
    st.markdown(
        '<div class="hero"><h1>VIDEO<br>ASSISTANT</h1>'
        "<p>Turn a meeting or video into a summary, action items "
        "and a chat you can question.</p></div>",
        unsafe_allow_html=True,
    )
with right:
    encoded = base64.b64encode(ART.encode()).decode()
    stage = STAGE.replace("__ART__", encoded)
    if hasattr(st, "iframe"):  # newer Streamlit
        st.iframe(stage, height=520)
    else:
        components.html(stage, height=520)

panel = st.container(border=True)
with panel:
    mode = st.radio("Source", ["YouTube URL", "Upload file"], horizontal=True)
    url, upload = "", None
    if mode == "YouTube URL":
        url = st.text_input("YouTube URL", placeholder="https://youtube.com/watch?v=...").strip()
    else:
        upload = st.file_uploader("Audio or video file",
                                  type=["mp4", "mkv", "mov", "webm", "mp3", "wav", "m4a"])
    language = st.selectbox("Language", ["english", "hinglish"])

if st.button("Analyze video", type="primary"):
    if not url and not upload:
        st.warning("Add a YouTube URL or upload a file first.")
    else:
        temp_path = None
        try:
            if upload:
                with tempfile.NamedTemporaryFile(delete=False, suffix=Path(upload.name).suffix) as f:
                    f.write(upload.getbuffer())
                    temp_path = f.name
            st.session_state.result = run_pipeline(temp_path or url, language)
            st.session_state.messages = []
        except Exception as e:
            st.error(f"Processing failed: {e}")
        finally:
            if temp_path:
                Path(temp_path).unlink(missing_ok=True)

result = st.session_state.get("result")
if not result:
    st.markdown(
        '<div class="cards">'
        "<div><b>Get the gist</b><span>A title and summary of the whole video.</span></div>"
        "<div><b>Know what's next</b><span>Action items, key decisions and open questions.</span></div>"
        "<div><b>Ask anything</b><span>Chat with the transcript to find details.</span></div>"
        "</div>",
        unsafe_allow_html=True,
    )
if result:
    st.markdown('<div class="title">Results</div>', unsafe_allow_html=True)
    st.subheader(result["title"])
    words = len(result["transcript"].split())
    c1, c2, c3 = st.columns(3)
    c1.metric("Words spoken", f"{words:,}")
    c2.metric("Full read", f"{max(1, round(words / 200))} min")
    c3.metric("Summary read", f"{max(1, round(len(str(result['summary']).split()) / 200))} min")

    sections = {"Summary": "summary", "Action items": "action_items",
                "Key decisions": "decisions", "Open questions": "questions"}
    tabs = st.tabs([*sections, "Transcript", "Chat"])
    for tab, key in zip(tabs, sections.values()):
        with tab:
            st.markdown(as_text(result[key]))

    with tabs[4]:
        st.text_area("Transcript", result["transcript"], height=350, label_visibility="collapsed")

    with tabs[5]:
        history = st.container(height=380)
        ideas = ["What are the main points?", "Who has to do what?", "What is still undecided?"]
        picked = None
        for col, idea in zip(st.columns(3), ideas):
            if col.button(idea, use_container_width=True):
                picked = idea
        question = st.chat_input("Ask about this video") or picked
        if question:
            st.session_state.messages.append(("user", question))
            try:
                with st.spinner("Thinking..."):
                    answer = ask_questions(result["rag_chain"], question)
            except Exception as e:
                answer = f"Couldn't get an answer: {e}"
            st.session_state.messages.append(("assistant", answer))
        with history:
            for role, text in st.session_state.messages:
                st.chat_message(role).markdown(text)

    report = f"# {result['title']}\n\n" + "\n\n".join(
        f"## {name}\n{as_text(result[key])}" for name, key in sections.items())
    st.download_button("Download report", report, "report.md", "text/markdown")
    