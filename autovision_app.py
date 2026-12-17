import os
import gdown
import streamlit as st
import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import time
import base64
from io import BytesIO

# --- Page Config ---
st.set_page_config(
    page_title="AutoVision AI | Next-Gen Traffic Classifier",
    page_icon="🚘",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- CSS: Cyber-Grid, Moving Highway Animation, Glassmorphism & Glow ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@300;400;500;600&display=swap');

.stApp {
    background-color: #03060c;
    background-image:
        linear-gradient(rgba(56, 189, 248, 0.04) 1px, transparent 1px),
        linear-gradient(90deg, rgba(56, 189, 248, 0.04) 1px, transparent 1px);
    background-size: 46px 46px;
    color: #f8fafc;
    font-family: 'Inter', sans-serif;
    overflow-x: hidden;
}

/* Ambient Glowing Orbs */
.stApp::before, .stApp::after {
    content: "";
    position: fixed;
    width: 480px;
    height: 480px;
    border-radius: 50%;
    filter: blur(140px);
    z-index: 0;
    pointer-events: none;
    animation: floatOrb 10s ease-in-out infinite alternate;
}
.stApp::before {
    background: rgba(56, 189, 248, 0.17);
    top: -140px;
    left: -120px;
}
.stApp::after {
    background: rgba(168, 85, 247, 0.16);
    bottom: -140px;
    right: -120px;
    animation-delay: 2s;
}

#MainMenu, footer, header { visibility: hidden; }
[data-testid="collapsedControl"] { display: none; }

@keyframes floatOrb {
    0% { transform: translate(0, 0) scale(1); }
    100% { transform: translate(45px, 35px) scale(1.12); }
}
@keyframes fadeSlideUp {
    0% { opacity: 0; transform: translateY(24px); }
    100% { opacity: 1; transform: translateY(0); }
}
@keyframes gradientFlow {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
@keyframes pulseRing {
    0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.8); }
    70% { box-shadow: 0 0 0 10px rgba(16, 185, 129, 0); }
    100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
}
@keyframes driveAcross {
    0% { transform: translateX(-120px); opacity: 0; }
    10% { opacity: 1; }
    90% { opacity: 1; }
    100% { transform: translateX(110vw); opacity: 0; }
}
@keyframes roadDash {
    0% { background-position: 0 0; }
    100% { background-position: -80px 0; }
}
@keyframes barFill {
    0% { width: 0%; }
}
@keyframes laserScan {
    0% { top: 0%; opacity: 0; }
    10% { opacity: 1; }
    90% { opacity: 1; }
    100% { top: 98%; opacity: 0; }
}

