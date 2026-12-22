import os
import tempfile
from pathlib import Path

import streamlit as st
from utils.audio_processor import separate_audio, SUPPORTED_EXTENSIONS

st.set_page_config(
    page_title="AI Karaoke Maker",
    page_icon="🎤",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .stApp { background: linear-gradient(135deg, #0b1020 0%, #17112b 55%, #101827 100%); }
    [data-testid="stHeader"] { background: transparent; }
    .hero {
        padding: 2rem 1.8rem; border: 1px solid rgba(180,150,255,.22);
        border-radius: 22px; background: linear-gradient(120deg, rgba(93,55,155,.28), rgba(24,35,65,.55));
        margin-bottom: 1.4rem;
    }
    .hero h1 { margin: 0; font-size: 2.5rem; }
    .hero p { color: #c6c9dc; margin: .6rem 0 0; }
    .small-muted { color: #aeb4c9; font-size: .9rem; }
    div[data-testid="stMetric"] { background: rgba(255,255,255,.04); padding: 1rem; border-radius: 14px; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🎛️ Studio settings")
    model = st.selectbox(
        "AI separation model",
        ["htdemucs", "htdemucs_ft"],
        index=0,
        help="htdemucs is the recommended high-quality general-purpose model. htdemucs_ft can take longer and may use more memory."
    )
    shifts = st.select_slider("Quality / speed", options=[1, 2, 3], value=1,
                              help="More shifts can improve separation slightly but increase processing time.")
    overlap = st.slider("Segment overlap", min_value=0.10, max_value=0.50, value=0.25, step=0.05)
    st.caption("Processing runs on the Streamlit server. Large or long tracks may exceed cloud memory/time limits.")
    st.markdown("---")
    st.markdown("**How it works**")
    st.caption("Demucs separates a song into vocal and accompaniment stems. This app exports both as WAV files.")

st.markdown("""
<div class="hero">
  <h1>🎤 AI Karaoke Maker</h1>
  <p>Separate vocals and instrumental music from your audio — then preview and download both tracks.</p>
</div>
""", unsafe_allow_html=True)

left, right = st.columns([1.35, 0.85], gap="large")
with left:
    st.subheader("1. Upload your audio")
    uploaded = st.file_uploader(
        "Choose an audio file",
        type=SUPPORTED_EXTENSIONS,
        help="Supported: MP3, WAV, FLAC, M4A, OGG, and AIFF. For best results, use a clear, high-quality source."
    )
    if uploaded:
        st.audio(uploaded)
        st.success(f"Ready: {uploaded.name} · {uploaded.size / (1024*1024):.1f} MB")

with right:
    st.subheader("2. Create your stems")
    st.info("The AI creates two separate files: **Vocals** and **Instrumental**.")
    st.markdown('<p class="small-muted">Best results usually come from clean studio recordings. Separation is not perfect and may leave faint vocal artifacts.</p>', unsafe_allow_html=True)

    run = st.button("✨ Separate vocals & music", type="primary", use_container_width=True,
                    disabled=uploaded is None)

if run and uploaded:
    suffix = Path(uploaded.name).suffix.lower()
    if not suffix:
        suffix = ".audio"
    progress = st.progress(0, text="Preparing audio…")
    status = st.empty()
    try:
        with tempfile.TemporaryDirectory(prefix="karaoke_") as tmp:
            input_path = Path(tmp) / f"input{suffix}"
            input_path.write_bytes(uploaded.getvalue())
            progress.progress(10, text="Audio uploaded. Loading AI model…")
            status.info("This may take several minutes, especially on the first run while the model is downloaded.")
            vocals_path, instrumental_path = separate_audio(
                input_path=input_path,
                output_dir=Path(tmp) / "separated",
                model=model,
                shifts=shifts,
                overlap=overlap,
                progress_callback=lambda pct, msg: progress.progress(pct, text=msg),
            )
            progress.progress(100, text="Separation complete!")
            status.success("Your two audio stems are ready.")
            st.session_state["karaoke_results"] = {
                "vocals": vocals_path.read_bytes(),
                "instrumental": instrumental_path.read_bytes(),
                "source_name": uploaded.name,
            }
    except Exception as exc:
        status.error("Could not process this audio.")
        st.exception(exc)
        st.markdown("""
        **Troubleshooting**
        - Try a shorter audio file or a smaller MP3.
        - Confirm the file plays normally before uploading.
        - If deployed on a free cloud instance, the process may run out of RAM or time.
        - Check the app logs for the full error details.
        """)

results = st.session_state.get("karaoke_results")
if results:
    st.markdown("---")
    st.subheader("🎧 Your separated tracks")
    st.caption(f"Source: {results['source_name']}")
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown("### 🎙️ Vocals")
        st.audio(results["vocals"], format="audio/wav")
        st.download_button("⬇️ Download vocals (WAV)", results["vocals"],
                           file_name="vocals.wav", mime="audio/wav", use_container_width=True)
    with c2:
        st.markdown("### 🎹 Instrumental / Karaoke")
        st.audio(results["instrumental"], format="audio/wav")
        st.download_button("⬇️ Download instrumental (WAV)", results["instrumental"],
                           file_name="instrumental_karaoke.wav", mime="audio/wav", use_container_width=True)
    st.success("Done! You can use the instrumental track as your karaoke backing track.")

st.markdown("---")
st.caption("Use only audio you own or have permission to process. Uploaded audio is processed temporarily for this session; avoid uploading private or sensitive recordings.")