/* Hero Section */
.hero-wrap {
    position: relative;
    z-index: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    padding: 2.5rem 1rem 1.5rem 1rem;
    animation: fadeSlideUp 0.8s ease-out;
}
.live-pill {
    display: inline-flex;
    align-items: center;
    gap: 9px;
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.45);
    color: #34d399;
    padding: 7px 18px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-bottom: 1.2rem;
}
.live-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #10b981;
    animation: pulseRing 1.8s infinite;
}
.hero-title {
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: clamp(2.8rem, 5.5vw, 4.8rem);
    font-weight: 700;
    line-height: 1.05;
    margin: 0;
    background: linear-gradient(270deg, #38bdf8, #818cf8, #e879f9, #38bdf8);
    background-size: 300% 300%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: gradientFlow 6s ease infinite;
}
.hero-desc {
    color: #94a3b8;
    font-size: 1.12rem;
    max-width: 680px;
    margin: 1rem auto 0 auto;
    line-height: 1.65;
    text-align: center !important;
}

/* Animated Highway Strip */
.highway-wrap {
    position: relative;
    width: 100%;
    max-width: 900px;
    height: 54px;
    margin: 1.6rem auto 0.5rem auto;
    border-radius: 999px;
    background: rgba(15, 23, 42, 0.7);
    border: 1px solid rgba(56, 189, 248, 0.25);
    overflow: hidden;
    display: flex;
    align-items: center;
}
.road-lines {
    position: absolute;
    width: 100%;
    height: 3px;
    background-image: repeating-linear-gradient(90deg, rgba(56, 189, 248, 0.45) 0 36px, transparent 36px 80px);
    animation: roadDash 1.2s linear infinite;
}
.vehicle-runner {
    position: absolute;
    font-size: 1.8rem;
    top: 10px;
    animation: driveAcross 7s linear infinite;
}
.v2 { animation-delay: 1.8s; animation-duration: 6.2s; }
.v3 { animation-delay: 3.6s; animation-duration: 8s; }
.v4 { animation-delay: 5.2s; animation-duration: 5.8s; }

/* Stats Bar */
.stats-bar {
    display: flex;
    justify-content: center;
    flex-wrap: wrap;
    gap: 1.5rem;
    margin: 1.2rem auto 2rem auto;
    max-width: 820px;
}
.stat-chip {
    background: rgba(15, 23, 42, 0.65);
    border: 1px solid rgba(148, 163, 184, 0.16);
    padding: 0.6rem 1.3rem;
    border-radius: 12px;
    font-size: 0.88rem;
    color: #cbd5e1;
    backdrop-filter: blur(10px);
}
.stat-chip b { color: #38bdf8; }

/* Glass Cards Grid */
.cards-grid {
    position: relative;
    z-index: 1;
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 1.2rem;
    margin: 1rem 0 2.5rem 0;
    animation: fadeSlideUp 1s ease-out;
}
.glass-card {
    background: rgba(15, 23, 42, 0.58);
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-radius: 18px;
    padding: 1.5rem;
    backdrop-filter: blur(14px);
    transition: all 0.35s cubic-bezier(0.22, 1, 0.36, 1);
}
.glass-card:hover {
    transform: translateY(-7px);
    border-color: rgba(56, 189, 248, 0.55);
    box-shadow: 0 18px 36px -12px rgba(56, 189, 248, 0.3);
}
.c-icon { font-size: 1.9rem; margin-bottom: 0.6rem; }
.c-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.06rem;
    font-weight: 600;
    color: #f1f5f9;
    margin-bottom: 0.35rem;
}
.c-text { font-size: 0.87rem; color: #94a3b8; margin: 0; line-height: 1.5; }

/* Styled Uploader */
[data-testid="stFileUploader"] {
    position: relative;
    z-index: 1;
    background: rgba(15, 23, 42, 0.72);
    border: 2px dashed rgba(56, 189, 248, 0.5);
    border-radius: 20px;
    padding: 1.8rem;
    backdrop-filter: blur(12px);
    transition: all 0.3s ease;
}
[data-testid="stFileUploader"]:hover {
    border-color: #38bdf8;
    box-shadow: 0 0 34px rgba(56, 189, 248, 0.25);
}

/* Laser Scan Image Frame */
.scan-box {
    position: relative;
    border-radius: 20px;
    overflow: hidden;
    border: 1px solid rgba(56, 189, 248, 0.45);
    box-shadow: 0 20px 45px -15px rgba(0, 0, 0, 0.7);
    animation: fadeSlideUp 0.6s ease-out;
}
.scan-box img { width: 100%; display: block; }
.scan-line {
    position: absolute;
    left: 0;
    width: 100%;
    height: 4px;
    background: linear-gradient(90deg, transparent, #38bdf8, #e879f9, transparent);
    box-shadow: 0 0 18px #38bdf8;
    animation: laserScan 2.5s ease-in-out infinite;
}

/* Result Panel */
.result-panel {
    position: relative;
    z-index: 1;
    background: linear-gradient(145deg, rgba(30, 41, 59, 0.76), rgba(15, 23, 42, 0.92));
    border: 1px solid rgba(56, 189, 248, 0.38);
    border-radius: 22px;
    padding: 2rem;
    backdrop-filter: blur(16px);
    box-shadow: 0 25px 50px -15px rgba(0, 0, 0, 0.65);
    animation: fadeSlideUp 0.7s ease-out;
}
.res-tag {
    font-size: 0.8rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #38bdf8;
    font-weight: 600;
}
.res-class {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 3rem;
    font-weight: 700;
    color: #ffffff;
    margin: 0.25rem 0 0.6rem 0;
}
.res-conf {
    display: inline-block;
    padding: 7px 16px;
    border-radius: 12px;
    background: rgba(34, 197, 94, 0.15);
    border: 1px solid rgba(34, 197, 94, 0.45);
    color: #4ade80;
    font-weight: 600;
    font-size: 1.05rem;
}

/* Probability Bars */
.p-row { margin-bottom: 1.05rem; }
.p-head {
    display: flex;
    justify-content: space-between;
    font-size: 0.95rem;
    color: #e2e8f0;
    margin-bottom: 0.4rem;
}
.p-track {
    width: 100%;
    height: 12px;
    background: rgba(255, 255, 255, 0.08);
    border-radius: 999px;
    overflow: hidden;
}
.p-bar {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #6366f1, #38bdf8);
    animation: barFill 1s cubic-bezier(0.22, 1, 0.36, 1) forwards;
}
.p-bar.winner {
    background: linear-gradient(90deg, #10b981, #38bdf8, #e879f9);
    box-shadow: 0 0 14px rgba(56, 189, 248, 0.65);
}
/* Sleek Animated Pipeline Strip (Replaces Feature Cards) */
.pipeline-wrap {
    position: relative;
    z-index: 1;
    max-width: 920px;
    margin: 0.5rem auto 2.2rem auto;
    padding: 1.1rem 1.4rem;
    border-radius: 999px;
    background: rgba(15, 23, 42, 0.55);
    border: 1px solid rgba(56, 189, 248, 0.25);
    backdrop-filter: blur(14px);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    overflow: hidden;
    animation: fadeSlideUp 0.9s ease-out;
}
.pipeline-line {
    position: absolute;
    left: 6%;
    right: 6%;
    top: 50%;
    height: 2px;
    background: rgba(56, 189, 248, 0.18);
    transform: translateY(-50%);
    z-index: 0;
}
.pipeline-pulse {
    position: absolute;
    top: 50%;
    left: 0;
    width: 90px;
    height: 3px;
    border-radius: 999px;
    background: linear-gradient(90deg, transparent, #38bdf8, #e879f9, transparent);
    box-shadow: 0 0 14px #38bdf8;
    transform: translateY(-50%);
    animation: signalMove 2.8s ease-in-out infinite;
    z-index: 0;
}
@keyframes signalMove {
    0% { left: -10%; opacity: 0; }
    15% { opacity: 1; }
    85% { opacity: 1; }
    100% { left: 100%; opacity: 0; }
}
.pipe-node {
    position: relative;
    z-index: 1;
    display: flex;
    align-items: center;
    gap: 8px;
    background: #0b1120;
    border: 1px solid rgba(148, 163, 184, 0.25);
    padding: 0.55rem 1.05rem;
    border-radius: 999px;
    font-size: 0.85rem;
    font-weight: 500;
    color: #e2e8f0;
    transition: all 0.3s ease;
    white-space: nowrap;
}
.pipe-node:hover {
    border-color: #38bdf8;
    box-shadow: 0 0 18px rgba(56, 189, 248, 0.35);
    transform: translateY(-2px);
}
.pipe-step {
    color: #38bdf8;
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 0.75rem;
}
</style>
""", unsafe_allow_html=True)

# --- Constants ---
CLASSES = ["Bus", "Car", "Motorcycle", "Truck"]
ICONS = {"Bus": "🚌", "Car": "🚗", "Motorcycle": "🏍️", "Truck": "🚚"}
MODEL_PATH = "resnet50_vehicle_classifier.pth"
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

@st.cache_resource
GDRIVE_FILE_ID = "1ha-optiCP4J1v0OYlPwgLxJtJtRJSUdK"

@st.cache_resource
def load_model():
    if not os.path.exists(MODEL_PATH):
        url = f"https://drive.google.com/uc?id={GDRIVE_FILE_ID}"
        with st.spinner("Downloading ResNet50 model weights from Google Drive..."):
            gdown.download(url, MODEL_PATH, quiet=False)

    model = models.resnet50(weights=None)
    model.fc = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(model.fc.in_features, len(CLASSES))
    )
    model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
    model.to(DEVICE).eval()
    return model

preprocess = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

def predict_image(image: Image.Image, model):
    tensor = preprocess(image).unsqueeze(0).to(DEVICE)
    with torch.no_grad():
        probs = torch.nn.functional.softmax(model(tensor)[0], dim=0).cpu().numpy()
    return probs

def pil_to_base64(image: Image.Image):
    buf = BytesIO()
    image.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")

# --- HERO WITH MOVING HIGHWAY ---
st.markdown(f"""
<div class="hero-wrap">
<div class="live-pill"><div class="live-dot"></div>ResNet50 Vision Engine Active &bull; {str(DEVICE).upper()}</div>
<h1 class="hero-title">AutoVision Traffic AI</h1>
<p class="hero-desc">Real-time intelligent vehicle classification powered by a fine-tuned <b>ResNet50</b> deep neural network. Drop any road image below to detect <b>Buses, Cars, Motorcycles, and Trucks</b> with live confidence analytics.</p>
<div class="highway-wrap">
<div class="road-lines"></div>
<div class="vehicle-runner">🚗</div>
<div class="vehicle-runner v2">🚌</div>
<div class="vehicle-runner v3">🏍️</div>
<div class="vehicle-runner v4">🚚</div>
</div>
<div class="stats-bar">
<div class="stat-chip">⚡ Model: <b>ResNet50</b></div>
<div class="stat-chip">📐 Input: <b>224 × 224 RGB</b></div>
<div class="stat-chip">🎯 Classes: <b>4 Vehicles</b></div>
<div class="stat-chip">🖥️ Device: <b>{str(DEVICE).upper()}</b></div>
</div>
</div>
""", unsafe_allow_html=True)

# --- ANIMATED NEURAL PIPELINE ---
st.markdown("""
<div class="pipeline-wrap">
<div class="pipeline-line"></div>
<div class="pipeline-pulse"></div>
<div class="pipe-node"><span class="pipe-step">01</span> 📸 Road Image</div>
<div class="pipe-node"><span class="pipe-step">02</span> 📐 224×224 Tensor</div>
<div class="pipe-node"><span class="pipe-step">03</span> 🧠 ResNet50 Scan</div>
<div class="pipe-node"><span class="pipe-step">04</span> 🎯 Live Prediction</div>
</div>
""", unsafe_allow_html=True)

# --- Load Model ---
try:
    model = load_model()
except FileNotFoundError:
    st.error(f"Could not find `{MODEL_PATH}` in this folder. Place it next to `autovision_app.py`.")
    st.stop()

# --- UPLOADER ---
st.markdown("<h3 style='text-align:center; font-family:Space Grotesk,sans-serif; margin-bottom:1rem;'>📤 Upload a Road Image</h3>", unsafe_allow_html=True)
uploaded = st.file_uploader("Upload", type=["jpg", "jpeg", "png", "webp"], label_visibility="collapsed")

if uploaded is not None:
    image = Image.open(uploaded).convert("RGB")
    with st.spinner("🔍 Running ResNet50 Neural Analysis..."):
        time.sleep(0.45)
        probs = predict_image(image, model)

    top_idx = int(probs.argmax())
    top_class = CLASSES[top_idx]
    top_conf = float(probs[top_idx]) * 100
    img_b64 = pil_to_base64(image)

    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns([1.05, 1], gap="large")

    with col1:
        st.markdown(f'<div class="scan-box"><img src="data:image/png;base64,{img_b64}" alt="Uploaded Vehicle"><div class="scan-line"></div></div>', unsafe_allow_html=True)

    with col2:
        # NO leading indentation so Streamlit renders pure HTML instead of code blocks
        bars_html = ""
        for i, cls in enumerate(CLASSES):
            pct = float(probs[i]) * 100
            win = "winner" if i == top_idx else ""
            bars_html += f'<div class="p-row"><div class="p-head"><span>{ICONS[cls]} {cls}</span><span><b>{pct:.2f}%</b></span></div><div class="p-track"><div class="p-bar {win}" style="width: {pct:.2f}%;"></div></div></div>'

        result_html = (
            f'<div class="result-panel">'
            f'<div class="res-tag">Primary Detection</div>'
            f'<div class="res-class">{ICONS[top_class]} {top_class}</div>'
            f'<div class="res-conf">Confidence: {top_conf:.2f}%</div>'
            f'<hr style="border-color: rgba(148,163,184,0.18); margin: 1.5rem 0;">'
            f'<div style="font-size:0.82rem; color:#94a3b8; letter-spacing:0.08em; text-transform:uppercase; font-weight:600; margin-bottom:1rem;">Class Probability Breakdown</div>'
            f'{bars_html}'
            f'</div>'
        )
        st.markdown(result_html, unsafe_allow_html=True)