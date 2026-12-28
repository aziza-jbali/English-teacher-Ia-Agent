# # # import streamlit as st
# # # import hashlib
# # # from pathlib import Path
# # # from datetime import datetime

# # # import tutor
# # # from speech_to_text import SpeechToText
# # # from tts import generate_speech
# # # from avatar import render_avatar


# # # @st.cache_resource
# # # def load_speech_model():
# # #     return SpeechToText(model_name="tiny")


# # # # --------------------------------------------------
# # # # PAGE CONFIGURATION
# # # # --------------------------------------------------

# # # st.set_page_config(page_title="English Tutor", page_icon="🎓", layout="wide")

# # # # --------------------------------------------------
# # # # THEME (CSS)
# # # # --------------------------------------------------

# # # st.markdown(
# # #     """
# # # <style>
# # # @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap');

# # # :root {
# # #   --ink: #0d0b24;
# # #   --glass: rgba(255,255,255,.06);
# # #   --edge: rgba(255,255,255,.14);
# # #   --text: #f2f0ff;
# # #   --muted: #a9a4d4;
# # #   --violet: #8b5cf6;
# # #   --pink: #f472b6;
# # #   --cyan: #22d3ee;
# # # }

# # # html, body, .stApp, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; color: var(--text); }
# # # header[data-testid="stHeader"] { background: transparent; }
# # # #MainMenu, footer { visibility: hidden; }
# # # .block-container { max-width: 1180px; padding-top: 2.2rem; }

# # # /* Aurora backdrop: the one big moment */
# # # .stApp {
# # #   background:
# # #     radial-gradient(60rem 40rem at 10% -10%, rgba(139,92,246,.55), transparent 60%),
# # #     radial-gradient(50rem 36rem at 100% 10%, rgba(34,211,238,.28), transparent 60%),
# # #     radial-gradient(46rem 34rem at 60% 110%, rgba(244,114,182,.34), transparent 60%),
# # #     var(--ink);
# # #   background-attachment: fixed;
# # # }
# # # .stApp::before {
# # #   content: ""; position: fixed; inset: -20%; z-index: 0; pointer-events: none;
# # #   background: conic-gradient(from 0deg at 50% 50%, rgba(139,92,246,.18), rgba(34,211,238,.12), rgba(244,114,182,.18), rgba(139,92,246,.18));
# # #   filter: blur(90px); animation: drift 38s linear infinite;
# # # }
# # # @keyframes drift { to { transform: rotate(360deg); } }
# # # .block-container { position: relative; z-index: 1; }

# # # /* Hero */
# # # .hero { text-align: left; margin-bottom: 1.6rem; }
# # # .hero h1 {
# # #   font-family: 'Fraunces', serif; font-weight: 700; font-size: clamp(2.4rem, 6vw, 4.2rem);
# # #   line-height: 1.02; margin: 0; letter-spacing: -.02em;
# # #   background: linear-gradient(95deg, #fff 10%, #c4b5fd 45%, #f9a8d4 80%);
# # #   -webkit-background-clip: text; background-clip: text; color: transparent;
# # # }
# # # .hero p { color: var(--muted); font-size: 1.1rem; margin: .7rem 0 0; max-width: 34rem; }

# # # /* Panel titles */
# # # h3, [data-testid="stSubheader"] { font-family: 'Fraunces', serif !important; font-weight: 500 !important; color: var(--text) !important; letter-spacing: -.01em; }

# # # /* Glass chat panel */
# # # [data-testid="stVerticalBlockBorderWrapper"] {
# # #   background: var(--glass); border: 1px solid var(--edge) !important; border-radius: 26px !important;
# # #   backdrop-filter: blur(22px) saturate(140%); -webkit-backdrop-filter: blur(22px) saturate(140%);
# # #   box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), inset 0 1px 0 rgba(255,255,255,.12);
# # # }

# # # /* Messages */
# # # [data-testid="stChatMessage"] {
# # #   background: linear-gradient(135deg, rgba(139,92,246,.85), rgba(244,114,182,.75));
# # #   border-radius: 20px 20px 6px 20px; padding: .9rem 1.1rem; margin-left: 18%;
# # #   box-shadow: 0 12px 30px -12px rgba(139,92,246,.7);
# # # }
# # # [data-testid="stChatMessage"]:has([data-testid*="Assistant"]) {
# # #   background: var(--glass); border: 1px solid var(--edge);
# # #   border-radius: 20px 20px 20px 6px; margin-left: 0; margin-right: 18%; box-shadow: none;
# # # }
# # # [data-testid="stChatMessage"] p { color: #fff; line-height: 1.55; }

# # # /* Empty state */
# # # [data-testid="stAlert"] { background: transparent; border: 1px dashed var(--edge); border-radius: 18px; color: var(--muted); }

# # # /* Voice recorder */
# # # [data-testid="stAudioInput"] {
# # #   border-radius: 22px; padding: .35rem; background: var(--glass); border: 1px solid var(--edge);
# # #   animation: halo 3.6s ease-in-out infinite;
# # # }
# # # @keyframes halo {
# # #   0%, 100% { box-shadow: 0 0 0 0 rgba(34,211,238,.0), 0 0 28px rgba(139,92,246,.25); }
# # #   50%      { box-shadow: 0 0 0 6px rgba(34,211,238,.10), 0 0 46px rgba(34,211,238,.35); }
# # # }
# # # [data-testid="stAudioInput"] label p, .stTextArea label p { color: var(--muted) !important; font-size: .9rem; }
# # # audio { width: 100%; border-radius: 14px; }

# # # /* Text area */
# # # .stTextArea [data-baseweb="textarea"],
# # # .stTextArea [data-baseweb="base-input"] {
# # #   background: rgba(10,8,32,.72) !important; border: 1px solid var(--edge) !important;
# # #   border-radius: 18px !important; overflow: hidden; transition: border-color .2s, box-shadow .2s;
# # # }
# # # .stTextArea [data-baseweb="textarea"]:focus-within {
# # #   border-color: var(--cyan) !important; box-shadow: 0 0 0 3px rgba(34,211,238,.28), 0 0 30px rgba(34,211,238,.25) !important;
# # # }
# # # .stTextArea textarea {
# # #   background: transparent !important; color: #fff !important; -webkit-text-fill-color: #fff;
# # #   padding: 1rem !important; font-size: 1rem; line-height: 1.5; caret-color: var(--cyan);
# # # }
# # # .stTextArea textarea::placeholder { color: #8e89bd !important; -webkit-text-fill-color: #8e89bd; opacity: 1; }

# # # /* Audio recorder: dark inner bar instead of white */
# # # [data-testid="stAudioInput"] div { background-color: transparent !important; }
# # # [data-testid="stAudioInput"] > div:last-child, [data-testid="stAudioInput"] [data-baseweb] {
# # #   background-color: rgba(10,8,32,.72) !important; border-radius: 16px !important;
# # # }
# # # [data-testid="stAudioInput"] span, [data-testid="stAudioInput"] p, [data-testid="stAudioInput"] code { color: #d9d4ff !important; }
# # # [data-testid="stAudioInput"] svg { fill: var(--cyan) !important; color: var(--cyan) !important; }
# # # [data-testid="stAudioInput"] button { background: rgba(255,255,255,.08) !important; border-radius: 12px !important; }

# # # /* Buttons */
# # # .stButton > button {
# # #   border-radius: 16px; border: 1px solid var(--edge); background: var(--glass); color: var(--text);
# # #   font-weight: 600; padding: .7rem 1.2rem; transition: transform .15s ease, box-shadow .15s ease;
# # # }
# # # .stButton > button:hover { transform: translateY(-2px); border-color: var(--cyan); color: #fff; }
# # # .stButton > button[kind="primary"] {
# # #   border: 0; font-size: 1.05rem; padding: .9rem 1.2rem;
# # #   background: linear-gradient(95deg, var(--violet), var(--pink) 60%, #fb923c);
# # #   box-shadow: 0 16px 40px -12px rgba(244,114,182,.75);
# # # }
# # # .stButton > button[kind="primary"]:hover { box-shadow: 0 20px 50px -10px rgba(244,114,182,.95); }
# # # .stButton > button:focus-visible { outline: 3px solid var(--cyan); outline-offset: 2px; }

# # # /* ---------- ANIMATION ---------- */

# # # /* Headline: flowing gradient */
# # # .hero h1 { background-size: 250% 100%; animation: flow 7s ease-in-out infinite alternate, rise .9s cubic-bezier(.2,.8,.2,1) both; }
# # # @keyframes flow { from { background-position: 0% 50%; } to { background-position: 100% 50%; } }
# # # @keyframes rise { from { opacity: 0; transform: translateY(28px); filter: blur(8px); } to { opacity: 1; transform: none; filter: none; } }
# # # .hero p { animation: rise .9s .2s cubic-bezier(.2,.8,.2,1) both; }

# # # /* Floating glow orbs */
# # # .orb { position: fixed; z-index: 0; border-radius: 50%; pointer-events: none; filter: blur(2px); opacity: .75; }
# # # .o1 { width: 18rem; height: 18rem; top: 8%;  left: -5rem;  background: radial-gradient(circle at 30% 30%, rgba(167,139,250,.9), transparent 70%); animation: float1 14s ease-in-out infinite; }
# # # .o2 { width: 14rem; height: 14rem; top: 50%; right: -4rem; background: radial-gradient(circle at 30% 30%, rgba(34,211,238,.8), transparent 70%);  animation: float2 17s ease-in-out infinite; }
# # # .o3 { width: 11rem; height: 11rem; bottom: 4%; left: 38%;  background: radial-gradient(circle at 30% 30%, rgba(244,114,182,.8), transparent 70%); animation: float3 12s ease-in-out infinite; }
# # # @keyframes float1 { 0%,100% { transform: translate(0,0) scale(1); }   50% { transform: translate(70px,90px) scale(1.15); } }
# # # @keyframes float2 { 0%,100% { transform: translate(0,0) scale(1); }   50% { transform: translate(-90px,-70px) scale(1.2); } }
# # # @keyframes float3 { 0%,100% { transform: translate(0,0) scale(1); }   50% { transform: translate(60px,-80px) scale(.85); } }

# # # /* Equalizer wave */
# # # .wave { display: flex; align-items: center; gap: 6px; height: 46px; margin-top: 1.4rem; animation: rise .9s .4s both; }
# # # .wave span { width: 5px; height: 100%; border-radius: 6px; background: linear-gradient(to top, var(--violet), var(--cyan)); transform-origin: center; animation: eq 1.1s ease-in-out infinite; }
# # # .wave span:nth-child(odd)  { animation-duration: 1.4s; }
# # # .wave span:nth-child(3n)   { animation-duration: .9s; background: linear-gradient(to top, var(--pink), var(--violet)); }
# # # .wave span:nth-child(1)  { animation-delay: -.1s; } .wave span:nth-child(2)  { animation-delay: -.5s; }
# # # .wave span:nth-child(3)  { animation-delay: -.9s; } .wave span:nth-child(4)  { animation-delay: -.3s; }
# # # .wave span:nth-child(5)  { animation-delay: -.7s; } .wave span:nth-child(6)  { animation-delay: -.2s; }
# # # .wave span:nth-child(7)  { animation-delay: -.6s; } .wave span:nth-child(8)  { animation-delay: -.4s; }
# # # .wave span:nth-child(9)  { animation-delay: -.8s; } .wave span:nth-child(10) { animation-delay: -.15s; }
# # # .wave span:nth-child(11) { animation-delay: -.55s; } .wave span:nth-child(12) { animation-delay: -.95s; }
# # # .wave span:nth-child(13) { animation-delay: -.35s; } .wave span:nth-child(14) { animation-delay: -.75s; }
# # # @keyframes eq { 0%,100% { transform: scaleY(.15); } 50% { transform: scaleY(1); } }

# # # /* Panels slide in one after the other */
# # # [data-testid="stHorizontalBlock"] > div { animation: rise .9s cubic-bezier(.2,.8,.2,1) both; }
# # # [data-testid="stHorizontalBlock"] > div:nth-child(1) { animation-delay: .45s; }
# # # [data-testid="stHorizontalBlock"] > div:nth-child(2) { animation-delay: .65s; }

# # # /* Messages pop in */
# # # @keyframes pop { 0% { opacity: 0; transform: translateY(18px) scale(.92); } 60% { transform: translateY(-3px) scale(1.02); } 100% { opacity: 1; transform: none; } }
# # # [data-testid="stChatMessage"] { animation: pop .55s cubic-bezier(.2,.9,.3,1.2) both; }

# # # /* Chat panel: slow breathing glow on its edge */
# # # [data-testid="stVerticalBlockBorderWrapper"] { animation: breathe 6s ease-in-out infinite; }
# # # @keyframes breathe {
# # #   0%,100% { box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), 0 0 0 0 rgba(139,92,246,0), inset 0 1px 0 rgba(255,255,255,.12); }
# # #   50%     { box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), 0 0 40px 0 rgba(139,92,246,.35), inset 0 1px 0 rgba(255,255,255,.12); }
# # # }

# # # /* Send button: moving gradient + light sweep + pulse */
# # # .stButton > button[kind="primary"] {
# # #   position: relative; overflow: hidden; background-size: 220% 100%;
# # #   animation: slide 5s ease-in-out infinite alternate, pulse 2.8s ease-in-out infinite;
# # # }
# # # .stButton > button[kind="primary"]::after {
# # #   content: ""; position: absolute; top: 0; bottom: 0; width: 45%; left: -60%;
# # #   background: linear-gradient(100deg, transparent, rgba(255,255,255,.55), transparent);
# # #   transform: skewX(-20deg); animation: sweep 3.4s ease-in-out infinite;
# # # }
# # # .stButton > button[kind="primary"]:active { transform: scale(.97); }
# # # @keyframes slide { from { background-position: 0% 50%; } to { background-position: 100% 50%; } }
# # # @keyframes sweep { 0% { left: -60%; } 55%,100% { left: 130%; } }
# # # @keyframes pulse { 0%,100% { transform: scale(1); } 50% { transform: scale(1.015); } }

# # # /* Button text: always readable, never cut off */
# # # .stButton > button p { color: #fff !important; white-space: normal; overflow: visible; text-overflow: clip; line-height: 1.25; position: relative; z-index: 2; }
# # # .stButton > button[kind="primary"] p { font-weight: 700; text-shadow: 0 1px 8px rgba(60,10,90,.55); }
# # # .stButton > button[kind="primary"] {
# # #   background-image: linear-gradient(95deg, #7c3aed, #db2777 55%, #ea580c);
# # # }
# # # .stButton > button[kind="primary"]::after { background: linear-gradient(100deg, transparent, rgba(255,255,255,.28), transparent); }

# # # /* Starter buttons lift with a glow */
# # # .stButton > button:not([kind="primary"]):hover { box-shadow: 0 10px 30px -10px rgba(34,211,238,.6); }

# # # @media (prefers-reduced-motion: reduce) {
# # #   *, *::before, *::after { animation: none !important; transition: none !important; }
# # # }
# # # </style>
# # # """,
# # #     unsafe_allow_html=True,
# # # )

# # # st.markdown(
# # #     """
# # # <div class="orb o1"></div><div class="orb o2"></div><div class="orb o3"></div>

# # # """,
# # #     unsafe_allow_html=True,
# # # )

# # # # --------------------------------------------------
# # # # SESSION STATE
# # # # --------------------------------------------------

# # # if "messages" not in st.session_state:
# # #     st.session_state.messages = []

# # # if "draft" not in st.session_state:
# # #     st.session_state.draft = ""

# # # if "selected_instruction" not in st.session_state:
# # #     st.session_state.selected_instruction = ""

# # # if "last_transcribed_audio_hash" not in st.session_state:
# # #     st.session_state.last_transcribed_audio_hash = None

# # # # Initialize the Tutor database and create one persistent conversation
# # # # session for this Streamlit browser session.
# # # if "tutor_session_id" not in st.session_state:
# # #     st.session_state.tutor_session_id = tutor.initialize_tutor_session()


# # # # --------------------------------------------------
# # # # HELPERS
# # # # --------------------------------------------------


# # # def prepare_speech_text(answer):
# # #     headings = {
# # #         "english correction",
# # #         "why / more natural english",
# # #         "answer",
# # #     }

# # #     speech_lines = []

# # #     for line in answer.splitlines():
# # #         heading = line.strip().strip("#").strip("*").strip()
# # #         heading = heading.rstrip(":").strip().lower()

# # #         if heading in headings:
# # #             continue

# # #         speech_lines.append(line)

# # #     return "\n".join(speech_lines).strip()


# # # def send_message():
# # #     text = st.session_state.draft.strip()

# # #     if not text:
# # #         return

# # #     # Show the learner's exact final text in the conversation.
# # #     st.session_state.messages.append(
# # #         {
# # #             "role": "user",
# # #             "content": text,
# # #         }
# # #     )

# # #     try:
# # #         # Send the edited transcription directly to the existing Tutor pipeline.
# # #         with st.spinner("Tutor is thinking..."):
# # #             answer = tutor.main(
# # #                 user_message=text,
# # #                 session_id=st.session_state.tutor_session_id,
# # #             )

# # #         if answer:
# # #             audio_path = None

# # #             # Prepare the Tutor response for Jenny.
# # #             speech_text = prepare_speech_text(answer)

# # #             # Generate a separate audio file for this response.
# # #             if speech_text:
# # #                 try:
# # #                     audio_dir = Path("generated_audio")
# # #                     audio_dir.mkdir(parents=True, exist_ok=True)

# # #                     audio_file = audio_dir / (
# # #                         f"tutor_response_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.mp3"
# # #                     )

# # #                     audio_path = generate_speech(
# # #                         speech_text,
# # #                         output_file=audio_file,
# # #                     )

# # #                 except Exception as tts_error:
# # #                     print(f"TTS error: {tts_error}")

# # #             st.session_state.messages.append(
# # #                 {
# # #                     "role": "assistant",
# # #                     "content": answer,
# # #                     "audio_path": audio_path,
# # #                 }
# # #             )

# # #             # Clear the editor only after Tutor returns a response.
# # #             st.session_state.draft = ""

# # #         else:
# # #             st.session_state.messages.append(
# # #                 {
# # #                     "role": "assistant",
# # #                     "content": (
# # #                         "Tutor did not return a response. "
# # #                         "Your text is still in the editor so you can retry."
# # #                     ),
# # #                 }
# # #             )

# # #     except Exception as error:
# # #         st.session_state.messages.append(
# # #             {
# # #                 "role": "assistant",
# # #                 "content": f"Tutor error: {error}. Your text is still in the editor.",
# # #             }
# # #         )


# # # def use_starter(text):
# # #     st.session_state.selected_instruction = text


# # # # --------------------------------------------------
# # # # LAYOUT
# # # # --------------------------------------------------

# # # avatar_slot = st.container()
# # # right = st.container()
# # # left = st.expander("Conversation history", expanded=False)

# # # with avatar_slot:
# # #     last_reply = next(
# # #         (m for m in reversed(st.session_state.messages) if m["role"] == "assistant"),
# # #         None,
# # #     )
# # #     render_avatar(
# # #         Path(__file__).parent / "avatar.jpeg",
# # #         last_reply.get("audio_path") if last_reply else None,
# # #         prepare_speech_text(last_reply["content"]) if last_reply else "",
# # #     )

# # # # --------------------------------------------------
# # # # CONVERSATION DISPLAY
# # # # --------------------------------------------------

# # # with left:
# # #     st.subheader("Conversation")
# # #     chat_container = st.container(height=520, border=True)

# # #     with chat_container:
# # #         if not st.session_state.messages:
# # #             st.info("Nothing here yet. Record or type a message to start.")
# # #         for message in st.session_state.messages:
# # #             with st.chat_message(message["role"]):
# # #                 st.markdown(message["content"])

# # #                 # Play Jenny's voice below the Tutor's response.
# # #                 if message["role"] == "assistant" and message.get("audio_path"):
# # #                     st.audio(message["audio_path"], format="audio/mp3")

# # # # --------------------------------------------------
# # # # VOICE + MESSAGE EDITOR
# # # # --------------------------------------------------

# # # with right:
# # #     st.subheader("Voice input")

# # #     audio_data = st.audio_input(
# # #         "Tap the mic and speak",
# # #         key="voice_recording",
# # #     )

# # #     if audio_data is not None:
# # #         audio_bytes = audio_data.getvalue()

# # #         # Identify this recording to avoid transcribing it again
# # #         audio_hash = hashlib.sha256(audio_bytes).hexdigest()

# # #         if audio_hash != st.session_state.last_transcribed_audio_hash:
# # #             st.audio(audio_data)

# # #             with st.spinner("Transcribing your voice with Whisper..."):
# # #                 try:
# # #                     # Save the browser recording as a WAV file
# # #                     folder = Path("audio_recordings")
# # #                     folder.mkdir(parents=True, exist_ok=True)

# # #                     filename = datetime.now().strftime("recording_%Y%m%d_%H%M%S_%f.wav")

# # #                     audio_path = folder / filename

# # #                     audio_path.write_bytes(audio_bytes)

# # #                     # Load the existing Whisper model
# # #                     speech_model = load_speech_model()

# # #                     # Convert audio into text
# # #                     transcription = speech_model.transcribe(str(audio_path))

# # #                     # Populate the editable text box
# # #                     st.session_state.draft = transcription

# # #                     # Mark this recording as processed
# # #                     st.session_state.last_transcribed_audio_hash = audio_hash

# # #                     st.success("Transcription completed!")

# # #                 except Exception as e:
# # #                     st.error(f"Transcription failed: {e}")

# # #         else:
# # #             st.audio(audio_data)

# # #     st.subheader("Your message")

# # #     st.text_area(
# # #         "Write your message or edit your transcription here:",
# # #         key="draft",
# # #         height=140,
# # #         placeholder="Type your English message...",
# # #     )

# # #     starters = [
# # #         "Practice small talk",
# # #         "Correct my grammar",
# # #     ]

# # #     c1, c2 = st.columns(2)

# # #     for col, s in zip((c1, c2), starters):
# # #         col.button(
# # #             s,
# # #             key=f"starter_{s}",
# # #             on_click=use_starter,
# # #             args=(s,),
# # #             use_container_width=True,
# # #         )

# # #     st.button(
# # #         "Send message",
# # #         type="primary",
# # #         use_container_width=True,
# # #         on_click=send_message,
# # #     )


# # 11/12/2026
# # import streamlit as st
# # import hashlib
# # from pathlib import Path
# # from datetime import datetime

# # import tutor
# # from speech_to_text import SpeechToText
# # @st.cache_resource
# # def load_speech_model():
# #     return SpeechToText(model_name="tiny")
# # # --------------------------------------------------
# # # PAGE CONFIGURATION
# # # --------------------------------------------------

# # st.set_page_config(page_title="English Tutor", page_icon="🎓", layout="wide")

# # # --------------------------------------------------
# # # THEME (CSS)
# # # --------------------------------------------------

# # st.markdown(
# #     """
# # <style>
# # @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap');

# # :root {
# #   --ink: #0d0b24;
# #   --glass: rgba(255,255,255,.06);
# #   --edge: rgba(255,255,255,.14);
# #   --text: #f2f0ff;
# #   --muted: #a9a4d4;
# #   --violet: #8b5cf6;
# #   --pink: #f472b6;
# #   --cyan: #22d3ee;
# # }

# # html, body, .stApp, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; color: var(--text); }
# # header[data-testid="stHeader"] { background: transparent; }
# # #MainMenu, footer { visibility: hidden; }
# # .block-container { max-width: 1180px; padding-top: 2.2rem; }

# # /* Aurora backdrop: the one big moment */
# # .stApp {
# #   background:
# #     radial-gradient(60rem 40rem at 10% -10%, rgba(139,92,246,.55), transparent 60%),
# #     radial-gradient(50rem 36rem at 100% 10%, rgba(34,211,238,.28), transparent 60%),
# #     radial-gradient(46rem 34rem at 60% 110%, rgba(244,114,182,.34), transparent 60%),
# #     var(--ink);
# #   background-attachment: fixed;
# # }
# # .stApp::before {
# #   content: ""; position: fixed; inset: -20%; z-index: 0; pointer-events: none;
# #   background: conic-gradient(from 0deg at 50% 50%, rgba(139,92,246,.18), rgba(34,211,238,.12), rgba(244,114,182,.18), rgba(139,92,246,.18));
# #   filter: blur(90px); animation: drift 38s linear infinite;
# # }
# # @keyframes drift { to { transform: rotate(360deg); } }
# # .block-container { position: relative; z-index: 1; }

# # /* Hero */
# # .hero { text-align: left; margin-bottom: 1.6rem; }
# # .hero h1 {
# #   font-family: 'Fraunces', serif; font-weight: 700; font-size: clamp(2.4rem, 6vw, 4.2rem);
# #   line-height: 1.02; margin: 0; letter-spacing: -.02em;
# #   background: linear-gradient(95deg, #fff 10%, #c4b5fd 45%, #f9a8d4 80%);
# #   -webkit-background-clip: text; background-clip: text; color: transparent;
# # }
# # .hero p { color: var(--muted); font-size: 1.1rem; margin: .7rem 0 0; max-width: 34rem; }

# # /* Panel titles */
# # h3, [data-testid="stSubheader"] { font-family: 'Fraunces', serif !important; font-weight: 500 !important; color: var(--text) !important; letter-spacing: -.01em; }

# # /* Glass chat panel */
# # [data-testid="stVerticalBlockBorderWrapper"] {
# #   background: var(--glass); border: 1px solid var(--edge) !important; border-radius: 26px !important;
# #   backdrop-filter: blur(22px) saturate(140%); -webkit-backdrop-filter: blur(22px) saturate(140%);
# #   box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), inset 0 1px 0 rgba(255,255,255,.12);
# # }

# # /* Messages */
# # [data-testid="stChatMessage"] {
# #   background: linear-gradient(135deg, rgba(139,92,246,.85), rgba(244,114,182,.75));
# #   border-radius: 20px 20px 6px 20px; padding: .9rem 1.1rem; margin-left: 18%;
# #   box-shadow: 0 12px 30px -12px rgba(139,92,246,.7);
# # }
# # [data-testid="stChatMessage"]:has([data-testid*="Assistant"]) {
# #   background: var(--glass); border: 1px solid var(--edge);
# #   border-radius: 20px 20px 20px 6px; margin-left: 0; margin-right: 18%; box-shadow: none;
# # }
# # [data-testid="stChatMessage"] p { color: #fff; line-height: 1.55; }

# # /* Empty state */
# # [data-testid="stAlert"] { background: transparent; border: 1px dashed var(--edge); border-radius: 18px; color: var(--muted); }

# # /* Voice recorder */
# # [data-testid="stAudioInput"] {
# #   border-radius: 22px; padding: .35rem; background: var(--glass); border: 1px solid var(--edge);
# #   animation: halo 3.6s ease-in-out infinite;
# # }
# # @keyframes halo {
# #   0%, 100% { box-shadow: 0 0 0 0 rgba(34,211,238,.0), 0 0 28px rgba(139,92,246,.25); }
# #   50%      { box-shadow: 0 0 0 6px rgba(34,211,238,.10), 0 0 46px rgba(34,211,238,.35); }
# # }
# # [data-testid="stAudioInput"] label p, .stTextArea label p { color: var(--muted) !important; font-size: .9rem; }
# # audio { width: 100%; border-radius: 14px; }

# # /* Text area */
# # .stTextArea [data-baseweb="textarea"],
# # .stTextArea [data-baseweb="base-input"] {
# #   background: rgba(10,8,32,.72) !important; border: 1px solid var(--edge) !important;
# #   border-radius: 18px !important; overflow: hidden; transition: border-color .2s, box-shadow .2s;
# # }
# # .stTextArea [data-baseweb="textarea"]:focus-within {
# #   border-color: var(--cyan) !important; box-shadow: 0 0 0 3px rgba(34,211,238,.28), 0 0 30px rgba(34,211,238,.25) !important;
# # }
# # .stTextArea textarea {
# #   background: transparent !important; color: #fff !important; -webkit-text-fill-color: #fff;
# #   padding: 1rem !important; font-size: 1rem; line-height: 1.5; caret-color: var(--cyan);
# # }
# # .stTextArea textarea::placeholder { color: #8e89bd !important; -webkit-text-fill-color: #8e89bd; opacity: 1; }

# # /* Audio recorder: dark inner bar instead of white */
# # [data-testid="stAudioInput"] div { background-color: transparent !important; }
# # [data-testid="stAudioInput"] > div:last-child, [data-testid="stAudioInput"] [data-baseweb] {
# #   background-color: rgba(10,8,32,.72) !important; border-radius: 16px !important;
# # }
# # [data-testid="stAudioInput"] span, [data-testid="stAudioInput"] p, [data-testid="stAudioInput"] code { color: #d9d4ff !important; }
# # [data-testid="stAudioInput"] svg { fill: var(--cyan) !important; color: var(--cyan) !important; }
# # [data-testid="stAudioInput"] button { background: rgba(255,255,255,.08) !important; border-radius: 12px !important; }

# # /* Buttons */
# # .stButton > button {
# #   border-radius: 16px; border: 1px solid var(--edge); background: var(--glass); color: var(--text);
# #   font-weight: 600; padding: .7rem 1.2rem; transition: transform .15s ease, box-shadow .15s ease;
# # }
# # .stButton > button:hover { transform: translateY(-2px); border-color: var(--cyan); color: #fff; }
# # .stButton > button[kind="primary"] {
# #   border: 0; font-size: 1.05rem; padding: .9rem 1.2rem;
# #   background: linear-gradient(95deg, var(--violet), var(--pink) 60%, #fb923c);
# #   box-shadow: 0 16px 40px -12px rgba(244,114,182,.75);
# # }
# # .stButton > button[kind="primary"]:hover { box-shadow: 0 20px 50px -10px rgba(244,114,182,.95); }
# # .stButton > button:focus-visible { outline: 3px solid var(--cyan); outline-offset: 2px; }

# # /* ---------- ANIMATION ---------- */

# # /* Headline: flowing gradient */
# # .hero h1 { background-size: 250% 100%; animation: flow 7s ease-in-out infinite alternate, rise .9s cubic-bezier(.2,.8,.2,1) both; }
# # @keyframes flow { from { background-position: 0% 50%; } to { background-position: 100% 50%; } }
# # @keyframes rise { from { opacity: 0; transform: translateY(28px); filter: blur(8px); } to { opacity: 1; transform: none; filter: none; } }
# # .hero p { animation: rise .9s .2s cubic-bezier(.2,.8,.2,1) both; }

# # /* Floating glow orbs */
# # .orb { position: fixed; z-index: 0; border-radius: 50%; pointer-events: none; filter: blur(2px); opacity: .75; }
# # .o1 { width: 18rem; height: 18rem; top: 8%;  left: -5rem;  background: radial-gradient(circle at 30% 30%, rgba(167,139,250,.9), transparent 70%); animation: float1 14s ease-in-out infinite; }
# # .o2 { width: 14rem; height: 14rem; top: 50%; right: -4rem; background: radial-gradient(circle at 30% 30%, rgba(34,211,238,.8), transparent 70%);  animation: float2 17s ease-in-out infinite; }
# # .o3 { width: 11rem; height: 11rem; bottom: 4%; left: 38%;  background: radial-gradient(circle at 30% 30%, rgba(244,114,182,.8), transparent 70%); animation: float3 12s ease-in-out infinite; }
# # @keyframes float1 { 0%,100% { transform: translate(0,0) scale(1); }   50% { transform: translate(70px,90px) scale(1.15); } }
# # @keyframes float2 { 0%,100% { transform: translate(0,0) scale(1); }   50% { transform: translate(-90px,-70px) scale(1.2); } }
# # @keyframes float3 { 0%,100% { transform: translate(0,0) scale(1); }   50% { transform: translate(60px,-80px) scale(.85); } }

# # /* Equalizer wave */
# # .wave { display: flex; align-items: center; gap: 6px; height: 46px; margin-top: 1.4rem; animation: rise .9s .4s both; }
# # .wave span { width: 5px; height: 100%; border-radius: 6px; background: linear-gradient(to top, var(--violet), var(--cyan)); transform-origin: center; animation: eq 1.1s ease-in-out infinite; }
# # .wave span:nth-child(odd)  { animation-duration: 1.4s; }
# # .wave span:nth-child(3n)   { animation-duration: .9s; background: linear-gradient(to top, var(--pink), var(--violet)); }
# # .wave span:nth-child(1)  { animation-delay: -.1s; } .wave span:nth-child(2)  { animation-delay: -.5s; }
# # .wave span:nth-child(3)  { animation-delay: -.9s; } .wave span:nth-child(4)  { animation-delay: -.3s; }
# # .wave span:nth-child(5)  { animation-delay: -.7s; } .wave span:nth-child(6)  { animation-delay: -.2s; }
# # .wave span:nth-child(7)  { animation-delay: -.6s; } .wave span:nth-child(8)  { animation-delay: -.4s; }
# # .wave span:nth-child(9)  { animation-delay: -.8s; } .wave span:nth-child(10) { animation-delay: -.15s; }
# # .wave span:nth-child(11) { animation-delay: -.55s; } .wave span:nth-child(12) { animation-delay: -.95s; }
# # .wave span:nth-child(13) { animation-delay: -.35s; } .wave span:nth-child(14) { animation-delay: -.75s; }
# # @keyframes eq { 0%,100% { transform: scaleY(.15); } 50% { transform: scaleY(1); } }

# # /* Panels slide in one after the other */
# # [data-testid="stHorizontalBlock"] > div { animation: rise .9s cubic-bezier(.2,.8,.2,1) both; }
# # [data-testid="stHorizontalBlock"] > div:nth-child(1) { animation-delay: .45s; }
# # [data-testid="stHorizontalBlock"] > div:nth-child(2) { animation-delay: .65s; }

# # /* Messages pop in */
# # @keyframes pop { 0% { opacity: 0; transform: translateY(18px) scale(.92); } 60% { transform: translateY(-3px) scale(1.02); } 100% { opacity: 1; transform: none; } }
# # [data-testid="stChatMessage"] { animation: pop .55s cubic-bezier(.2,.9,.3,1.2) both; }

# # /* Chat panel: slow breathing glow on its edge */
# # [data-testid="stVerticalBlockBorderWrapper"] { animation: breathe 6s ease-in-out infinite; }
# # @keyframes breathe {
# #   0%,100% { box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), 0 0 0 0 rgba(139,92,246,0), inset 0 1px 0 rgba(255,255,255,.12); }
# #   50%     { box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), 0 0 40px 0 rgba(139,92,246,.35), inset 0 1px 0 rgba(255,255,255,.12); }
# # }

# # /* Send button: moving gradient + light sweep + pulse */
# # .stButton > button[kind="primary"] {
# #   position: relative; overflow: hidden; background-size: 220% 100%;
# #   animation: slide 5s ease-in-out infinite alternate, pulse 2.8s ease-in-out infinite;
# # }
# # .stButton > button[kind="primary"]::after {
# #   content: ""; position: absolute; top: 0; bottom: 0; width: 45%; left: -60%;
# #   background: linear-gradient(100deg, transparent, rgba(255,255,255,.55), transparent);
# #   transform: skewX(-20deg); animation: sweep 3.4s ease-in-out infinite;
# # }
# # .stButton > button[kind="primary"]:active { transform: scale(.97); }
# # @keyframes slide { from { background-position: 0% 50%; } to { background-position: 100% 50%; } }
# # @keyframes sweep { 0% { left: -60%; } 55%,100% { left: 130%; } }
# # @keyframes pulse { 0%,100% { transform: scale(1); } 50% { transform: scale(1.015); } }

# # /* Button text: always readable, never cut off */
# # .stButton > button p { color: #fff !important; white-space: normal; overflow: visible; text-overflow: clip; line-height: 1.25; position: relative; z-index: 2; }
# # .stButton > button[kind="primary"] p { font-weight: 700; text-shadow: 0 1px 8px rgba(60,10,90,.55); }
# # .stButton > button[kind="primary"] {
# #   background-image: linear-gradient(95deg, #7c3aed, #db2777 55%, #ea580c);
# # }
# # .stButton > button[kind="primary"]::after { background: linear-gradient(100deg, transparent, rgba(255,255,255,.28), transparent); }

# # /* Starter buttons lift with a glow */
# # .stButton > button:not([kind="primary"]):hover { box-shadow: 0 10px 30px -10px rgba(34,211,238,.6); }

# # @media (prefers-reduced-motion: reduce) {
# #   *, *::before, *::after { animation: none !important; transition: none !important; }
# # }
# # </style>
# # """,
# #     unsafe_allow_html=True,
# # )

# # st.markdown(
# #     """
# # <div class="orb o1"></div><div class="orb o2"></div><div class="orb o3"></div>
# # <div class="hero">
# #   <h1>Speak it. Write it.<br>Say it better.</h1>
# #   <p>Your personal English tutor. Record your voice or type a message, then refine it before you send.</p>
# #   <div class="wave" aria-hidden="true">
# #     <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
# #     <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
# #   </div>
# # </div>
# # """,
# #     unsafe_allow_html=True,
# # )

# # # --------------------------------------------------
# # # SESSION STATE
# # # --------------------------------------------------

# # if "messages" not in st.session_state:
# #     st.session_state.messages = []

# # if "draft" not in st.session_state:
# #     st.session_state.draft = ""
# # if "selected_instruction" not in st.session_state:
# #     st.session_state.selected_instruction = ""

# # if "last_transcribed_audio_hash" not in st.session_state:
# #     st.session_state.last_transcribed_audio_hash = None

# # # Initialize the Tutor database and create one persistent conversation
# # # session for this Streamlit browser session.
# # if "tutor_session_id" not in st.session_state:
# #     tutor.init_db()
# #     st.session_state.tutor_session_id = tutor.create_conversation_session()


# # def send_message():
# #     text = st.session_state.draft.strip()

# #     if not text:
# #         return

# #     # Show the learner's exact final text in the conversation.
# #     st.session_state.messages.append({
# #         "role": "user",
# #         "content": text,
# #     })

# #     try:
# #         # Send the edited transcription directly to the existing Tutor pipeline.
# #         with st.spinner("Tutor is thinking..."):
# #             answer = tutor.main(
# #                 user_message=text,
# #                 session_id=st.session_state.tutor_session_id,
# #             )

# #         if answer:
# #             st.session_state.messages.append({
# #                 "role": "assistant",
# #                 "content": answer,
# #             })
# #             # Clear the editor only after Tutor returns a response.
# #             st.session_state.draft = ""
# #         else:
# #             st.session_state.messages.append({
# #                 "role": "assistant",
# #                 "content": (
# #                     "Tutor did not return a response. "
# #                     "Your text is still in the editor so you can retry."
# #                 ),
# #             })

# #     except Exception as error:
# #         st.session_state.messages.append({
# #             "role": "assistant",
# #             "content": f"Tutor error: {error}. Your text is still in the editor.",
# #         })


# # def use_starter(text):
# #     st.session_state.selected_instruction = text


# # # --------------------------------------------------
# # # LAYOUT
# # # --------------------------------------------------

# # left, right = st.columns([1.35, 1], gap="large")

# # # --------------------------------------------------
# # # CONVERSATION DISPLAY
# # # --------------------------------------------------

# # with left:
# #     st.subheader("Conversation")
# #     chat_container = st.container(height=520, border=True)

# #     with chat_container:
# #         if not st.session_state.messages:
# #             st.info("Nothing here yet. Record or type a message to start.")
# #         for message in st.session_state.messages:
# #             with st.chat_message(message["role"]):
# #                 st.markdown(message["content"])

# # # --------------------------------------------------
# # # VOICE + MESSAGE EDITOR
# # # --------------------------------------------------

# # # with right:
# # #     st.subheader("Voice input")
# # #     audio_data = st.audio_input("Tap the mic and speak", key="voice_recording")

# # #     if audio_data is not None:
# # #         st.audio(audio_data)
# # #         st.info("Recording received. Whisper transcription will be connected in the next stage.")

# # #     st.subheader("Your message")
# # #     st.text_area(
# # #         "Write your message or edit your transcription here:",
# # #         key="draft",
# # #         height=140,
# # #         placeholder="Type your English message...",
# # #     )

# # #     starters = [
# # #         "Practice small talk",
# # #         "Correct my grammar",
# # #     ]
# # #     c1, c2 = st.columns(2)
# # #     for col, s in zip((c1, c2), starters):
# # #         col.button(s, key=f"starter_{s}", on_click=use_starter, args=(s,), use_container_width=True)

# # #     st.button(
# # #         "Send message",
# # #         type="primary",
# # #         use_container_width=True,
# # #         on_click=send_message,
# # #     )

# # # --------------------------------------------------
# # # VOICE + MESSAGE EDITOR
# # # --------------------------------------------------

# # with right:

# #     st.subheader("Voice input")

# #     audio_data = st.audio_input(
# #         "Tap the mic and speak",
# #         key="voice_recording"
# #     )

# #     if audio_data is not None:

# #         audio_bytes = audio_data.getvalue()

# #         # Identify this recording to avoid transcribing it again
# #         audio_hash = hashlib.sha256(audio_bytes).hexdigest()

# #         if audio_hash != st.session_state.last_transcribed_audio_hash:

# #             st.audio(audio_data)

# #             with st.spinner("Transcribing your voice with Whisper..."):

# #                 try:
# #                     # Save the browser recording as a WAV file
# #                     folder = Path("audio_recordings")
# #                     folder.mkdir(parents=True, exist_ok=True)

# #                     filename = datetime.now().strftime(
# #                         "recording_%Y%m%d_%H%M%S_%f.wav"
# #                     )

# #                     audio_path = folder / filename

# #                     audio_path.write_bytes(audio_bytes)

# #                     # Load the existing Whisper model
# #                     speech_model = load_speech_model()

# #                     # Convert audio into text
# #                     transcription = speech_model.transcribe(
# #                         str(audio_path)
# #                     )

# #                     # Populate the editable text box
# #                     st.session_state.draft = transcription

# #                     # Mark this recording as processed
# #                     st.session_state.last_transcribed_audio_hash = audio_hash

# #                     st.success("Transcription completed!")

# #                 except Exception as e:
# #                     st.error(f"Transcription failed: {e}")

# #         else:
# #             st.audio(audio_data)

# #     st.subheader("Your message")

# #     st.text_area(
# #         "Write your message or edit your transcription here:",
# #         key="draft",
# #         height=140,
# #         placeholder="Type your English message...",
# #     )

# #     starters = [
# #         "Practice small talk",
# #         "Correct my grammar",
# #     ]

# #     c1, c2 = st.columns(2)

# #     for col, s in zip((c1, c2), starters):
# #         col.button(
# #             s,
# #             key=f"starter_{s}",
# #             on_click=use_starter,
# #             args=(s,),
# #             use_container_width=True
# #         )

# #     st.button(
# #         "Send message",
# #         type="primary",
# #         use_container_width=True,
# #         on_click=send_message,
# #     )


# # import streamlit as st
# # import hashlib
# # from pathlib import Path
# # from datetime import datetime

# # import tutor
# # from speech_to_text import SpeechToText
# # from tts import generate_speech


# # @st.cache_resource
# # def load_speech_model():
# #     return SpeechToText(model_name="tiny")


# # # --------------------------------------------------
# # # PAGE CONFIGURATION
# # # --------------------------------------------------

# # st.set_page_config(page_title="English Tutor", page_icon="🎓", layout="wide")


# # # --------------------------------------------------
# # # THEME (CSS)
# # # --------------------------------------------------

# # st.markdown(
# #     """
# # <style>
# # @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap');

# # :root {
# #   --ink: #0d0b24;
# #   --glass: rgba(255,255,255,.06);
# #   --edge: rgba(255,255,255,.14);
# #   --text: #f2f0ff;
# #   --muted: #a9a4d4;
# #   --violet: #8b5cf6;
# #   --pink: #f472b6;
# #   --cyan: #22d3ee;
# # }

# # html, body, .stApp, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; color: var(--text); }
# # header[data-testid="stHeader"] { background: transparent; }
# # #MainMenu, footer { visibility: hidden; }
# # .block-container { max-width: 1180px; padding-top: 2.2rem; }

# # /* Aurora backdrop */
# # .stApp {
# #   background:
# #     radial-gradient(60rem 40rem at 10% -10%, rgba(139,92,246,.55), transparent 60%),
# #     radial-gradient(50rem 36rem at 100% 10%, rgba(34,211,238,.28), transparent 60%),
# #     radial-gradient(46rem 34rem at 60% 110%, rgba(244,114,182,.34), transparent 60%),
# #     var(--ink);
# #   background-attachment: fixed;
# # }
# # .stApp::before {
# #   content: ""; position: fixed; inset: -20%; z-index: 0; pointer-events: none;
# #   background: conic-gradient(from 0deg at 50% 50%, rgba(139,92,246,.18), rgba(34,211,238,.12), rgba(244,114,182,.18), rgba(139,92,246,.18));
# #   filter: blur(90px); animation: drift 38s linear infinite;
# # }
# # @keyframes drift { to { transform: rotate(360deg); } }
# # .block-container { position: relative; z-index: 1; }

# # /* Hero */
# # .hero { text-align: left; margin-bottom: 1.6rem; }
# # .hero h1 {
# #   font-family: 'Fraunces', serif; font-weight: 700; font-size: clamp(2.4rem, 6vw, 4.2rem);
# #   line-height: 1.02; margin: 0; letter-spacing: -.02em;
# #   background: linear-gradient(95deg, #fff 10%, #c4b5fd 45%, #f9a8d4 80%);
# #   -webkit-background-clip: text; background-clip: text; color: transparent;
# # }
# # .hero p { color: var(--muted); font-size: 1.1rem; margin: .7rem 0 0; max-width: 34rem; }

# # /* Panel titles */
# # h3, [data-testid="stSubheader"] { font-family: 'Fraunces', serif !important; font-weight: 500 !important; color: var(--text) !important; letter-spacing: -.01em; }

# # /* Glass chat panel */
# # [data-testid="stVerticalBlockBorderWrapper"] {
# #   background: var(--glass); border: 1px solid var(--edge) !important; border-radius: 26px !important;
# #   backdrop-filter: blur(22px) saturate(140%); -webkit-backdrop-filter: blur(22px) saturate(140%);
# #   box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), inset 0 1px 0 rgba(255,255,255,.12);
# # }

# # /* Messages */
# # [data-testid="stChatMessage"] {
# #   background: linear-gradient(135deg, rgba(139,92,246,.85), rgba(244,114,182,.75));
# #   border-radius: 20px 20px 6px 20px; padding: .9rem 1.1rem; margin-left: 18%;
# #   box-shadow: 0 12px 30px -12px rgba(139,92,246,.7);
# # }
# # [data-testid="stChatMessage"]:has([data-testid*="Assistant"]) {
# #   background: var(--glass); border: 1px solid var(--edge);
# #   border-radius: 20px 20px 20px 6px; margin-left: 0; margin-right: 18%; box-shadow: none;
# # }
# # [data-testid="stChatMessage"] p { color: #fff; line-height: 1.55; }

# # /* Empty state */
# # [data-testid="stAlert"] { background: transparent; border: 1px dashed var(--edge); border-radius: 18px; color: var(--muted); }

# # /* Voice recorder */
# # [data-testid="stAudioInput"] {
# #   border-radius: 22px; padding: .35rem; background: var(--glass); border: 1px solid var(--edge);
# #   animation: halo 3.6s ease-in-out infinite;
# # }
# # @keyframes halo {
# #   0%, 100% { box-shadow: 0 0 0 0 rgba(34,211,238,.0), 0 0 28px rgba(139,92,246,.25); }
# #   50%      { box-shadow: 0 0 0 6px rgba(34,211,238,.10), 0 0 46px rgba(34,211,238,.35); }
# # }
# # [data-testid="stAudioInput"] label p, .stTextArea label p { color: var(--muted) !important; font-size: .9rem; }
# # audio { width: 100%; border-radius: 14px; }

# # /* Text area */
# # .stTextArea [data-baseweb="textarea"],
# # .stTextArea [data-baseweb="base-input"] {
# #   background: rgba(10,8,32,.72) !important; border: 1px solid var(--edge) !important;
# #   border-radius: 18px !important; overflow: hidden; transition: border-color .2s, box-shadow .2s;
# # }
# # .stTextArea [data-baseweb="textarea"]:focus-within {
# #   border-color: var(--cyan) !important; box-shadow: 0 0 0 3px rgba(34,211,238,.28), 0 0 30px rgba(34,211,238,.25) !important;
# # }
# # .stTextArea textarea {
# #   background: transparent !important; color: #fff !important; -webkit-text-fill-color: #fff;
# #   padding: 1rem !important; font-size: 1rem; line-height: 1.5; caret-color: var(--cyan);
# # }
# # .stTextArea textarea::placeholder { color: #8e89bd !important; -webkit-text-fill-color: #8e89bd; opacity: 1; }

# # /* Audio recorder: dark inner bar */
# # [data-testid="stAudioInput"] div { background-color: transparent !important; }
# # [data-testid="stAudioInput"] > div:last-child, [data-testid="stAudioInput"] [data-baseweb] {
# #   background-color: rgba(10,8,32,.72) !important; border-radius: 16px !important;
# # }
# # [data-testid="stAudioInput"] span, [data-testid="stAudioInput"] p, [data-testid="stAudioInput"] code { color: #d9d4ff !important; }
# # [data-testid="stAudioInput"] svg { fill: var(--cyan) !important; color: var(--cyan) !important; }
# # [data-testid="stAudioInput"] button { background: rgba(255,255,255,.08) !important; border-radius: 12px !important; }

# # /* Buttons */
# # .stButton > button {
# #   border-radius: 16px; border: 1px solid var(--edge); background: var(--glass); color: var(--text);
# #   font-weight: 600; padding: .7rem 1.2rem; transition: transform .15s ease, box-shadow .15s ease;
# # }
# # .stButton > button:hover { transform: translateY(-2px); border-color: var(--cyan); color: #fff; }
# # .stButton > button[kind="primary"] {
# #   border: 0; font-size: 1.05rem; padding: .9rem 1.2rem;
# #   background: linear-gradient(95deg, var(--violet), var(--pink) 60%, #fb923c);
# #   box-shadow: 0 16px 40px -12px rgba(244,114,182,.75);
# # }
# # .stButton > button[kind="primary"]:hover { box-shadow: 0 20px 50px -10px rgba(244,114,182,.95); }
# # .stButton > button:focus-visible { outline: 3px solid var(--cyan); outline-offset: 2px; }

# # /* Animations */
# # .hero h1 { background-size: 250% 100%; animation: flow 7s ease-in-out infinite alternate, rise .9s cubic-bezier(.2,.8,.2,1) both; }
# # @keyframes flow { from { background-position: 0% 50%; } to { background-position: 100% 50%; } }
# # @keyframes rise { from { opacity: 0; transform: translateY(28px); filter: blur(8px); } to { opacity: 1; transform: none; filter: none; } }
# # .hero p { animation: rise .9s .2s cubic-bezier(.2,.8,.2,1) both; }
# # .orb { position: fixed; z-index: 0; border-radius: 50%; pointer-events: none; filter: blur(2px); opacity: .75; }
# # .o1 { width: 18rem; height: 18rem; top: 8%; left: -5rem; background: radial-gradient(circle at 30% 30%, rgba(167,139,250,.9), transparent 70%); animation: float1 14s ease-in-out infinite; }
# # .o2 { width: 14rem; height: 14rem; top: 50%; right: -4rem; background: radial-gradient(circle at 30% 30%, rgba(34,211,238,.8), transparent 70%); animation: float2 17s ease-in-out infinite; }
# # .o3 { width: 11rem; height: 11rem; bottom: 4%; left: 38%; background: radial-gradient(circle at 30% 30%, rgba(244,114,182,.8), transparent 70%); animation: float3 12s ease-in-out infinite; }
# # @keyframes float1 { 0%,100% { transform: translate(0,0) scale(1); } 50% { transform: translate(70px,90px) scale(1.15); } }
# # @keyframes float2 { 0%,100% { transform: translate(0,0) scale(1); } 50% { transform: translate(-90px,-70px) scale(1.2); } }
# # @keyframes float3 { 0%,100% { transform: translate(0,0) scale(1); } 50% { transform: translate(60px,-80px) scale(.85); } }
# # .wave { display: flex; align-items: center; gap: 6px; height: 46px; margin-top: 1.4rem; animation: rise .9s .4s both; }
# # .wave span { width: 5px; height: 100%; border-radius: 6px; background: linear-gradient(to top, var(--violet), var(--cyan)); transform-origin: center; animation: eq 1.1s ease-in-out infinite; }
# # .wave span:nth-child(odd) { animation-duration: 1.4s; }
# # .wave span:nth-child(3n) { animation-duration: .9s; background: linear-gradient(to top, var(--pink), var(--violet)); }
# # .wave span:nth-child(1) { animation-delay: -.1s; } .wave span:nth-child(2) { animation-delay: -.5s; }
# # .wave span:nth-child(3) { animation-delay: -.9s; } .wave span:nth-child(4) { animation-delay: -.3s; }
# # .wave span:nth-child(5) { animation-delay: -.7s; } .wave span:nth-child(6) { animation-delay: -.2s; }
# # .wave span:nth-child(7) { animation-delay: -.6s; } .wave span:nth-child(8) { animation-delay: -.4s; }
# # .wave span:nth-child(9) { animation-delay: -.8s; } .wave span:nth-child(10) { animation-delay: -.15s; }
# # .wave span:nth-child(11) { animation-delay: -.55s; } .wave span:nth-child(12) { animation-delay: -.95s; }
# # .wave span:nth-child(13) { animation-delay: -.35s; } .wave span:nth-child(14) { animation-delay: -.75s; }
# # @keyframes eq { 0%,100% { transform: scaleY(.15); } 50% { transform: scaleY(1); } }
# # [data-testid="stHorizontalBlock"] > div { animation: rise .9s cubic-bezier(.2,.8,.2,1) both; }
# # [data-testid="stHorizontalBlock"] > div:nth-child(1) { animation-delay: .45s; }
# # [data-testid="stHorizontalBlock"] > div:nth-child(2) { animation-delay: .65s; }
# # @keyframes pop { 0% { opacity: 0; transform: translateY(18px) scale(.92); } 60% { transform: translateY(-3px) scale(1.02); } 100% { opacity: 1; transform: none; } }
# # [data-testid="stChatMessage"] { animation: pop .55s cubic-bezier(.2,.9,.3,1.2) both; }
# # [data-testid="stVerticalBlockBorderWrapper"] { animation: breathe 6s ease-in-out infinite; }
# # @keyframes breathe {
# #   0%,100% { box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), 0 0 0 0 rgba(139,92,246,0), inset 0 1px 0 rgba(255,255,255,.12); }
# #   50% { box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), 0 0 40px 0 rgba(139,92,246,.35), inset 0 1px 0 rgba(255,255,255,.12); }
# # }
# # .stButton > button[kind="primary"] {
# #   position: relative; overflow: hidden; background-size: 220% 100%;
# #   animation: slide 5s ease-in-out infinite alternate, pulse 2.8s ease-in-out infinite;
# # }
# # .stButton > button[kind="primary"]::after {
# #   content: ""; position: absolute; top: 0; bottom: 0; width: 45%; left: -60%;
# #   background: linear-gradient(100deg, transparent, rgba(255,255,255,.55), transparent);
# #   transform: skewX(-20deg); animation: sweep 3.4s ease-in-out infinite;
# # }
# # .stButton > button[kind="primary"]:active { transform: scale(.97); }
# # @keyframes slide { from { background-position: 0% 50%; } to { background-position: 100% 50%; } }
# # @keyframes sweep { 0% { left: -60%; } 55%,100% { left: 130%; } }
# # @keyframes pulse { 0%,100% { transform: scale(1); } 50% { transform: scale(1.015); } }
# # .stButton > button p { color: #fff !important; white-space: normal; overflow: visible; text-overflow: clip; line-height: 1.25; position: relative; z-index: 2; }
# # .stButton > button[kind="primary"] p { font-weight: 700; text-shadow: 0 1px 8px rgba(60,10,90,.55); }
# # .stButton > button[kind="primary"] { background-image: linear-gradient(95deg, #7c3aed, #db2777 55%, #ea580c); }
# # .stButton > button[kind="primary"]::after { background: linear-gradient(100deg, transparent, rgba(255,255,255,.28), transparent); }
# # .stButton > button:not([kind="primary"]):hover { box-shadow: 0 10px 30px -10px rgba(34,211,238,.6); }
# # @media (prefers-reduced-motion: reduce) {
# #   *, *::before, *::after { animation: none !important; transition: none !important; }
# # }
# # </style>
# # """,
# #     unsafe_allow_html=True,
# # )

# # st.markdown(
# #     """
# # <div class="orb o1"></div><div class="orb o2"></div><div class="orb o3"></div>
# # <div class="hero">
# #   <h1>Speak it. Write it.<br>Say it better.</h1>
# #   <p>Your personal English tutor. Record your voice or type a message, then refine it before you send.</p>
# #   <div class="wave" aria-hidden="true">
# #     <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
# #     <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
# #   </div>
# # </div>
# # """,
# #     unsafe_allow_html=True,
# # )


# # # --------------------------------------------------
# # # SESSION STATE
# # # --------------------------------------------------

# # if "messages" not in st.session_state:
# #     st.session_state.messages = []

# # if "draft" not in st.session_state:
# #     st.session_state.draft = ""

# # if "selected_instruction" not in st.session_state:
# #     st.session_state.selected_instruction = ""

# # if "last_transcribed_audio_hash" not in st.session_state:
# #     st.session_state.last_transcribed_audio_hash = None

# # if "tutor_session_id" not in st.session_state:
# #     tutor.init_db()
# #     st.session_state.tutor_session_id = tutor.create_conversation_session()


# # def prepare_speech_text(answer):
# #     """
# #     Remove standalone section headings before sending the tutor's answer to TTS.
# #     Keep the actual correction, explanation, and answer content.
# #     """
# #     if not isinstance(answer, str):
# #         answer = str(answer)

# #     headings_to_skip = {
# #         "english correction",
# #         "why / more natural english",
# #         "answer",
# #     }

# #     cleaned_lines = []
# #     for line in answer.splitlines():
# #         if line.strip().rstrip(":").strip().lower() in headings_to_skip:
# #             continue
# #         cleaned_lines.append(line)

# #     return "\n".join(cleaned_lines).strip()


# # def send_message():
# #     text = st.session_state.draft.strip()

# #     if not text:
# #         return

# #     # Show the learner's exact final text in the conversation.
# #     st.session_state.messages.append({
# #         "role": "user",
# #         "content": text,
# #     })

# #     try:
# #         # Send the edited transcription or typed text through the existing Tutor pipeline.
# #         with st.spinner("Tutor is thinking..."):
# #             answer = tutor.main(
# #                 user_message=text,
# #                 session_id=st.session_state.tutor_session_id,
# #             )

# #         if answer:
# #             assistant_message = {
# #                 "role": "assistant",
# #                 "content": answer,
# #                 "audio_path": None,
# #                 "tts_error": None,
# #             }

# #             # Generate spoken audio without allowing a TTS failure to
# #             # discard the tutor's written answer.
# #             speech_text = prepare_speech_text(answer)

# #             if speech_text:
# #                 try:
# #                     with st.spinner("Your tutor is preparing her voice..."):
# #                         audio_path = generate_speech(speech_text)

# #                     if audio_path:
# #                         assistant_message["audio_path"] = str(audio_path)
# #                     else:
# #                         assistant_message["tts_error"] = (
# #                             "The tutor replied, but the speech engine did not return an audio file."
# #                         )

# #                 except Exception as tts_error:
# #                     assistant_message["tts_error"] = (
# #                         f"The tutor replied in text, but speech generation failed: {tts_error}"
# #                     )

# #             st.session_state.messages.append(assistant_message)

# #             # Clear the editor only after Tutor returns a response.
# #             st.session_state.draft = ""

# #         else:
# #             st.session_state.messages.append({
# #                 "role": "assistant",
# #                 "content": (
# #                     "Tutor did not return a response. "
# #                     "Your text is still in the editor so you can retry."
# #                 ),
# #                 "audio_path": None,
# #             })

# #     except Exception as error:
# #         st.session_state.messages.append({
# #             "role": "assistant",
# #             "content": f"Tutor error: {error}. Your text is still in the editor.",
# #             "audio_path": None,
# #         })


# # def use_starter(text):
# #     st.session_state.selected_instruction = text
# #     st.session_state.draft = text


# # # --------------------------------------------------
# # # LAYOUT
# # # --------------------------------------------------

# # left, right = st.columns([1.35, 1], gap="large")


# # # --------------------------------------------------
# # # CONVERSATION DISPLAY
# # # --------------------------------------------------

# # with left:
# #     st.subheader("Conversation")
# #     chat_container = st.container(height=520, border=True)

# #     with chat_container:
# #         if not st.session_state.messages:
# #             st.info("Nothing here yet. Record or type a message to start.")

# #         for message in st.session_state.messages:
# #             with st.chat_message(message["role"]):
# #                 st.markdown(message["content"])

# #                 # Display audio directly beneath the tutor's written response.
# #                 audio_path = message.get("audio_path")
# #                 if message["role"] == "assistant" and audio_path:
# #                     try:
# #                         audio_file = Path(audio_path)
# #                         if audio_file.is_file():
# #                             st.audio(str(audio_file), format="audio/mp3")
# #                         else:
# #                             st.warning(
# #                                 "The tutor's audio file is no longer available. "
# #                                 "The written response is still here."
# #                             )
# #                     except Exception as audio_error:
# #                         st.warning(f"Could not load the tutor's audio: {audio_error}")

# #                 tts_error = message.get("tts_error")
# #                 if message["role"] == "assistant" and tts_error:
# #                     st.caption(tts_error)


# # # --------------------------------------------------
# # # VOICE + MESSAGE EDITOR
# # # --------------------------------------------------

# # with right:
# #     st.subheader("Voice input")

# #     audio_data = st.audio_input(
# #         "Tap the mic and speak",
# #         key="voice_recording"
# #     )

# #     if audio_data is not None:
# #         audio_bytes = audio_data.getvalue()

# #         # Identify this recording to avoid transcribing it again.
# #         audio_hash = hashlib.sha256(audio_bytes).hexdigest()

# #         if audio_hash != st.session_state.last_transcribed_audio_hash:
# #             st.audio(audio_data)

# #             with st.spinner("Transcribing your voice with Whisper..."):
# #                 try:
# #                     folder = Path("audio_recordings")
# #                     folder.mkdir(parents=True, exist_ok=True)

# #                     filename = datetime.now().strftime(
# #                         "recording_%Y%m%d_%H%M%S_%f.wav"
# #                     )

# #                     audio_path = folder / filename
# #                     audio_path.write_bytes(audio_bytes)

# #                     speech_model = load_speech_model()
# #                     transcription = speech_model.transcribe(str(audio_path))

# #                     # Populate the editable text box.
# #                     st.session_state.draft = transcription

# #                     # Mark this recording as processed.
# #                     st.session_state.last_transcribed_audio_hash = audio_hash

# #                     st.success("Transcription completed!")

# #                 except Exception as error:
# #                     st.error(f"Transcription failed: {error}")

# #         else:
# #             st.audio(audio_data)

# #     st.subheader("Your message")

# #     st.text_area(
# #         "Write your message or edit your transcription here:",
# #         key="draft",
# #         height=140,
# #         placeholder="Type your English message...",
# #     )

# #     starters = [
# #         "Practice small talk",
# #         "Correct my grammar",
# #     ]

# #     c1, c2 = st.columns(2)

# #     for col, starter in zip((c1, c2), starters):
# #         col.button(
# #             starter,
# #             key=f"starter_{starter}",
# #             on_click=use_starter,
# #             args=(starter,),
# #             use_container_width=True
# #         )

# #     st.button(
# #         "Send message",
# #         type="primary",
# #         use_container_width=True,
# #         on_click=send_message,
# #     )


# # 12/12/2026
# # import difflib
# # import hashlib
# # import html
# # import re
# # from datetime import datetime
# # from pathlib import Path

# # import streamlit as st

# # import tutor
# # from avatar import render_avatar
# # from speech_to_text import SpeechToText
# # from tts import generate_speech

# # AVATAR_PATH = Path(__file__).parent / "tutor_avatar.png"


# # @st.cache_resource
# # def load_speech_model():
# #     return SpeechToText(model_name="tiny")


# # # --------------------------------------------------
# # # PAGE + THEME
# # # --------------------------------------------------

# # st.set_page_config(page_title="English Tutor", page_icon="🎓", layout="wide")

# # st.markdown(
# #     """
# # <style>
# # @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
# # :root { --cyan:#22d3ee; --pink:#f472b6; --card:#1a1a2e; --edge:rgba(255,255,255,.08); --muted:#9c9cba; }

# # html, body, .stApp, [class*="css"] { font-family:'Inter',system-ui,sans-serif; color:#f2f0ff; }
# # .stApp { background: radial-gradient(60rem 34rem at 50% 28%, rgba(34,211,238,.07), transparent 65%), #080818; }
# # header[data-testid="stHeader"] { background:transparent; }
# # #MainMenu, footer { visibility:hidden; }
# # .block-container { max-width:1180px; padding-top:2.4rem; padding-bottom:4rem; }

# # /* HUD cards */
# # .hud-card { background:var(--card); border:1px solid var(--edge); border-radius:16px; padding:15px 20px; margin-bottom:14px; }
# # .hud-label { font-size:12.5px; color:var(--muted); letter-spacing:.03em; text-transform:uppercase; margin-bottom:6px; }
# # .hud-value { font-size:16px; font-weight:500; line-height:1.4; }
# # .hud-value .old { color:var(--pink); font-weight:600; }
# # .hud-value .new { color:var(--cyan); font-weight:600; }
# # .hud-muted { color:var(--muted); }
# # .hud-score .num { font-size:40px; font-weight:600; color:var(--cyan); line-height:1.1; }
# # .hud-score .sub { font-size:14px; margin:2px 0 12px; }
# # .hud-bar { height:8px; border-radius:99px; background:rgba(255,255,255,.1); overflow:hidden; }
# # .hud-bar > div { height:100%; border-radius:99px; background:linear-gradient(90deg,#22d3ee,#38bdf8); }
# # .caption { text-align:center; font-size:20px; line-height:1.45; min-height:3rem; padding:0 1rem; margin-top:-.6rem; }


# # /* Bottom bar */
# # .st-key-hudbar {
# #     max-width: 760px;
# #     margin: 1.2rem auto 0;
# # }

# # /* Text input: all internal layers */
# # .st-key-hudbar [data-testid="stTextInput"],
# # .st-key-hudbar [data-baseweb="input"],
# # .st-key-hudbar [data-baseweb="base-input"],
# # .st-key-hudbar [data-baseweb="input"] > div {
# #     background-color: #0b1625 !important;
# #     border: 1px solid rgba(34, 211, 238, .35) !important;
# #     border-radius: 16px !important;
# #     box-shadow: none !important;
# # }

# # /* Actual typed text */
# # .st-key-hudbar input,
# # .st-key-hudbar input[type="text"] {
# #     background-color: #0b1625 !important;
# #     color: #e6faff !important;
# #     -webkit-text-fill-color: #e6faff !important;
# #     caret-color: #22d3ee !important;
# #     padding: .95rem 1rem !important;
# #     border: none !important;
# # }

# # /* Placeholder */
# # .st-key-hudbar input::placeholder {
# #     color: #829bad !important;
# #     -webkit-text-fill-color: #829bad !important;
# #     opacity: 1 !important;
# # }

# # /* Focus */
# # .st-key-hudbar [data-baseweb="input"]:focus-within,
# # .st-key-hudbar [data-baseweb="base-input"]:focus-within {
# #     border-color: #22d3ee !important;
# #     box-shadow: 0 0 0 3px rgba(34, 211, 238, .18) !important;
# # }

# # /* Text input label */
# # .st-key-hudbar label {
# #     color: #d9f7ff !important;
# # }

# # /* Voice recorder */
# # [data-testid="stAudioInput"] {
# #     background: transparent !important;
# #     border: 0 !important;
# #     padding: 0 !important;
# # }

# # [data-testid="stAudioInput"] > div {
# #     background: #0c1f2b !important;
# #     border: 1px solid rgba(34, 211, 238, .45) !important;
# #     border-radius: 999px !important;
# # }

# # [data-testid="stAudioInput"] button {
# #     background: #22d3ee !important;
# #     border-radius: 50% !important;
# # }

# # [data-testid="stAudioInput"] span,
# # [data-testid="stAudioInput"] p {
# #     color: #bdefff !important;
# # }

# # /* Buttons */
# # .stButton > button {
# #     border-radius: 16px;
# #     border: 1px solid rgba(255,255,255,.08);
# #     background: rgba(255,255,255,.05);
# #     color: #f2f0ff !important;
# #     font-weight: 600;
# # }

# # .stButton > button:hover {
# #     border-color: #22d3ee !important;
# #     color: #fff !important;
# # }

# # .stButton > button[kind="primary"] {
# #     border: 0;
# #     padding: .85rem 1rem;
# #     background: linear-gradient(95deg,#7c3aed,#db2777) !important;
# #     box-shadow: 0 12px 30px -12px rgba(219,39,119,.8);
# # }

# # .stButton > button p {
# #     color: #fff !important;
# #     font-weight: 600;
# # }
# # /* Voice recorder, compact cyan pill */
# # [data-testid="stAudioInput"] { background:transparent; border:0; padding:0; }
# # [data-testid="stAudioInput"] > div { background:#0c1f2b !important; border:1px solid rgba(34,211,238,.45) !important; border-radius:999px !important; }
# # [data-testid="stAudioInput"] button { background:var(--cyan) !important; border-radius:50% !important; }
# # [data-testid="stAudioInput"] button svg { fill:#04202a !important; color:#04202a !important; }
# # [data-testid="stAudioInput"] span, [data-testid="stAudioInput"] p { color:#bdefff !important; }

# # /* Buttons */
# # .stButton > button { border-radius:16px; border:1px solid var(--edge); background:rgba(255,255,255,.05); color:#f2f0ff; font-weight:600; }
# # .stButton > button:hover { border-color:var(--cyan); color:#fff; }
# # .stButton > button[kind="primary"] { border:0; padding:.85rem 1rem; background:linear-gradient(95deg,#7c3aed,#db2777); box-shadow:0 12px 30px -12px rgba(219,39,119,.8); }
# # .stButton > button p { color:#fff !important; font-weight:600; }
# # .chips { max-width:760px; margin:.6rem auto 0; }

# # [data-testid="stExpander"] { background:var(--card); border:1px solid var(--edge); border-radius:16px; margin-top:2rem; }
# # [data-testid="stChatMessage"] { background:rgba(255,255,255,.04); border-radius:14px; }
# # </style>
# # """,
# #     unsafe_allow_html=True,
# # )


# # # --------------------------------------------------
# # # SESSION STATE
# # # --------------------------------------------------

# # if "messages" not in st.session_state:
# #     st.session_state.messages = []

# # if "draft" not in st.session_state:
# #     st.session_state.draft = ""

# # if "selected_instruction" not in st.session_state:
# #     st.session_state.selected_instruction = ""

# # if "last_transcribed_audio_hash" not in st.session_state:
# #     st.session_state.last_transcribed_audio_hash = None

# # # Pronunciation score (0-100). Nothing computes it yet; set it from your own scorer.
# # if "pron_score" not in st.session_state:
# #     st.session_state.pron_score = None

# # if "tutor_session_id" not in st.session_state:
# #     tutor.init_db()
# #     st.session_state.tutor_session_id = tutor.create_conversation_session()


# # # --------------------------------------------------
# # # LOGIC (unchanged)
# # # --------------------------------------------------

# # def prepare_speech_text(answer):
# #     """
# #     Remove standalone section headings before sending the tutor's answer to TTS.
# #     Keep the actual correction, explanation, and answer content.
# #     """
# #     if not isinstance(answer, str):
# #         answer = str(answer)

# #     headings_to_skip = {
# #         "english correction",
# #         "why / more natural english",
# #         "answer",
# #     }

# #     cleaned_lines = []
# #     for line in answer.splitlines():
# #         if line.strip().rstrip(":").strip().lower() in headings_to_skip:
# #             continue
# #         cleaned_lines.append(line)

# #     return "\n".join(cleaned_lines).strip()


# # def send_message():
# #     text = st.session_state.draft.strip()

# #     if not text:
# #         return

# #     st.session_state.messages.append({
# #         "role": "user",
# #         "content": text,
# #     })

# #     try:
# #         with st.spinner("Tutor is thinking..."):
# #             answer = tutor.main(
# #                 user_message=text,
# #                 session_id=st.session_state.tutor_session_id,
# #             )

# #         if answer:
# #             assistant_message = {
# #                 "role": "assistant",
# #                 "content": answer,
# #                 "audio_path": None,
# #                 "tts_error": None,
# #                 "user_text": text,  # used by the Correction card
# #             }

# #             speech_text = prepare_speech_text(answer)

# #             if speech_text:
# #                 try:
# #                     # with st.spinner("Your tutor is preparing her voice..."):
# #                     #     audio_path = generate_speech(speech_text)
# #                     with st.spinner("JARVIS is preparing his voice..."):

# #                         audio_folder = Path(__file__).parent / "generated_audio"
# #                         audio_folder.mkdir(parents=True, exist_ok=True)

# #                         audio_filename = (
# #                              f"tutor_response_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.wav"
# #                         )

# #                         audio_path = generate_speech(
# #                             speech_text,
# #                             output_file=str(audio_folder / audio_filename)
# #                         )
# #                         if audio_path:
# #                             assistant_message["audio_path"] = str(audio_path)
# #                         else:
# #                             assistant_message["tts_error"] = (
# #                                 "The tutor replied, but the speech engine did not return an audio file."
# #                             )

# #                 except Exception as tts_error:
# #                     assistant_message["tts_error"] = (
# #                         f"The tutor replied in text, but speech generation failed: {tts_error}"
# #                     )

# #             st.session_state.messages.append(assistant_message)
# #             st.session_state.draft = ""

# #         else:
# #             st.session_state.messages.append({
# #                 "role": "assistant",
# #                 "content": (
# #                     "Tutor did not return a response. "
# #                     "Your text is still in the editor so you can retry."
# #                 ),
# #                 "audio_path": None,
# #             })

# #     except Exception as error:
# #         st.session_state.messages.append({
# #             "role": "assistant",
# #             "content": f"Tutor error: {error}. Your text is still in the editor.",
# #             "audio_path": None,
# #         })


# # def use_starter(text):
# #     st.session_state.selected_instruction = text
# #     st.session_state.draft = text


# # # --------------------------------------------------
# # # HUD HELPERS: turn the tutor's reply into card content
# # # --------------------------------------------------

# # _SECTIONS = {
# #     "english correction": "correction",
# #     "correction": "correction",
# #     "why / more natural english": "why",
# #     "answer": "answer",
# #     "new word": "new_word",
# #     "vocabulary": "new_word",
# # }


# # def parse_answer(answer):
# #     """Split the tutor's reply into its headed sections."""
# #     sections, current = {}, None
# #     for line in str(answer).splitlines():
# #         key = re.sub(r"[*#_`]", "", line).strip().rstrip(":").strip().lower()
# #         if key in _SECTIONS:
# #             current = _SECTIONS[key]
# #             sections.setdefault(current, [])
# #         elif current:
# #             sections[current].append(line)
# #     return {k: "\n".join(v).strip() for k, v in sections.items()}


# # def plain(text):
# #     return re.sub(r"\s+", " ", re.sub(r"[*#_`>]", "", text or "")).strip()


# # def short(text, limit=170):
# #     text = plain(text)
# #     return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "…"


# # def correction_html(user_text, correction):
# #     """'I go → I went' style card: old words in pink, new words in cyan."""
# #     esc = html.escape
# #     if not correction:
# #         return '<span class="hud-muted">Corrections will appear here.</span>'

# #     fixed = plain(correction)
# #     if user_text and "\n" not in correction.strip() and len(fixed.split()) <= 30:
# #         a, b = user_text.split(), fixed.split()
# #         norm = lambda w: re.sub(r"\W+", "", w.lower())
# #         sm = difflib.SequenceMatcher(None, [norm(w) for w in a], [norm(w) for w in b])
# #         old, new, changed = [], [], False
# #         for op, i1, i2, j1, j2 in sm.get_opcodes():
# #             if op == "equal":
# #                 old += [esc(w) for w in a[i1:i2]]
# #                 new += [esc(w) for w in b[j1:j2]]
# #             else:
# #                 changed = True
# #                 old += [f'<span class="old">{esc(w)}</span>' for w in a[i1:i2]]
# #                 new += [f'<span class="new">{esc(w)}</span>' for w in b[j1:j2]]
# #         if not changed:
# #             return "Nice, no corrections needed."
# #         return f'{" ".join(old)} → {" ".join(new)}'

# #     return esc(short(correction, 140))


# # def card(label, body, extra_class=""):
# #     return (
# #         f'<div class="hud-card {extra_class}"><div class="hud-label">{label}</div>{body}</div>'
# #     )


# # # --------------------------------------------------
# # # LATEST TUTOR REPLY → HUD DATA
# # # --------------------------------------------------

# # last = next((m for m in reversed(st.session_state.messages) if m["role"] == "assistant"), None)
# # parsed = parse_answer(last["content"]) if last else {}

# # if last:
# #     caption = short(parsed.get("answer") or last["content"])
# # else:
# #     caption = "Hi! Tap the mic or type a message to start."

# # new_word = parsed.get("new_word")
# # score = st.session_state.pron_score


# # # --------------------------------------------------
# # # TOP ROW: cards | avatar | score
# # # --------------------------------------------------

# # left, center, right = st.columns([1, 1.7, 1], gap="large")

# # with left:
# #     st.markdown(
# #         card("Correction", f'<div class="hud-value">{correction_html(last.get("user_text") if last else None, parsed.get("correction"))}</div>')
# #         + card(
# #             "New word",
# #             f'<div class="hud-value">{html.escape(short(new_word, 90))}</div>'
# #             if new_word
# #             else '<div class="hud-value hud-muted">New words will appear here.</div>',
# #         ),
# #         unsafe_allow_html=True,
# #     )

# # with center:
# #     audio_file = last.get("audio_path") if last else None
# #     msg_id = f"{len(st.session_state.messages)}-{Path(audio_file).stem}" if audio_file else "idle"
# #     render_avatar(AVATAR_PATH, audio_path=audio_file, msg_id=msg_id)
# #     st.markdown(f'<div class="caption">{html.escape(caption)}</div>', unsafe_allow_html=True)

# #     if last and last.get("tts_error"):
# #         st.caption(last["tts_error"])

# # with right:
# #     shown = f"{int(score)}%" if score is not None else "—"
# #     width = int(score) if score is not None else 0
# #     st.markdown(
# #         card(
# #             "Today",
# #             f'<div class="num">{shown}</div><div class="sub">Pronunciation score</div>'
# #             f'<div class="hud-bar"><div style="width:{width}%"></div></div>',
# #             "hud-score",
# #         ),
# #         unsafe_allow_html=True,
# #     )


# # # --------------------------------------------------
# # # BOTTOM BAR: mic | message | send
# # # --------------------------------------------------

# # with st.container(key="hudbar"):
# #     mic_col, text_col, send_col = st.columns([2.2, 5, 1.3], gap="small", vertical_alignment="center")

# #     with mic_col:
# #         audio_data = st.audio_input(
# #             "Tap the mic and speak",
# #             key="voice_recording",
# #             label_visibility="collapsed",
# #         )

# #         if audio_data is not None:
# #             audio_bytes = audio_data.getvalue()

# #             # Identify this recording to avoid transcribing it again.
# #             audio_hash = hashlib.sha256(audio_bytes).hexdigest()

# #             if audio_hash != st.session_state.last_transcribed_audio_hash:
# #                 with st.spinner("Transcribing..."):
# #                     try:
# #                         folder = Path("audio_recordings")
# #                         folder.mkdir(parents=True, exist_ok=True)

# #                         filename = datetime.now().strftime("recording_%Y%m%d_%H%M%S_%f.wav")
# #                         rec_path = folder / filename
# #                         rec_path.write_bytes(audio_bytes)

# #                         speech_model = load_speech_model()
# #                         transcription = speech_model.transcribe(str(rec_path))

# #                         # Populate the editable text box.
# #                         st.session_state.draft = transcription

# #                         # Mark this recording as processed.
# #                         st.session_state.last_transcribed_audio_hash = audio_hash

# #                         st.toast("Transcription completed!", icon="✅")

# #                     except Exception as error:
# #                         st.toast(f"Transcription failed: {error}", icon="⚠️")

# #     with text_col:
# #         st.text_input(
# #             "Your message",
# #             key="draft",
# #             placeholder="Edit your words, then send...",
# #             label_visibility="collapsed",
# #         )

# #     with send_col:
# #         st.button("Send", type="primary", use_container_width=True, on_click=send_message)

# #     c1, c2, _ = st.columns([1, 1, 2.2])
# #     for col, starter in zip((c1, c2), ["Practice small talk", "Correct my grammar"]):
# #         col.button(starter, key=f"starter_{starter}", on_click=use_starter, args=(starter,), use_container_width=True)


# # # --------------------------------------------------
# # # CONVERSATION HISTORY (kept from the old layout)
# # # --------------------------------------------------

# # with st.expander("Conversation history"):
# #     if not st.session_state.messages:
# #         st.caption("Nothing here yet.")

# #     for message in st.session_state.messages:
# #         with st.chat_message(message["role"]):
# #             st.markdown(message["content"])

# #             audio_path = message.get("audio_path")
# #             if message["role"] == "assistant" and audio_path:
# #                 audio_file_path = Path(audio_path)
# #                 if audio_file_path.is_file():
# #                     st.audio(str(audio_file_path), format="audio/wav")
# #                 else:
# #                     st.warning("The tutor's audio file is no longer available.")


# import difflib
# import hashlib
# import html
# import re
# from datetime import datetime
# from pathlib import Path

# import streamlit as st

# import tutor
# from avatar import render_avatar
# from speech_to_text import SpeechToText
# from tts import generate_speech


# # --------------------------------------------------
# # PATHS
# # --------------------------------------------------

# BASE_DIR = Path(__file__).parent
# AVATAR_PATH = BASE_DIR / "tutor_avatar.png"


# # --------------------------------------------------
# # SPEECH MODEL
# # --------------------------------------------------


# @st.cache_resource
# def load_speech_model():
#     return SpeechToText(model_name="tiny")


# # --------------------------------------------------
# # PAGE + THEME
# # --------------------------------------------------

# st.set_page_config(page_title="English Tutor", page_icon="🎓", layout="wide")

# st.markdown(
#     """
# <style>
# @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

# :root {
#     --cyan:#22d3ee;
#     --pink:#f472b6;
#     --card:#1a1a2e;
#     --edge:rgba(255,255,255,.08);
#     --muted:#9c9cba;
# }

# html, body, .stApp, [class*="css"] {
#     font-family:'Inter',system-ui,sans-serif;
#     color:#f2f0ff;
# }

# .stApp {
#     background:radial-gradient(
#         60rem 34rem at 50% 28%,
#         rgba(34,211,238,.07),
#         transparent 65%
#     ), #080818;
# }

# header[data-testid="stHeader"] {
#     background:transparent;
# }

# #MainMenu, footer {
#     visibility:hidden;
# }

# .block-container {
#     max-width:1180px;
#     padding-top:2.4rem;
#     padding-bottom:4rem;
# }

# /* HUD CARDS */

# .hud-card {
#     background:var(--card);
#     border:1px solid var(--edge);
#     border-radius:16px;
#     padding:15px 20px;
#     margin-bottom:14px;
# }

# .hud-label {
#     font-size:12.5px;
#     color:var(--muted);
#     letter-spacing:.03em;
#     text-transform:uppercase;
#     margin-bottom:6px;
# }

# .hud-value {
#     font-size:16px;
#     font-weight:500;
#     line-height:1.4;
# }

# .hud-value .old {
#     color:var(--pink);
#     font-weight:600;
# }

# .hud-value .new {
#     color:var(--cyan);
#     font-weight:600;
# }

# .hud-muted {
#     color:var(--muted);
# }

# .hud-score .num {
#     font-size:40px;
#     font-weight:600;
#     color:var(--cyan);
#     line-height:1.1;
# }

# .hud-score .sub {
#     font-size:14px;
#     margin:2px 0 12px;
# }

# .hud-bar {
#     height:8px;
#     border-radius:99px;
#     background:rgba(255,255,255,.1);
#     overflow:hidden;
# }

# .hud-bar > div {
#     height:100%;
#     border-radius:99px;
#     background:linear-gradient(90deg,#22d3ee,#38bdf8);
# }

# .caption {
#     text-align:center;
#     font-size:20px;
#     line-height:1.45;
#     min-height:3rem;
#     padding:0 1rem;
#     margin-top:-.6rem;
# }

# /* BOTTOM BAR */

# .st-key-hudbar {
#     max-width:760px;
#     margin:1.2rem auto 0;
# }

# /* TEXT INPUT */

# .st-key-hudbar [data-testid="stTextInput"],
# .st-key-hudbar [data-baseweb="input"],
# .st-key-hudbar [data-baseweb="base-input"],
# .st-key-hudbar [data-baseweb="input"] > div {
#     background-color:#0b1625 !important;
#     border:1px solid rgba(34,211,238,.35) !important;
#     border-radius:16px !important;
#     box-shadow:none !important;
# }

# .st-key-hudbar input,
# .st-key-hudbar input[type="text"] {
#     background-color:#0b1625 !important;
#     color:#e6faff !important;
#     -webkit-text-fill-color:#e6faff !important;
#     caret-color:#22d3ee !important;
#     padding:.95rem 1rem !important;
#     border:none !important;
# }

# .st-key-hudbar input::placeholder {
#     color:#829bad !important;
#     -webkit-text-fill-color:#829bad !important;
#     opacity:1 !important;
# }

# .st-key-hudbar [data-baseweb="input"]:focus-within,
# .st-key-hudbar [data-baseweb="base-input"]:focus-within {
#     border-color:#22d3ee !important;
#     box-shadow:0 0 0 3px rgba(34,211,238,.18) !important;
# }

# .st-key-hudbar label {
#     color:#d9f7ff !important;
# }

# /* VOICE RECORDER */

# [data-testid="stAudioInput"] {
#     background:transparent !important;
#     border:0 !important;
#     padding:0 !important;
# }

# [data-testid="stAudioInput"] > div {
#     background:#0c1f2b !important;
#     border:1px solid rgba(34,211,238,.45) !important;
#     border-radius:999px !important;
# }

# [data-testid="stAudioInput"] button {
#     background:var(--cyan) !important;
#     border-radius:50% !important;
# }

# [data-testid="stAudioInput"] button svg {
#     fill:#04202a !important;
#     color:#04202a !important;
# }

# [data-testid="stAudioInput"] span,
# [data-testid="stAudioInput"] p {
#     color:#bdefff !important;
# }

# /* BUTTONS */

# .stButton > button {
#     border-radius:16px;
#     border:1px solid var(--edge);
#     background:rgba(255,255,255,.05);
#     color:#f2f0ff !important;
#     font-weight:600;
# }

# .stButton > button:hover {
#     border-color:var(--cyan) !important;
#     color:#fff !important;
# }

# .stButton > button[kind="primary"] {
#     border:0;
#     padding:.85rem 1rem;
#     background:linear-gradient(95deg,#7c3aed,#db2777) !important;
#     box-shadow:0 12px 30px -12px rgba(219,39,119,.8);
# }

# .stButton > button p {
#     color:#fff !important;
#     font-weight:600;
# }

# .chips {
#     max-width:760px;
#     margin:.6rem auto 0;
# }

# [data-testid="stExpander"] {
#     background:var(--card);
#     border:1px solid var(--edge);
#     border-radius:16px;
#     margin-top:2rem;
# }

# [data-testid="stChatMessage"] {
#     background:rgba(255,255,255,.04);
#     border-radius:14px;
# }
# </style>
# """,
#     unsafe_allow_html=True,
# )


# # --------------------------------------------------
# # SESSION STATE
# # --------------------------------------------------

# if "messages" not in st.session_state:
#     st.session_state.messages = []

# if "draft" not in st.session_state:
#     st.session_state.draft = ""

# if "selected_instruction" not in st.session_state:
#     st.session_state.selected_instruction = ""

# if "last_transcribed_audio_hash" not in st.session_state:
#     st.session_state.last_transcribed_audio_hash = None

# if "pron_score" not in st.session_state:
#     st.session_state.pron_score = None

# if "tutor_session_id" not in st.session_state:
#     tutor.init_db()
#     st.session_state.tutor_session_id = tutor.create_conversation_session()


# # --------------------------------------------------
# # SPEECH TEXT PREPARATION
# # --------------------------------------------------


# # def prepare_speech_text(answer):

# #     if not isinstance(answer, str):
# #         answer = str(answer)

# #     # Extract ONLY the Answer section
# #     match = re.search(
# #         r"(?im)^\s*(?:\*\*)?Answer(?:\*\*)?\s*:?\s*\n?(.*)",
# #         answer
# #     )

# #     if match:
# #         speech_text = match.group(1).strip()
# #     else:
# #         # If no Answer heading exists, do not read the whole correction.
# #         return ""

# #     # Remove Markdown formatting
# #     speech_text = re.sub(r"\*\*(.*?)\*\*", r"\1", speech_text)
# #     speech_text = re.sub(r"\*(.*?)\*", r"\1", speech_text)
# #     speech_text = re.sub(r"`(.*?)`", r"\1", speech_text)

# #     return speech_text.strip()


# def prepare_speech_text(answer):

#     if not isinstance(answer, str):
#         answer = str(answer)

#     heading_pattern = re.compile(
#         r"(?im)^\s*\**\s*"
#         r"(English correction|Why\s*/\s*More natural English|Answer)"
#         r"\s*:?\s*\**\s*$"
#     )

#     matches = list(heading_pattern.finditer(answer))
#     sections = {}

#     for index, match in enumerate(matches):
#         section_name = match.group(1).lower()
#         start = match.end()

#         end = matches[index + 1].start() if index + 1 < len(matches) else len(answer)

#         sections[section_name] = answer[start:end].strip()

#     def clean_text(text):
#         text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
#         text = re.sub(r"\*(.*?)\*", r"\1", text)
#         text = re.sub(r"`(.*?)`", r"\1", text)
#         return text.strip()

#     correction = clean_text(sections.get("english correction", ""))

#     tutor_answer = clean_text(sections.get("answer", ""))

#     speech_parts = []

#     if correction:
#         speech_parts.append("First, let's look at the corrected version.")
#         speech_parts.append(correction)

#     if tutor_answer:
#         speech_parts.append("Now, here's my answer.")
#         speech_parts.append(tutor_answer)

#     return "\n\n".join(speech_parts)


# # --------------------------------------------------
# # SEND MESSAGE + JARVIS TTS
# # --------------------------------------------------


# def send_message():

#     text = st.session_state.draft.strip()

#     if not text:
#         return

#     st.session_state.messages.append(
#         {
#             "role": "user",
#             "content": text,
#         }
#     )

#     try:
#         with st.spinner("Tutor is thinking..."):
#             answer = tutor.main(
#                 user_message=text,
#                 session_id=st.session_state.tutor_session_id,
#             )

#         if answer:
#             assistant_message = {
#                 "role": "assistant",
#                 "content": answer,
#                 "audio_path": None,
#                 "tts_error": None,
#                 "user_text": text,
#             }

#             speech_text = prepare_speech_text(answer)

#             if speech_text:
#                 try:
#                     with st.spinner("JARVIS is preparing his voice..."):
#                         audio_folder = BASE_DIR / "generated_audio"
#                         audio_folder.mkdir(parents=True, exist_ok=True)

#                         audio_filename = (
#                             f"tutor_response_"
#                             f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.wav"
#                         )

#                         audio_path = generate_speech(
#                             speech_text, output_file=str(audio_folder / audio_filename)
#                         )

#                         if audio_path:
#                             assistant_message["audio_path"] = str(audio_path)

#                         else:
#                             assistant_message["tts_error"] = (
#                                 "The tutor replied, but the speech engine "
#                                 "did not return an audio file."
#                             )

#                 except Exception as tts_error:
#                     assistant_message["tts_error"] = (
#                         f"The tutor replied in text, but speech generation "
#                         f"failed: {tts_error}"
#                     )

#             st.session_state.messages.append(assistant_message)
#             st.session_state.draft = ""

#         else:
#             st.session_state.messages.append(
#                 {
#                     "role": "assistant",
#                     "content": (
#                         "Tutor did not return a response. "
#                         "Your text is still in the editor so you can retry."
#                     ),
#                     "audio_path": None,
#                 }
#             )

#     except Exception as error:
#         st.session_state.messages.append(
#             {
#                 "role": "assistant",
#                 "content": f"Tutor error: {error}. Your text is still in the editor.",
#                 "audio_path": None,
#             }
#         )


# # --------------------------------------------------
# # STARTER BUTTONS
# # --------------------------------------------------


# def use_starter(text):

#     st.session_state.selected_instruction = text
#     st.session_state.draft = text


# # --------------------------------------------------
# # HUD HELPERS
# # --------------------------------------------------

# _SECTIONS = {
#     "english correction": "correction",
#     "correction": "correction",
#     "why / more natural english": "why",
#     "answer": "answer",
#     "new word": "new_word",
#     "vocabulary": "new_word",
# }


# def parse_answer(answer):

#     sections = {}
#     current = None

#     for line in str(answer).splitlines():
#         key = re.sub(r"[*#_`]", "", line).strip().rstrip(":").strip().lower()

#         if key in _SECTIONS:
#             current = _SECTIONS[key]
#             sections.setdefault(current, [])

#         elif current:
#             sections[current].append(line)

#     return {k: "\n".join(v).strip() for k, v in sections.items()}


# def plain(text):

#     return re.sub(r"\s+", " ", re.sub(r"[*#_`>]", "", text or "")).strip()


# def short(text, limit=170):

#     text = plain(text)

#     return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "…"


# def correction_html(user_text, correction):

#     esc = html.escape

#     if not correction:
#         return '<span class="hud-muted">Corrections will appear here.</span>'

#     fixed = plain(correction)

#     if user_text and "\n" not in correction.strip() and len(fixed.split()) <= 30:
#         a = user_text.split()
#         b = fixed.split()

#         norm = lambda w: re.sub(r"\W+", "", w.lower())

#         sm = difflib.SequenceMatcher(None, [norm(w) for w in a], [norm(w) for w in b])

#         old = []
#         new = []
#         changed = False

#         for op, i1, i2, j1, j2 in sm.get_opcodes():
#             if op == "equal":
#                 old += [esc(w) for w in a[i1:i2]]
#                 new += [esc(w) for w in b[j1:j2]]

#             else:
#                 changed = True

#                 old += [f'<span class="old">{esc(w)}</span>' for w in a[i1:i2]]

#                 new += [f'<span class="new">{esc(w)}</span>' for w in b[j1:j2]]

#         if not changed:
#             return "Nice, no corrections needed."

#         return f"{' '.join(old)} → {' '.join(new)}"

#     return esc(short(correction, 140))


# def card(label, body, extra_class=""):

#     return (
#         f'<div class="hud-card {extra_class}">'
#         f'<div class="hud-label">{label}</div>{body}</div>'
#     )


# # --------------------------------------------------
# # LATEST TUTOR REPLY → HUD DATA
# # --------------------------------------------------

# last = next(
#     (m for m in reversed(st.session_state.messages) if m["role"] == "assistant"), None
# )

# parsed = parse_answer(last["content"]) if last else {}

# if last:
#     caption = short(parsed.get("answer") or last["content"])

# else:
#     caption = "Hi! Tap the mic or type a message to start."

# new_word = parsed.get("new_word")
# score = st.session_state.pron_score


# # --------------------------------------------------
# # TOP ROW: CARDS | AVATAR | SCORE
# # --------------------------------------------------

# left, center, right = st.columns([1, 1.7, 1], gap="large")

# with left:
#     st.markdown(
#         card(
#             "Correction",
#             f'<div class="hud-value">'
#             f"{correction_html(last.get('user_text') if last else None, parsed.get('correction'))}"
#             f"</div>",
#         )
#         + card(
#             "New word",
#             f'<div class="hud-value">{html.escape(short(new_word, 90))}</div>'
#             if new_word
#             else '<div class="hud-value hud-muted">New words will appear here.</div>',
#         ),
#         unsafe_allow_html=True,
#     )


# with center:
#     audio_file = last.get("audio_path") if last else None

#     msg_id = (
#         f"{len(st.session_state.messages)}-{Path(audio_file).stem}"
#         if audio_file
#         else "idle"
#     )

#     render_avatar(AVATAR_PATH, audio_path=audio_file, msg_id=msg_id)

#     st.markdown(
#         f'<div class="caption">{html.escape(caption)}</div>', unsafe_allow_html=True
#     )

#     if last and last.get("tts_error"):
#         st.caption(last["tts_error"])


# with right:
#     shown = f"{int(score)}%" if score is not None else "—"

#     width = int(score) if score is not None else 0

#     st.markdown(
#         card(
#             "Today",
#             f'<div class="num">{shown}</div>'
#             f'<div class="sub">Pronunciation score</div>'
#             f'<div class="hud-bar">'
#             f'<div style="width:{width}%"></div>'
#             f"</div>",
#             "hud-score",
#         ),
#         unsafe_allow_html=True,
#     )


# # --------------------------------------------------
# # BOTTOM BAR: MIC | MESSAGE | SEND
# # --------------------------------------------------

# with st.container(key="hudbar"):
#     mic_col, text_col, send_col = st.columns(
#         [2.2, 5, 1.3], gap="small", vertical_alignment="center"
#     )

#     # MICROPHONE

#     with mic_col:
#         audio_data = st.audio_input(
#             "Tap the mic and speak",
#             key="voice_recording",
#             label_visibility="collapsed",
#         )

#         if audio_data is not None:
#             audio_bytes = audio_data.getvalue()

#             audio_hash = hashlib.sha256(audio_bytes).hexdigest()

#             if audio_hash != st.session_state.last_transcribed_audio_hash:
#                 with st.spinner("Transcribing..."):
#                     try:
#                         folder = BASE_DIR / "audio_recordings"
#                         folder.mkdir(parents=True, exist_ok=True)

#                         filename = datetime.now().strftime(
#                             "recording_%Y%m%d_%H%M%S_%f.wav"
#                         )

#                         rec_path = folder / filename

#                         rec_path.write_bytes(audio_bytes)

#                         speech_model = load_speech_model()

#                         transcription = speech_model.transcribe(str(rec_path))

#                         st.session_state.draft = transcription

#                         st.session_state.last_transcribed_audio_hash = audio_hash

#                         st.toast("Transcription completed!", icon="✅")

#                     except Exception as error:
#                         st.toast(f"Transcription failed: {error}", icon="⚠️")

#     # TEXT INPUT

#     with text_col:
#         st.text_input(
#             "Your message",
#             key="draft",
#             placeholder="Edit your words, then send...",
#             label_visibility="collapsed",
#         )

#     # SEND BUTTON

#     with send_col:
#         st.button(
#             "Send", type="primary", use_container_width=True, on_click=send_message
#         )

#     # STARTER BUTTONS

#     c1, c2, _ = st.columns([1, 1, 2.2])

#     for col, starter in zip((c1, c2), ["Practice small talk", "Correct my grammar"]):
#         col.button(
#             starter,
#             key=f"starter_{starter}",
#             on_click=use_starter,
#             args=(starter,),
#             use_container_width=True,
#         )


# # --------------------------------------------------
# # CONVERSATION HISTORY
# # --------------------------------------------------

# with st.expander("Conversation history"):
#     if not st.session_state.messages:
#         st.caption("Nothing here yet.")

#     for message in st.session_state.messages:
#         with st.chat_message(message["role"]):
#             st.markdown(message["content"])

#             audio_path = message.get("audio_path")

#             if message["role"] == "assistant" and audio_path:
#                 audio_file_path = Path(audio_path)

#                 if audio_file_path.is_file():
#                     st.audio(str(audio_file_path), format="audio/wav")

#                 else:
#                     st.warning("The tutor's audio file is no longer available.")



# # # import streamlit as st
# # # import hashlib
# # # from pathlib import Path
# # # from datetime import datetime

# # # import tutor
# # # from speech_to_text import SpeechToText
# # # from tts import generate_speech
# # # from avatar import render_avatar


# # # @st.cache_resource
# # # def load_speech_model():
# # #     return SpeechToText(model_name="tiny")


# # # # --------------------------------------------------
# # # # PAGE CONFIGURATION
# # # # --------------------------------------------------

# # # st.set_page_config(page_title="English Tutor", page_icon="🎓", layout="wide")

# # # # --------------------------------------------------
# # # # THEME (CSS)
# # # # --------------------------------------------------

# # # st.markdown(
# # #     """
# # # <style>
# # # @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap');

# # # :root {
# # #   --ink: #0d0b24;
# # #   --glass: rgba(255,255,255,.06);
# # #   --edge: rgba(255,255,255,.14);
# # #   --text: #f2f0ff;
# # #   --muted: #a9a4d4;
# # #   --violet: #8b5cf6;
# # #   --pink: #f472b6;
# # #   --cyan: #22d3ee;
# # # }

# # # html, body, .stApp, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; color: var(--text); }
# # # header[data-testid="stHeader"] { background: transparent; }
# # # #MainMenu, footer { visibility: hidden; }
# # # .block-container { max-width: 1180px; padding-top: 2.2rem; }

# # # /* Aurora backdrop: the one big moment */
# # # .stApp {
# # #   background:
# # #     radial-gradient(60rem 40rem at 10% -10%, rgba(139,92,246,.55), transparent 60%),
# # #     radial-gradient(50rem 36rem at 100% 10%, rgba(34,211,238,.28), transparent 60%),
# # #     radial-gradient(46rem 34rem at 60% 110%, rgba(244,114,182,.34), transparent 60%),
# # #     var(--ink);
# # #   background-attachment: fixed;
# # # }
# # # .stApp::before {
# # #   content: ""; position: fixed; inset: -20%; z-index: 0; pointer-events: none;
# # #   background: conic-gradient(from 0deg at 50% 50%, rgba(139,92,246,.18), rgba(34,211,238,.12), rgba(244,114,182,.18), rgba(139,92,246,.18));
# # #   filter: blur(90px); animation: drift 38s linear infinite;
# # # }
# # # @keyframes drift { to { transform: rotate(360deg); } }
# # # .block-container { position: relative; z-index: 1; }

# # # /* Hero */
# # # .hero { text-align: left; margin-bottom: 1.6rem; }
# # # .hero h1 {
# # #   font-family: 'Fraunces', serif; font-weight: 700; font-size: clamp(2.4rem, 6vw, 4.2rem);
# # #   line-height: 1.02; margin: 0; letter-spacing: -.02em;
# # #   background: linear-gradient(95deg, #fff 10%, #c4b5fd 45%, #f9a8d4 80%);
# # #   -webkit-background-clip: text; background-clip: text; color: transparent;
# # # }
# # # .hero p { color: var(--muted); font-size: 1.1rem; margin: .7rem 0 0; max-width: 34rem; }

# # # /* Panel titles */
# # # h3, [data-testid="stSubheader"] { font-family: 'Fraunces', serif !important; font-weight: 500 !important; color: var(--text) !important; letter-spacing: -.01em; }

# # # /* Glass chat panel */
# # # [data-testid="stVerticalBlockBorderWrapper"] {
# # #   background: var(--glass); border: 1px solid var(--edge) !important; border-radius: 26px !important;
# # #   backdrop-filter: blur(22px) saturate(140%); -webkit-backdrop-filter: blur(22px) saturate(140%);
# # #   box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), inset 0 1px 0 rgba(255,255,255,.12);
# # # }

# # # /* Messages */
# # # [data-testid="stChatMessage"] {
# # #   background: linear-gradient(135deg, rgba(139,92,246,.85), rgba(244,114,182,.75));
# # #   border-radius: 20px 20px 6px 20px; padding: .9rem 1.1rem; margin-left: 18%;
# # #   box-shadow: 0 12px 30px -12px rgba(139,92,246,.7);
# # # }
# # # [data-testid="stChatMessage"]:has([data-testid*="Assistant"]) {
# # #   background: var(--glass); border: 1px solid var(--edge);
# # #   border-radius: 20px 20px 20px 6px; margin-left: 0; margin-right: 18%; box-shadow: none;
# # # }
# # # [data-testid="stChatMessage"] p { color: #fff; line-height: 1.55; }

# # # /* Empty state */
# # # [data-testid="stAlert"] { background: transparent; border: 1px dashed var(--edge); border-radius: 18px; color: var(--muted); }

# # # /* Voice recorder */
# # # [data-testid="stAudioInput"] {
# # #   border-radius: 22px; padding: .35rem; background: var(--glass); border: 1px solid var(--edge);
# # #   animation: halo 3.6s ease-in-out infinite;
# # # }
# # # @keyframes halo {
# # #   0%, 100% { box-shadow: 0 0 0 0 rgba(34,211,238,.0), 0 0 28px rgba(139,92,246,.25); }
# # #   50%      { box-shadow: 0 0 0 6px rgba(34,211,238,.10), 0 0 46px rgba(34,211,238,.35); }
# # # }
# # # [data-testid="stAudioInput"] label p, .stTextArea label p { color: var(--muted) !important; font-size: .9rem; }
# # # audio { width: 100%; border-radius: 14px; }

# # # /* Text area */
# # # .stTextArea [data-baseweb="textarea"],
# # # .stTextArea [data-baseweb="base-input"] {
# # #   background: rgba(10,8,32,.72) !important; border: 1px solid var(--edge) !important;
# # #   border-radius: 18px !important; overflow: hidden; transition: border-color .2s, box-shadow .2s;
# # # }
# # # .stTextArea [data-baseweb="textarea"]:focus-within {
# # #   border-color: var(--cyan) !important; box-shadow: 0 0 0 3px rgba(34,211,238,.28), 0 0 30px rgba(34,211,238,.25) !important;
# # # }
# # # .stTextArea textarea {
# # #   background: transparent !important; color: #fff !important; -webkit-text-fill-color: #fff;
# # #   padding: 1rem !important; font-size: 1rem; line-height: 1.5; caret-color: var(--cyan);
# # # }
# # # .stTextArea textarea::placeholder { color: #8e89bd !important; -webkit-text-fill-color: #8e89bd; opacity: 1; }

# # # /* Audio recorder: dark inner bar instead of white */
# # # [data-testid="stAudioInput"] div { background-color: transparent !important; }
# # # [data-testid="stAudioInput"] > div:last-child, [data-testid="stAudioInput"] [data-baseweb] {
# # #   background-color: rgba(10,8,32,.72) !important; border-radius: 16px !important;
# # # }
# # # [data-testid="stAudioInput"] span, [data-testid="stAudioInput"] p, [data-testid="stAudioInput"] code { color: #d9d4ff !important; }
# # # [data-testid="stAudioInput"] svg { fill: var(--cyan) !important; color: var(--cyan) !important; }
# # # [data-testid="stAudioInput"] button { background: rgba(255,255,255,.08) !important; border-radius: 12px !important; }

# # # /* Buttons */
# # # .stButton > button {
# # #   border-radius: 16px; border: 1px solid var(--edge); background: var(--glass); color: var(--text);
# # #   font-weight: 600; padding: .7rem 1.2rem; transition: transform .15s ease, box-shadow .15s ease;
# # # }
# # # .stButton > button:hover { transform: translateY(-2px); border-color: var(--cyan); color: #fff; }
# # # .stButton > button[kind="primary"] {
# # #   border: 0; font-size: 1.05rem; padding: .9rem 1.2rem;
# # #   background: linear-gradient(95deg, var(--violet), var(--pink) 60%, #fb923c);
# # #   box-shadow: 0 16px 40px -12px rgba(244,114,182,.75);
# # # }
# # # .stButton > button[kind="primary"]:hover { box-shadow: 0 20px 50px -10px rgba(244,114,182,.95); }
# # # .stButton > button:focus-visible { outline: 3px solid var(--cyan); outline-offset: 2px; }

# # # /* ---------- ANIMATION ---------- */

# # # /* Headline: flowing gradient */
# # # .hero h1 { background-size: 250% 100%; animation: flow 7s ease-in-out infinite alternate, rise .9s cubic-bezier(.2,.8,.2,1) both; }
# # # @keyframes flow { from { background-position: 0% 50%; } to { background-position: 100% 50%; } }
# # # @keyframes rise { from { opacity: 0; transform: translateY(28px); filter: blur(8px); } to { opacity: 1; transform: none; filter: none; } }
# # # .hero p { animation: rise .9s .2s cubic-bezier(.2,.8,.2,1) both; }

# # # /* Floating glow orbs */
# # # .orb { position: fixed; z-index: 0; border-radius: 50%; pointer-events: none; filter: blur(2px); opacity: .75; }
# # # .o1 { width: 18rem; height: 18rem; top: 8%;  left: -5rem;  background: radial-gradient(circle at 30% 30%, rgba(167,139,250,.9), transparent 70%); animation: float1 14s ease-in-out infinite; }
# # # .o2 { width: 14rem; height: 14rem; top: 50%; right: -4rem; background: radial-gradient(circle at 30% 30%, rgba(34,211,238,.8), transparent 70%);  animation: float2 17s ease-in-out infinite; }
# # # .o3 { width: 11rem; height: 11rem; bottom: 4%; left: 38%;  background: radial-gradient(circle at 30% 30%, rgba(244,114,182,.8), transparent 70%); animation: float3 12s ease-in-out infinite; }
# # # @keyframes float1 { 0%,100% { transform: translate(0,0) scale(1); }   50% { transform: translate(70px,90px) scale(1.15); } }
# # # @keyframes float2 { 0%,100% { transform: translate(0,0) scale(1); }   50% { transform: translate(-90px,-70px) scale(1.2); } }
# # # @keyframes float3 { 0%,100% { transform: translate(0,0) scale(1); }   50% { transform: translate(60px,-80px) scale(.85); } }

# # # /* Equalizer wave */
# # # .wave { display: flex; align-items: center; gap: 6px; height: 46px; margin-top: 1.4rem; animation: rise .9s .4s both; }
# # # .wave span { width: 5px; height: 100%; border-radius: 6px; background: linear-gradient(to top, var(--violet), var(--cyan)); transform-origin: center; animation: eq 1.1s ease-in-out infinite; }
# # # .wave span:nth-child(odd)  { animation-duration: 1.4s; }
# # # .wave span:nth-child(3n)   { animation-duration: .9s; background: linear-gradient(to top, var(--pink), var(--violet)); }
# # # .wave span:nth-child(1)  { animation-delay: -.1s; } .wave span:nth-child(2)  { animation-delay: -.5s; }
# # # .wave span:nth-child(3)  { animation-delay: -.9s; } .wave span:nth-child(4)  { animation-delay: -.3s; }
# # # .wave span:nth-child(5)  { animation-delay: -.7s; } .wave span:nth-child(6)  { animation-delay: -.2s; }
# # # .wave span:nth-child(7)  { animation-delay: -.6s; } .wave span:nth-child(8)  { animation-delay: -.4s; }
# # # .wave span:nth-child(9)  { animation-delay: -.8s; } .wave span:nth-child(10) { animation-delay: -.15s; }
# # # .wave span:nth-child(11) { animation-delay: -.55s; } .wave span:nth-child(12) { animation-delay: -.95s; }
# # # .wave span:nth-child(13) { animation-delay: -.35s; } .wave span:nth-child(14) { animation-delay: -.75s; }
# # # @keyframes eq { 0%,100% { transform: scaleY(.15); } 50% { transform: scaleY(1); } }

# # # /* Panels slide in one after the other */
# # # [data-testid="stHorizontalBlock"] > div { animation: rise .9s cubic-bezier(.2,.8,.2,1) both; }
# # # [data-testid="stHorizontalBlock"] > div:nth-child(1) { animation-delay: .45s; }
# # # [data-testid="stHorizontalBlock"] > div:nth-child(2) { animation-delay: .65s; }

# # # /* Messages pop in */
# # # @keyframes pop { 0% { opacity: 0; transform: translateY(18px) scale(.92); } 60% { transform: translateY(-3px) scale(1.02); } 100% { opacity: 1; transform: none; } }
# # # [data-testid="stChatMessage"] { animation: pop .55s cubic-bezier(.2,.9,.3,1.2) both; }

# # # /* Chat panel: slow breathing glow on its edge */
# # # [data-testid="stVerticalBlockBorderWrapper"] { animation: breathe 6s ease-in-out infinite; }
# # # @keyframes breathe {
# # #   0%,100% { box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), 0 0 0 0 rgba(139,92,246,0), inset 0 1px 0 rgba(255,255,255,.12); }
# # #   50%     { box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), 0 0 40px 0 rgba(139,92,246,.35), inset 0 1px 0 rgba(255,255,255,.12); }
# # # }

# # # /* Send button: moving gradient + light sweep + pulse */
# # # .stButton > button[kind="primary"] {
# # #   position: relative; overflow: hidden; background-size: 220% 100%;
# # #   animation: slide 5s ease-in-out infinite alternate, pulse 2.8s ease-in-out infinite;
# # # }
# # # .stButton > button[kind="primary"]::after {
# # #   content: ""; position: absolute; top: 0; bottom: 0; width: 45%; left: -60%;
# # #   background: linear-gradient(100deg, transparent, rgba(255,255,255,.55), transparent);
# # #   transform: skewX(-20deg); animation: sweep 3.4s ease-in-out infinite;
# # # }
# # # .stButton > button[kind="primary"]:active { transform: scale(.97); }
# # # @keyframes slide { from { background-position: 0% 50%; } to { background-position: 100% 50%; } }
# # # @keyframes sweep { 0% { left: -60%; } 55%,100% { left: 130%; } }
# # # @keyframes pulse { 0%,100% { transform: scale(1); } 50% { transform: scale(1.015); } }

# # # /* Button text: always readable, never cut off */
# # # .stButton > button p { color: #fff !important; white-space: normal; overflow: visible; text-overflow: clip; line-height: 1.25; position: relative; z-index: 2; }
# # # .stButton > button[kind="primary"] p { font-weight: 700; text-shadow: 0 1px 8px rgba(60,10,90,.55); }
# # # .stButton > button[kind="primary"] {
# # #   background-image: linear-gradient(95deg, #7c3aed, #db2777 55%, #ea580c);
# # # }
# # # .stButton > button[kind="primary"]::after { background: linear-gradient(100deg, transparent, rgba(255,255,255,.28), transparent); }

# # # /* Starter buttons lift with a glow */
# # # .stButton > button:not([kind="primary"]):hover { box-shadow: 0 10px 30px -10px rgba(34,211,238,.6); }

# # # @media (prefers-reduced-motion: reduce) {
# # #   *, *::before, *::after { animation: none !important; transition: none !important; }
# # # }
# # # </style>
# # # """,
# # #     unsafe_allow_html=True,
# # # )

# # # st.markdown(
# # #     """
# # # <div class="orb o1"></div><div class="orb o2"></div><div class="orb o3"></div>

# # # """,
# # #     unsafe_allow_html=True,
# # # )

# # # # --------------------------------------------------
# # # # SESSION STATE
# # # # --------------------------------------------------

# # # if "messages" not in st.session_state:
# # #     st.session_state.messages = []

# # # if "draft" not in st.session_state:
# # #     st.session_state.draft = ""

# # # if "selected_instruction" not in st.session_state:
# # #     st.session_state.selected_instruction = ""

# # # if "last_transcribed_audio_hash" not in st.session_state:
# # #     st.session_state.last_transcribed_audio_hash = None

# # # # Initialize the Tutor database and create one persistent conversation
# # # # session for this Streamlit browser session.
# # # if "tutor_session_id" not in st.session_state:
# # #     st.session_state.tutor_session_id = tutor.initialize_tutor_session()


# # # # --------------------------------------------------
# # # # HELPERS
# # # # --------------------------------------------------


# # # def prepare_speech_text(answer):
# # #     headings = {
# # #         "english correction",
# # #         "why / more natural english",
# # #         "answer",
# # #     }

# # #     speech_lines = []

# # #     for line in answer.splitlines():
# # #         heading = line.strip().strip("#").strip("*").strip()
# # #         heading = heading.rstrip(":").strip().lower()

# # #         if heading in headings:
# # #             continue

# # #         speech_lines.append(line)

# # #     return "\n".join(speech_lines).strip()


# # # def send_message():
# # #     text = st.session_state.draft.strip()

# # #     if not text:
# # #         return

# # #     # Show the learner's exact final text in the conversation.
# # #     st.session_state.messages.append(
# # #         {
# # #             "role": "user",
# # #             "content": text,
# # #         }
# # #     )

# # #     try:
# # #         # Send the edited transcription directly to the existing Tutor pipeline.
# # #         with st.spinner("Tutor is thinking..."):
# # #             answer = tutor.main(
# # #                 user_message=text,
# # #                 session_id=st.session_state.tutor_session_id,
# # #             )

# # #         if answer:
# # #             audio_path = None

# # #             # Prepare the Tutor response for Jenny.
# # #             speech_text = prepare_speech_text(answer)

# # #             # Generate a separate audio file for this response.
# # #             if speech_text:
# # #                 try:
# # #                     audio_dir = Path("generated_audio")
# # #                     audio_dir.mkdir(parents=True, exist_ok=True)

# # #                     audio_file = audio_dir / (
# # #                         f"tutor_response_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.mp3"
# # #                     )

# # #                     audio_path = generate_speech(
# # #                         speech_text,
# # #                         output_file=audio_file,
# # #                     )

# # #                 except Exception as tts_error:
# # #                     print(f"TTS error: {tts_error}")

# # #             st.session_state.messages.append(
# # #                 {
# # #                     "role": "assistant",
# # #                     "content": answer,
# # #                     "audio_path": audio_path,
# # #                 }
# # #             )

# # #             # Clear the editor only after Tutor returns a response.
# # #             st.session_state.draft = ""

# # #         else:
# # #             st.session_state.messages.append(
# # #                 {
# # #                     "role": "assistant",
# # #                     "content": (
# # #                         "Tutor did not return a response. "
# # #                         "Your text is still in the editor so you can retry."
# # #                     ),
# # #                 }
# # #             )

# # #     except Exception as error:
# # #         st.session_state.messages.append(
# # #             {
# # #                 "role": "assistant",
# # #                 "content": f"Tutor error: {error}. Your text is still in the editor.",
# # #             }
# # #         )


# # # def use_starter(text):
# # #     st.session_state.selected_instruction = text


# # # # --------------------------------------------------
# # # # LAYOUT
# # # # --------------------------------------------------

# # # avatar_slot = st.container()
# # # right = st.container()
# # # left = st.expander("Conversation history", expanded=False)

# # # with avatar_slot:
# # #     last_reply = next(
# # #         (m for m in reversed(st.session_state.messages) if m["role"] == "assistant"),
# # #         None,
# # #     )
# # #     render_avatar(
# # #         Path(__file__).parent / "avatar.jpeg",
# # #         last_reply.get("audio_path") if last_reply else None,
# # #         prepare_speech_text(last_reply["content"]) if last_reply else "",
# # #     )

# # # # --------------------------------------------------
# # # # CONVERSATION DISPLAY
# # # # --------------------------------------------------

# # # with left:
# # #     st.subheader("Conversation")
# # #     chat_container = st.container(height=520, border=True)

# # #     with chat_container:
# # #         if not st.session_state.messages:
# # #             st.info("Nothing here yet. Record or type a message to start.")
# # #         for message in st.session_state.messages:
# # #             with st.chat_message(message["role"]):
# # #                 st.markdown(message["content"])

# # #                 # Play Jenny's voice below the Tutor's response.
# # #                 if message["role"] == "assistant" and message.get("audio_path"):
# # #                     st.audio(message["audio_path"], format="audio/mp3")

# # # # --------------------------------------------------
# # # # VOICE + MESSAGE EDITOR
# # # # --------------------------------------------------

# # # with right:
# # #     st.subheader("Voice input")

# # #     audio_data = st.audio_input(
# # #         "Tap the mic and speak",
# # #         key="voice_recording",
# # #     )

# # #     if audio_data is not None:
# # #         audio_bytes = audio_data.getvalue()

# # #         # Identify this recording to avoid transcribing it again
# # #         audio_hash = hashlib.sha256(audio_bytes).hexdigest()

# # #         if audio_hash != st.session_state.last_transcribed_audio_hash:
# # #             st.audio(audio_data)

# # #             with st.spinner("Transcribing your voice with Whisper..."):
# # #                 try:
# # #                     # Save the browser recording as a WAV file
# # #                     folder = Path("audio_recordings")
# # #                     folder.mkdir(parents=True, exist_ok=True)

# # #                     filename = datetime.now().strftime("recording_%Y%m%d_%H%M%S_%f.wav")

# # #                     audio_path = folder / filename

# # #                     audio_path.write_bytes(audio_bytes)

# # #                     # Load the existing Whisper model
# # #                     speech_model = load_speech_model()

# # #                     # Convert audio into text
# # #                     transcription = speech_model.transcribe(str(audio_path))

# # #                     # Populate the editable text box
# # #                     st.session_state.draft = transcription

# # #                     # Mark this recording as processed
# # #                     st.session_state.last_transcribed_audio_hash = audio_hash

# # #                     st.success("Transcription completed!")

# # #                 except Exception as e:
# # #                     st.error(f"Transcription failed: {e}")

# # #         else:
# # #             st.audio(audio_data)

# # #     st.subheader("Your message")

# # #     st.text_area(
# # #         "Write your message or edit your transcription here:",
# # #         key="draft",
# # #         height=140,
# # #         placeholder="Type your English message...",
# # #     )

# # #     starters = [
# # #         "Practice small talk",
# # #         "Correct my grammar",
# # #     ]

# # #     c1, c2 = st.columns(2)

# # #     for col, s in zip((c1, c2), starters):
# # #         col.button(
# # #             s,
# # #             key=f"starter_{s}",
# # #             on_click=use_starter,
# # #             args=(s,),
# # #             use_container_width=True,
# # #         )

# # #     st.button(
# # #         "Send message",
# # #         type="primary",
# # #         use_container_width=True,
# # #         on_click=send_message,
# # #     )


# # 11/12/2026
# # import streamlit as st
# # import hashlib
# # from pathlib import Path
# # from datetime import datetime

# # import tutor
# # from speech_to_text import SpeechToText
# # @st.cache_resource
# # def load_speech_model():
# #     return SpeechToText(model_name="tiny")
# # # --------------------------------------------------
# # # PAGE CONFIGURATION
# # # --------------------------------------------------

# # st.set_page_config(page_title="English Tutor", page_icon="🎓", layout="wide")

# # # --------------------------------------------------
# # # THEME (CSS)
# # # --------------------------------------------------

# # st.markdown(
# #     """
# # <style>
# # @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap');

# # :root {
# #   --ink: #0d0b24;
# #   --glass: rgba(255,255,255,.06);
# #   --edge: rgba(255,255,255,.14);
# #   --text: #f2f0ff;
# #   --muted: #a9a4d4;
# #   --violet: #8b5cf6;
# #   --pink: #f472b6;
# #   --cyan: #22d3ee;
# # }

# # html, body, .stApp, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; color: var(--text); }
# # header[data-testid="stHeader"] { background: transparent; }
# # #MainMenu, footer { visibility: hidden; }
# # .block-container { max-width: 1180px; padding-top: 2.2rem; }

# # /* Aurora backdrop: the one big moment */
# # .stApp {
# #   background:
# #     radial-gradient(60rem 40rem at 10% -10%, rgba(139,92,246,.55), transparent 60%),
# #     radial-gradient(50rem 36rem at 100% 10%, rgba(34,211,238,.28), transparent 60%),
# #     radial-gradient(46rem 34rem at 60% 110%, rgba(244,114,182,.34), transparent 60%),
# #     var(--ink);
# #   background-attachment: fixed;
# # }
# # .stApp::before {
# #   content: ""; position: fixed; inset: -20%; z-index: 0; pointer-events: none;
# #   background: conic-gradient(from 0deg at 50% 50%, rgba(139,92,246,.18), rgba(34,211,238,.12), rgba(244,114,182,.18), rgba(139,92,246,.18));
# #   filter: blur(90px); animation: drift 38s linear infinite;
# # }
# # @keyframes drift { to { transform: rotate(360deg); } }
# # .block-container { position: relative; z-index: 1; }

# # /* Hero */
# # .hero { text-align: left; margin-bottom: 1.6rem; }
# # .hero h1 {
# #   font-family: 'Fraunces', serif; font-weight: 700; font-size: clamp(2.4rem, 6vw, 4.2rem);
# #   line-height: 1.02; margin: 0; letter-spacing: -.02em;
# #   background: linear-gradient(95deg, #fff 10%, #c4b5fd 45%, #f9a8d4 80%);
# #   -webkit-background-clip: text; background-clip: text; color: transparent;
# # }
# # .hero p { color: var(--muted); font-size: 1.1rem; margin: .7rem 0 0; max-width: 34rem; }

# # /* Panel titles */
# # h3, [data-testid="stSubheader"] { font-family: 'Fraunces', serif !important; font-weight: 500 !important; color: var(--text) !important; letter-spacing: -.01em; }

# # /* Glass chat panel */
# # [data-testid="stVerticalBlockBorderWrapper"] {
# #   background: var(--glass); border: 1px solid var(--edge) !important; border-radius: 26px !important;
# #   backdrop-filter: blur(22px) saturate(140%); -webkit-backdrop-filter: blur(22px) saturate(140%);
# #   box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), inset 0 1px 0 rgba(255,255,255,.12);
# # }

# # /* Messages */
# # [data-testid="stChatMessage"] {
# #   background: linear-gradient(135deg, rgba(139,92,246,.85), rgba(244,114,182,.75));
# #   border-radius: 20px 20px 6px 20px; padding: .9rem 1.1rem; margin-left: 18%;
# #   box-shadow: 0 12px 30px -12px rgba(139,92,246,.7);
# # }
# # [data-testid="stChatMessage"]:has([data-testid*="Assistant"]) {
# #   background: var(--glass); border: 1px solid var(--edge);
# #   border-radius: 20px 20px 20px 6px; margin-left: 0; margin-right: 18%; box-shadow: none;
# # }
# # [data-testid="stChatMessage"] p { color: #fff; line-height: 1.55; }

# # /* Empty state */
# # [data-testid="stAlert"] { background: transparent; border: 1px dashed var(--edge); border-radius: 18px; color: var(--muted); }

# # /* Voice recorder */
# # [data-testid="stAudioInput"] {
# #   border-radius: 22px; padding: .35rem; background: var(--glass); border: 1px solid var(--edge);
# #   animation: halo 3.6s ease-in-out infinite;
# # }
# # @keyframes halo {
# #   0%, 100% { box-shadow: 0 0 0 0 rgba(34,211,238,.0), 0 0 28px rgba(139,92,246,.25); }
# #   50%      { box-shadow: 0 0 0 6px rgba(34,211,238,.10), 0 0 46px rgba(34,211,238,.35); }
# # }
# # [data-testid="stAudioInput"] label p, .stTextArea label p { color: var(--muted) !important; font-size: .9rem; }
# # audio { width: 100%; border-radius: 14px; }

# # /* Text area */
# # .stTextArea [data-baseweb="textarea"],
# # .stTextArea [data-baseweb="base-input"] {
# #   background: rgba(10,8,32,.72) !important; border: 1px solid var(--edge) !important;
# #   border-radius: 18px !important; overflow: hidden; transition: border-color .2s, box-shadow .2s;
# # }
# # .stTextArea [data-baseweb="textarea"]:focus-within {
# #   border-color: var(--cyan) !important; box-shadow: 0 0 0 3px rgba(34,211,238,.28), 0 0 30px rgba(34,211,238,.25) !important;
# # }
# # .stTextArea textarea {
# #   background: transparent !important; color: #fff !important; -webkit-text-fill-color: #fff;
# #   padding: 1rem !important; font-size: 1rem; line-height: 1.5; caret-color: var(--cyan);
# # }
# # .stTextArea textarea::placeholder { color: #8e89bd !important; -webkit-text-fill-color: #8e89bd; opacity: 1; }

# # /* Audio recorder: dark inner bar instead of white */
# # [data-testid="stAudioInput"] div { background-color: transparent !important; }
# # [data-testid="stAudioInput"] > div:last-child, [data-testid="stAudioInput"] [data-baseweb] {
# #   background-color: rgba(10,8,32,.72) !important; border-radius: 16px !important;
# # }
# # [data-testid="stAudioInput"] span, [data-testid="stAudioInput"] p, [data-testid="stAudioInput"] code { color: #d9d4ff !important; }
# # [data-testid="stAudioInput"] svg { fill: var(--cyan) !important; color: var(--cyan) !important; }
# # [data-testid="stAudioInput"] button { background: rgba(255,255,255,.08) !important; border-radius: 12px !important; }

# # /* Buttons */
# # .stButton > button {
# #   border-radius: 16px; border: 1px solid var(--edge); background: var(--glass); color: var(--text);
# #   font-weight: 600; padding: .7rem 1.2rem; transition: transform .15s ease, box-shadow .15s ease;
# # }
# # .stButton > button:hover { transform: translateY(-2px); border-color: var(--cyan); color: #fff; }
# # .stButton > button[kind="primary"] {
# #   border: 0; font-size: 1.05rem; padding: .9rem 1.2rem;
# #   background: linear-gradient(95deg, var(--violet), var(--pink) 60%, #fb923c);
# #   box-shadow: 0 16px 40px -12px rgba(244,114,182,.75);
# # }
# # .stButton > button[kind="primary"]:hover { box-shadow: 0 20px 50px -10px rgba(244,114,182,.95); }
# # .stButton > button:focus-visible { outline: 3px solid var(--cyan); outline-offset: 2px; }

# # /* ---------- ANIMATION ---------- */

# # /* Headline: flowing gradient */
# # .hero h1 { background-size: 250% 100%; animation: flow 7s ease-in-out infinite alternate, rise .9s cubic-bezier(.2,.8,.2,1) both; }
# # @keyframes flow { from { background-position: 0% 50%; } to { background-position: 100% 50%; } }
# # @keyframes rise { from { opacity: 0; transform: translateY(28px); filter: blur(8px); } to { opacity: 1; transform: none; filter: none; } }
# # .hero p { animation: rise .9s .2s cubic-bezier(.2,.8,.2,1) both; }

# # /* Floating glow orbs */
# # .orb { position: fixed; z-index: 0; border-radius: 50%; pointer-events: none; filter: blur(2px); opacity: .75; }
# # .o1 { width: 18rem; height: 18rem; top: 8%;  left: -5rem;  background: radial-gradient(circle at 30% 30%, rgba(167,139,250,.9), transparent 70%); animation: float1 14s ease-in-out infinite; }
# # .o2 { width: 14rem; height: 14rem; top: 50%; right: -4rem; background: radial-gradient(circle at 30% 30%, rgba(34,211,238,.8), transparent 70%);  animation: float2 17s ease-in-out infinite; }
# # .o3 { width: 11rem; height: 11rem; bottom: 4%; left: 38%;  background: radial-gradient(circle at 30% 30%, rgba(244,114,182,.8), transparent 70%); animation: float3 12s ease-in-out infinite; }
# # @keyframes float1 { 0%,100% { transform: translate(0,0) scale(1); }   50% { transform: translate(70px,90px) scale(1.15); } }
# # @keyframes float2 { 0%,100% { transform: translate(0,0) scale(1); }   50% { transform: translate(-90px,-70px) scale(1.2); } }
# # @keyframes float3 { 0%,100% { transform: translate(0,0) scale(1); }   50% { transform: translate(60px,-80px) scale(.85); } }

# # /* Equalizer wave */
# # .wave { display: flex; align-items: center; gap: 6px; height: 46px; margin-top: 1.4rem; animation: rise .9s .4s both; }
# # .wave span { width: 5px; height: 100%; border-radius: 6px; background: linear-gradient(to top, var(--violet), var(--cyan)); transform-origin: center; animation: eq 1.1s ease-in-out infinite; }
# # .wave span:nth-child(odd)  { animation-duration: 1.4s; }
# # .wave span:nth-child(3n)   { animation-duration: .9s; background: linear-gradient(to top, var(--pink), var(--violet)); }
# # .wave span:nth-child(1)  { animation-delay: -.1s; } .wave span:nth-child(2)  { animation-delay: -.5s; }
# # .wave span:nth-child(3)  { animation-delay: -.9s; } .wave span:nth-child(4)  { animation-delay: -.3s; }
# # .wave span:nth-child(5)  { animation-delay: -.7s; } .wave span:nth-child(6)  { animation-delay: -.2s; }
# # .wave span:nth-child(7)  { animation-delay: -.6s; } .wave span:nth-child(8)  { animation-delay: -.4s; }
# # .wave span:nth-child(9)  { animation-delay: -.8s; } .wave span:nth-child(10) { animation-delay: -.15s; }
# # .wave span:nth-child(11) { animation-delay: -.55s; } .wave span:nth-child(12) { animation-delay: -.95s; }
# # .wave span:nth-child(13) { animation-delay: -.35s; } .wave span:nth-child(14) { animation-delay: -.75s; }
# # @keyframes eq { 0%,100% { transform: scaleY(.15); } 50% { transform: scaleY(1); } }

# # /* Panels slide in one after the other */
# # [data-testid="stHorizontalBlock"] > div { animation: rise .9s cubic-bezier(.2,.8,.2,1) both; }
# # [data-testid="stHorizontalBlock"] > div:nth-child(1) { animation-delay: .45s; }
# # [data-testid="stHorizontalBlock"] > div:nth-child(2) { animation-delay: .65s; }

# # /* Messages pop in */
# # @keyframes pop { 0% { opacity: 0; transform: translateY(18px) scale(.92); } 60% { transform: translateY(-3px) scale(1.02); } 100% { opacity: 1; transform: none; } }
# # [data-testid="stChatMessage"] { animation: pop .55s cubic-bezier(.2,.9,.3,1.2) both; }

# # /* Chat panel: slow breathing glow on its edge */
# # [data-testid="stVerticalBlockBorderWrapper"] { animation: breathe 6s ease-in-out infinite; }
# # @keyframes breathe {
# #   0%,100% { box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), 0 0 0 0 rgba(139,92,246,0), inset 0 1px 0 rgba(255,255,255,.12); }
# #   50%     { box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), 0 0 40px 0 rgba(139,92,246,.35), inset 0 1px 0 rgba(255,255,255,.12); }
# # }

# # /* Send button: moving gradient + light sweep + pulse */
# # .stButton > button[kind="primary"] {
# #   position: relative; overflow: hidden; background-size: 220% 100%;
# #   animation: slide 5s ease-in-out infinite alternate, pulse 2.8s ease-in-out infinite;
# # }
# # .stButton > button[kind="primary"]::after {
# #   content: ""; position: absolute; top: 0; bottom: 0; width: 45%; left: -60%;
# #   background: linear-gradient(100deg, transparent, rgba(255,255,255,.55), transparent);
# #   transform: skewX(-20deg); animation: sweep 3.4s ease-in-out infinite;
# # }
# # .stButton > button[kind="primary"]:active { transform: scale(.97); }
# # @keyframes slide { from { background-position: 0% 50%; } to { background-position: 100% 50%; } }
# # @keyframes sweep { 0% { left: -60%; } 55%,100% { left: 130%; } }
# # @keyframes pulse { 0%,100% { transform: scale(1); } 50% { transform: scale(1.015); } }

# # /* Button text: always readable, never cut off */
# # .stButton > button p { color: #fff !important; white-space: normal; overflow: visible; text-overflow: clip; line-height: 1.25; position: relative; z-index: 2; }
# # .stButton > button[kind="primary"] p { font-weight: 700; text-shadow: 0 1px 8px rgba(60,10,90,.55); }
# # .stButton > button[kind="primary"] {
# #   background-image: linear-gradient(95deg, #7c3aed, #db2777 55%, #ea580c);
# # }
# # .stButton > button[kind="primary"]::after { background: linear-gradient(100deg, transparent, rgba(255,255,255,.28), transparent); }

# # /* Starter buttons lift with a glow */
# # .stButton > button:not([kind="primary"]):hover { box-shadow: 0 10px 30px -10px rgba(34,211,238,.6); }

# # @media (prefers-reduced-motion: reduce) {
# #   *, *::before, *::after { animation: none !important; transition: none !important; }
# # }
# # </style>
# # """,
# #     unsafe_allow_html=True,
# # )

# # st.markdown(
# #     """
# # <div class="orb o1"></div><div class="orb o2"></div><div class="orb o3"></div>
# # <div class="hero">
# #   <h1>Speak it. Write it.<br>Say it better.</h1>
# #   <p>Your personal English tutor. Record your voice or type a message, then refine it before you send.</p>
# #   <div class="wave" aria-hidden="true">
# #     <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
# #     <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
# #   </div>
# # </div>
# # """,
# #     unsafe_allow_html=True,
# # )

# # # --------------------------------------------------
# # # SESSION STATE
# # # --------------------------------------------------

# # if "messages" not in st.session_state:
# #     st.session_state.messages = []

# # if "draft" not in st.session_state:
# #     st.session_state.draft = ""
# # if "selected_instruction" not in st.session_state:
# #     st.session_state.selected_instruction = ""

# # if "last_transcribed_audio_hash" not in st.session_state:
# #     st.session_state.last_transcribed_audio_hash = None

# # # Initialize the Tutor database and create one persistent conversation
# # # session for this Streamlit browser session.
# # if "tutor_session_id" not in st.session_state:
# #     tutor.init_db()
# #     st.session_state.tutor_session_id = tutor.create_conversation_session()


# # def send_message():
# #     text = st.session_state.draft.strip()

# #     if not text:
# #         return

# #     # Show the learner's exact final text in the conversation.
# #     st.session_state.messages.append({
# #         "role": "user",
# #         "content": text,
# #     })

# #     try:
# #         # Send the edited transcription directly to the existing Tutor pipeline.
# #         with st.spinner("Tutor is thinking..."):
# #             answer = tutor.main(
# #                 user_message=text,
# #                 session_id=st.session_state.tutor_session_id,
# #             )

# #         if answer:
# #             st.session_state.messages.append({
# #                 "role": "assistant",
# #                 "content": answer,
# #             })
# #             # Clear the editor only after Tutor returns a response.
# #             st.session_state.draft = ""
# #         else:
# #             st.session_state.messages.append({
# #                 "role": "assistant",
# #                 "content": (
# #                     "Tutor did not return a response. "
# #                     "Your text is still in the editor so you can retry."
# #                 ),
# #             })

# #     except Exception as error:
# #         st.session_state.messages.append({
# #             "role": "assistant",
# #             "content": f"Tutor error: {error}. Your text is still in the editor.",
# #         })


# # def use_starter(text):
# #     st.session_state.selected_instruction = text


# # # --------------------------------------------------
# # # LAYOUT
# # # --------------------------------------------------

# # left, right = st.columns([1.35, 1], gap="large")

# # # --------------------------------------------------
# # # CONVERSATION DISPLAY
# # # --------------------------------------------------

# # with left:
# #     st.subheader("Conversation")
# #     chat_container = st.container(height=520, border=True)

# #     with chat_container:
# #         if not st.session_state.messages:
# #             st.info("Nothing here yet. Record or type a message to start.")
# #         for message in st.session_state.messages:
# #             with st.chat_message(message["role"]):
# #                 st.markdown(message["content"])

# # # --------------------------------------------------
# # # VOICE + MESSAGE EDITOR
# # # --------------------------------------------------

# # # with right:
# # #     st.subheader("Voice input")
# # #     audio_data = st.audio_input("Tap the mic and speak", key="voice_recording")

# # #     if audio_data is not None:
# # #         st.audio(audio_data)
# # #         st.info("Recording received. Whisper transcription will be connected in the next stage.")

# # #     st.subheader("Your message")
# # #     st.text_area(
# # #         "Write your message or edit your transcription here:",
# # #         key="draft",
# # #         height=140,
# # #         placeholder="Type your English message...",
# # #     )

# # #     starters = [
# # #         "Practice small talk",
# # #         "Correct my grammar",
# # #     ]
# # #     c1, c2 = st.columns(2)
# # #     for col, s in zip((c1, c2), starters):
# # #         col.button(s, key=f"starter_{s}", on_click=use_starter, args=(s,), use_container_width=True)

# # #     st.button(
# # #         "Send message",
# # #         type="primary",
# # #         use_container_width=True,
# # #         on_click=send_message,
# # #     )

# # # --------------------------------------------------
# # # VOICE + MESSAGE EDITOR
# # # --------------------------------------------------

# # with right:

# #     st.subheader("Voice input")

# #     audio_data = st.audio_input(
# #         "Tap the mic and speak",
# #         key="voice_recording"
# #     )

# #     if audio_data is not None:

# #         audio_bytes = audio_data.getvalue()

# #         # Identify this recording to avoid transcribing it again
# #         audio_hash = hashlib.sha256(audio_bytes).hexdigest()

# #         if audio_hash != st.session_state.last_transcribed_audio_hash:

# #             st.audio(audio_data)

# #             with st.spinner("Transcribing your voice with Whisper..."):

# #                 try:
# #                     # Save the browser recording as a WAV file
# #                     folder = Path("audio_recordings")
# #                     folder.mkdir(parents=True, exist_ok=True)

# #                     filename = datetime.now().strftime(
# #                         "recording_%Y%m%d_%H%M%S_%f.wav"
# #                     )

# #                     audio_path = folder / filename

# #                     audio_path.write_bytes(audio_bytes)

# #                     # Load the existing Whisper model
# #                     speech_model = load_speech_model()

# #                     # Convert audio into text
# #                     transcription = speech_model.transcribe(
# #                         str(audio_path)
# #                     )

# #                     # Populate the editable text box
# #                     st.session_state.draft = transcription

# #                     # Mark this recording as processed
# #                     st.session_state.last_transcribed_audio_hash = audio_hash

# #                     st.success("Transcription completed!")

# #                 except Exception as e:
# #                     st.error(f"Transcription failed: {e}")

# #         else:
# #             st.audio(audio_data)

# #     st.subheader("Your message")

# #     st.text_area(
# #         "Write your message or edit your transcription here:",
# #         key="draft",
# #         height=140,
# #         placeholder="Type your English message...",
# #     )

# #     starters = [
# #         "Practice small talk",
# #         "Correct my grammar",
# #     ]

# #     c1, c2 = st.columns(2)

# #     for col, s in zip((c1, c2), starters):
# #         col.button(
# #             s,
# #             key=f"starter_{s}",
# #             on_click=use_starter,
# #             args=(s,),
# #             use_container_width=True
# #         )

# #     st.button(
# #         "Send message",
# #         type="primary",
# #         use_container_width=True,
# #         on_click=send_message,
# #     )


# # import streamlit as st
# # import hashlib
# # from pathlib import Path
# # from datetime import datetime

# # import tutor
# # from speech_to_text import SpeechToText
# # from tts import generate_speech


# # @st.cache_resource
# # def load_speech_model():
# #     return SpeechToText(model_name="tiny")


# # # --------------------------------------------------
# # # PAGE CONFIGURATION
# # # --------------------------------------------------

# # st.set_page_config(page_title="English Tutor", page_icon="🎓", layout="wide")


# # # --------------------------------------------------
# # # THEME (CSS)
# # # --------------------------------------------------

# # st.markdown(
# #     """
# # <style>
# # @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap');

# # :root {
# #   --ink: #0d0b24;
# #   --glass: rgba(255,255,255,.06);
# #   --edge: rgba(255,255,255,.14);
# #   --text: #f2f0ff;
# #   --muted: #a9a4d4;
# #   --violet: #8b5cf6;
# #   --pink: #f472b6;
# #   --cyan: #22d3ee;
# # }

# # html, body, .stApp, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; color: var(--text); }
# # header[data-testid="stHeader"] { background: transparent; }
# # #MainMenu, footer { visibility: hidden; }
# # .block-container { max-width: 1180px; padding-top: 2.2rem; }

# # /* Aurora backdrop */
# # .stApp {
# #   background:
# #     radial-gradient(60rem 40rem at 10% -10%, rgba(139,92,246,.55), transparent 60%),
# #     radial-gradient(50rem 36rem at 100% 10%, rgba(34,211,238,.28), transparent 60%),
# #     radial-gradient(46rem 34rem at 60% 110%, rgba(244,114,182,.34), transparent 60%),
# #     var(--ink);
# #   background-attachment: fixed;
# # }
# # .stApp::before {
# #   content: ""; position: fixed; inset: -20%; z-index: 0; pointer-events: none;
# #   background: conic-gradient(from 0deg at 50% 50%, rgba(139,92,246,.18), rgba(34,211,238,.12), rgba(244,114,182,.18), rgba(139,92,246,.18));
# #   filter: blur(90px); animation: drift 38s linear infinite;
# # }
# # @keyframes drift { to { transform: rotate(360deg); } }
# # .block-container { position: relative; z-index: 1; }

# # /* Hero */
# # .hero { text-align: left; margin-bottom: 1.6rem; }
# # .hero h1 {
# #   font-family: 'Fraunces', serif; font-weight: 700; font-size: clamp(2.4rem, 6vw, 4.2rem);
# #   line-height: 1.02; margin: 0; letter-spacing: -.02em;
# #   background: linear-gradient(95deg, #fff 10%, #c4b5fd 45%, #f9a8d4 80%);
# #   -webkit-background-clip: text; background-clip: text; color: transparent;
# # }
# # .hero p { color: var(--muted); font-size: 1.1rem; margin: .7rem 0 0; max-width: 34rem; }

# # /* Panel titles */
# # h3, [data-testid="stSubheader"] { font-family: 'Fraunces', serif !important; font-weight: 500 !important; color: var(--text) !important; letter-spacing: -.01em; }

# # /* Glass chat panel */
# # [data-testid="stVerticalBlockBorderWrapper"] {
# #   background: var(--glass); border: 1px solid var(--edge) !important; border-radius: 26px !important;
# #   backdrop-filter: blur(22px) saturate(140%); -webkit-backdrop-filter: blur(22px) saturate(140%);
# #   box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), inset 0 1px 0 rgba(255,255,255,.12);
# # }

# # /* Messages */
# # [data-testid="stChatMessage"] {
# #   background: linear-gradient(135deg, rgba(139,92,246,.85), rgba(244,114,182,.75));
# #   border-radius: 20px 20px 6px 20px; padding: .9rem 1.1rem; margin-left: 18%;
# #   box-shadow: 0 12px 30px -12px rgba(139,92,246,.7);
# # }
# # [data-testid="stChatMessage"]:has([data-testid*="Assistant"]) {
# #   background: var(--glass); border: 1px solid var(--edge);
# #   border-radius: 20px 20px 20px 6px; margin-left: 0; margin-right: 18%; box-shadow: none;
# # }
# # [data-testid="stChatMessage"] p { color: #fff; line-height: 1.55; }

# # /* Empty state */
# # [data-testid="stAlert"] { background: transparent; border: 1px dashed var(--edge); border-radius: 18px; color: var(--muted); }

# # /* Voice recorder */
# # [data-testid="stAudioInput"] {
# #   border-radius: 22px; padding: .35rem; background: var(--glass); border: 1px solid var(--edge);
# #   animation: halo 3.6s ease-in-out infinite;
# # }
# # @keyframes halo {
# #   0%, 100% { box-shadow: 0 0 0 0 rgba(34,211,238,.0), 0 0 28px rgba(139,92,246,.25); }
# #   50%      { box-shadow: 0 0 0 6px rgba(34,211,238,.10), 0 0 46px rgba(34,211,238,.35); }
# # }
# # [data-testid="stAudioInput"] label p, .stTextArea label p { color: var(--muted) !important; font-size: .9rem; }
# # audio { width: 100%; border-radius: 14px; }

# # /* Text area */
# # .stTextArea [data-baseweb="textarea"],
# # .stTextArea [data-baseweb="base-input"] {
# #   background: rgba(10,8,32,.72) !important; border: 1px solid var(--edge) !important;
# #   border-radius: 18px !important; overflow: hidden; transition: border-color .2s, box-shadow .2s;
# # }
# # .stTextArea [data-baseweb="textarea"]:focus-within {
# #   border-color: var(--cyan) !important; box-shadow: 0 0 0 3px rgba(34,211,238,.28), 0 0 30px rgba(34,211,238,.25) !important;
# # }
# # .stTextArea textarea {
# #   background: transparent !important; color: #fff !important; -webkit-text-fill-color: #fff;
# #   padding: 1rem !important; font-size: 1rem; line-height: 1.5; caret-color: var(--cyan);
# # }
# # .stTextArea textarea::placeholder { color: #8e89bd !important; -webkit-text-fill-color: #8e89bd; opacity: 1; }

# # /* Audio recorder: dark inner bar */
# # [data-testid="stAudioInput"] div { background-color: transparent !important; }
# # [data-testid="stAudioInput"] > div:last-child, [data-testid="stAudioInput"] [data-baseweb] {
# #   background-color: rgba(10,8,32,.72) !important; border-radius: 16px !important;
# # }
# # [data-testid="stAudioInput"] span, [data-testid="stAudioInput"] p, [data-testid="stAudioInput"] code { color: #d9d4ff !important; }
# # [data-testid="stAudioInput"] svg { fill: var(--cyan) !important; color: var(--cyan) !important; }
# # [data-testid="stAudioInput"] button { background: rgba(255,255,255,.08) !important; border-radius: 12px !important; }

# # /* Buttons */
# # .stButton > button {
# #   border-radius: 16px; border: 1px solid var(--edge); background: var(--glass); color: var(--text);
# #   font-weight: 600; padding: .7rem 1.2rem; transition: transform .15s ease, box-shadow .15s ease;
# # }
# # .stButton > button:hover { transform: translateY(-2px); border-color: var(--cyan); color: #fff; }
# # .stButton > button[kind="primary"] {
# #   border: 0; font-size: 1.05rem; padding: .9rem 1.2rem;
# #   background: linear-gradient(95deg, var(--violet), var(--pink) 60%, #fb923c);
# #   box-shadow: 0 16px 40px -12px rgba(244,114,182,.75);
# # }
# # .stButton > button[kind="primary"]:hover { box-shadow: 0 20px 50px -10px rgba(244,114,182,.95); }
# # .stButton > button:focus-visible { outline: 3px solid var(--cyan); outline-offset: 2px; }

# # /* Animations */
# # .hero h1 { background-size: 250% 100%; animation: flow 7s ease-in-out infinite alternate, rise .9s cubic-bezier(.2,.8,.2,1) both; }
# # @keyframes flow { from { background-position: 0% 50%; } to { background-position: 100% 50%; } }
# # @keyframes rise { from { opacity: 0; transform: translateY(28px); filter: blur(8px); } to { opacity: 1; transform: none; filter: none; } }
# # .hero p { animation: rise .9s .2s cubic-bezier(.2,.8,.2,1) both; }
# # .orb { position: fixed; z-index: 0; border-radius: 50%; pointer-events: none; filter: blur(2px); opacity: .75; }
# # .o1 { width: 18rem; height: 18rem; top: 8%; left: -5rem; background: radial-gradient(circle at 30% 30%, rgba(167,139,250,.9), transparent 70%); animation: float1 14s ease-in-out infinite; }
# # .o2 { width: 14rem; height: 14rem; top: 50%; right: -4rem; background: radial-gradient(circle at 30% 30%, rgba(34,211,238,.8), transparent 70%); animation: float2 17s ease-in-out infinite; }
# # .o3 { width: 11rem; height: 11rem; bottom: 4%; left: 38%; background: radial-gradient(circle at 30% 30%, rgba(244,114,182,.8), transparent 70%); animation: float3 12s ease-in-out infinite; }
# # @keyframes float1 { 0%,100% { transform: translate(0,0) scale(1); } 50% { transform: translate(70px,90px) scale(1.15); } }
# # @keyframes float2 { 0%,100% { transform: translate(0,0) scale(1); } 50% { transform: translate(-90px,-70px) scale(1.2); } }
# # @keyframes float3 { 0%,100% { transform: translate(0,0) scale(1); } 50% { transform: translate(60px,-80px) scale(.85); } }
# # .wave { display: flex; align-items: center; gap: 6px; height: 46px; margin-top: 1.4rem; animation: rise .9s .4s both; }
# # .wave span { width: 5px; height: 100%; border-radius: 6px; background: linear-gradient(to top, var(--violet), var(--cyan)); transform-origin: center; animation: eq 1.1s ease-in-out infinite; }
# # .wave span:nth-child(odd) { animation-duration: 1.4s; }
# # .wave span:nth-child(3n) { animation-duration: .9s; background: linear-gradient(to top, var(--pink), var(--violet)); }
# # .wave span:nth-child(1) { animation-delay: -.1s; } .wave span:nth-child(2) { animation-delay: -.5s; }
# # .wave span:nth-child(3) { animation-delay: -.9s; } .wave span:nth-child(4) { animation-delay: -.3s; }
# # .wave span:nth-child(5) { animation-delay: -.7s; } .wave span:nth-child(6) { animation-delay: -.2s; }
# # .wave span:nth-child(7) { animation-delay: -.6s; } .wave span:nth-child(8) { animation-delay: -.4s; }
# # .wave span:nth-child(9) { animation-delay: -.8s; } .wave span:nth-child(10) { animation-delay: -.15s; }
# # .wave span:nth-child(11) { animation-delay: -.55s; } .wave span:nth-child(12) { animation-delay: -.95s; }
# # .wave span:nth-child(13) { animation-delay: -.35s; } .wave span:nth-child(14) { animation-delay: -.75s; }
# # @keyframes eq { 0%,100% { transform: scaleY(.15); } 50% { transform: scaleY(1); } }
# # [data-testid="stHorizontalBlock"] > div { animation: rise .9s cubic-bezier(.2,.8,.2,1) both; }
# # [data-testid="stHorizontalBlock"] > div:nth-child(1) { animation-delay: .45s; }
# # [data-testid="stHorizontalBlock"] > div:nth-child(2) { animation-delay: .65s; }
# # @keyframes pop { 0% { opacity: 0; transform: translateY(18px) scale(.92); } 60% { transform: translateY(-3px) scale(1.02); } 100% { opacity: 1; transform: none; } }
# # [data-testid="stChatMessage"] { animation: pop .55s cubic-bezier(.2,.9,.3,1.2) both; }
# # [data-testid="stVerticalBlockBorderWrapper"] { animation: breathe 6s ease-in-out infinite; }
# # @keyframes breathe {
# #   0%,100% { box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), 0 0 0 0 rgba(139,92,246,0), inset 0 1px 0 rgba(255,255,255,.12); }
# #   50% { box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), 0 0 40px 0 rgba(139,92,246,.35), inset 0 1px 0 rgba(255,255,255,.12); }
# # }
# # .stButton > button[kind="primary"] {
# #   position: relative; overflow: hidden; background-size: 220% 100%;
# #   animation: slide 5s ease-in-out infinite alternate, pulse 2.8s ease-in-out infinite;
# # }
# # .stButton > button[kind="primary"]::after {
# #   content: ""; position: absolute; top: 0; bottom: 0; width: 45%; left: -60%;
# #   background: linear-gradient(100deg, transparent, rgba(255,255,255,.55), transparent);
# #   transform: skewX(-20deg); animation: sweep 3.4s ease-in-out infinite;
# # }
# # .stButton > button[kind="primary"]:active { transform: scale(.97); }
# # @keyframes slide { from { background-position: 0% 50%; } to { background-position: 100% 50%; } }
# # @keyframes sweep { 0% { left: -60%; } 55%,100% { left: 130%; } }
# # @keyframes pulse { 0%,100% { transform: scale(1); } 50% { transform: scale(1.015); } }
# # .stButton > button p { color: #fff !important; white-space: normal; overflow: visible; text-overflow: clip; line-height: 1.25; position: relative; z-index: 2; }
# # .stButton > button[kind="primary"] p { font-weight: 700; text-shadow: 0 1px 8px rgba(60,10,90,.55); }
# # .stButton > button[kind="primary"] { background-image: linear-gradient(95deg, #7c3aed, #db2777 55%, #ea580c); }
# # .stButton > button[kind="primary"]::after { background: linear-gradient(100deg, transparent, rgba(255,255,255,.28), transparent); }
# # .stButton > button:not([kind="primary"]):hover { box-shadow: 0 10px 30px -10px rgba(34,211,238,.6); }
# # @media (prefers-reduced-motion: reduce) {
# #   *, *::before, *::after { animation: none !important; transition: none !important; }
# # }
# # </style>
# # """,
# #     unsafe_allow_html=True,
# # )

# # st.markdown(
# #     """
# # <div class="orb o1"></div><div class="orb o2"></div><div class="orb o3"></div>
# # <div class="hero">
# #   <h1>Speak it. Write it.<br>Say it better.</h1>
# #   <p>Your personal English tutor. Record your voice or type a message, then refine it before you send.</p>
# #   <div class="wave" aria-hidden="true">
# #     <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
# #     <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
# #   </div>
# # </div>
# # """,
# #     unsafe_allow_html=True,
# # )


# # # --------------------------------------------------
# # # SESSION STATE
# # # --------------------------------------------------

# # if "messages" not in st.session_state:
# #     st.session_state.messages = []

# # if "draft" not in st.session_state:
# #     st.session_state.draft = ""

# # if "selected_instruction" not in st.session_state:
# #     st.session_state.selected_instruction = ""

# # if "last_transcribed_audio_hash" not in st.session_state:
# #     st.session_state.last_transcribed_audio_hash = None

# # if "tutor_session_id" not in st.session_state:
# #     tutor.init_db()
# #     st.session_state.tutor_session_id = tutor.create_conversation_session()


# # def prepare_speech_text(answer):
# #     """
# #     Remove standalone section headings before sending the tutor's answer to TTS.
# #     Keep the actual correction, explanation, and answer content.
# #     """
# #     if not isinstance(answer, str):
# #         answer = str(answer)

# #     headings_to_skip = {
# #         "english correction",
# #         "why / more natural english",
# #         "answer",
# #     }

# #     cleaned_lines = []
# #     for line in answer.splitlines():
# #         if line.strip().rstrip(":").strip().lower() in headings_to_skip:
# #             continue
# #         cleaned_lines.append(line)

# #     return "\n".join(cleaned_lines).strip()


# # def send_message():
# #     text = st.session_state.draft.strip()

# #     if not text:
# #         return

# #     # Show the learner's exact final text in the conversation.
# #     st.session_state.messages.append({
# #         "role": "user",
# #         "content": text,
# #     })

# #     try:
# #         # Send the edited transcription or typed text through the existing Tutor pipeline.
# #         with st.spinner("Tutor is thinking..."):
# #             answer = tutor.main(
# #                 user_message=text,
# #                 session_id=st.session_state.tutor_session_id,
# #             )

# #         if answer:
# #             assistant_message = {
# #                 "role": "assistant",
# #                 "content": answer,
# #                 "audio_path": None,
# #                 "tts_error": None,
# #             }

# #             # Generate spoken audio without allowing a TTS failure to
# #             # discard the tutor's written answer.
# #             speech_text = prepare_speech_text(answer)

# #             if speech_text:
# #                 try:
# #                     with st.spinner("Your tutor is preparing her voice..."):
# #                         audio_path = generate_speech(speech_text)

# #                     if audio_path:
# #                         assistant_message["audio_path"] = str(audio_path)
# #                     else:
# #                         assistant_message["tts_error"] = (
# #                             "The tutor replied, but the speech engine did not return an audio file."
# #                         )

# #                 except Exception as tts_error:
# #                     assistant_message["tts_error"] = (
# #                         f"The tutor replied in text, but speech generation failed: {tts_error}"
# #                     )

# #             st.session_state.messages.append(assistant_message)

# #             # Clear the editor only after Tutor returns a response.
# #             st.session_state.draft = ""

# #         else:
# #             st.session_state.messages.append({
# #                 "role": "assistant",
# #                 "content": (
# #                     "Tutor did not return a response. "
# #                     "Your text is still in the editor so you can retry."
# #                 ),
# #                 "audio_path": None,
# #             })

# #     except Exception as error:
# #         st.session_state.messages.append({
# #             "role": "assistant",
# #             "content": f"Tutor error: {error}. Your text is still in the editor.",
# #             "audio_path": None,
# #         })


# # def use_starter(text):
# #     st.session_state.selected_instruction = text
# #     st.session_state.draft = text


# # # --------------------------------------------------
# # # LAYOUT
# # # --------------------------------------------------

# # left, right = st.columns([1.35, 1], gap="large")


# # # --------------------------------------------------
# # # CONVERSATION DISPLAY
# # # --------------------------------------------------

# # with left:
# #     st.subheader("Conversation")
# #     chat_container = st.container(height=520, border=True)

# #     with chat_container:
# #         if not st.session_state.messages:
# #             st.info("Nothing here yet. Record or type a message to start.")

# #         for message in st.session_state.messages:
# #             with st.chat_message(message["role"]):
# #                 st.markdown(message["content"])

# #                 # Display audio directly beneath the tutor's written response.
# #                 audio_path = message.get("audio_path")
# #                 if message["role"] == "assistant" and audio_path:
# #                     try:
# #                         audio_file = Path(audio_path)
# #                         if audio_file.is_file():
# #                             st.audio(str(audio_file), format="audio/mp3")
# #                         else:
# #                             st.warning(
# #                                 "The tutor's audio file is no longer available. "
# #                                 "The written response is still here."
# #                             )
# #                     except Exception as audio_error:
# #                         st.warning(f"Could not load the tutor's audio: {audio_error}")

# #                 tts_error = message.get("tts_error")
# #                 if message["role"] == "assistant" and tts_error:
# #                     st.caption(tts_error)


# # # --------------------------------------------------
# # # VOICE + MESSAGE EDITOR
# # # --------------------------------------------------

# # with right:
# #     st.subheader("Voice input")

# #     audio_data = st.audio_input(
# #         "Tap the mic and speak",
# #         key="voice_recording"
# #     )

# #     if audio_data is not None:
# #         audio_bytes = audio_data.getvalue()

# #         # Identify this recording to avoid transcribing it again.
# #         audio_hash = hashlib.sha256(audio_bytes).hexdigest()

# #         if audio_hash != st.session_state.last_transcribed_audio_hash:
# #             st.audio(audio_data)

# #             with st.spinner("Transcribing your voice with Whisper..."):
# #                 try:
# #                     folder = Path("audio_recordings")
# #                     folder.mkdir(parents=True, exist_ok=True)

# #                     filename = datetime.now().strftime(
# #                         "recording_%Y%m%d_%H%M%S_%f.wav"
# #                     )

# #                     audio_path = folder / filename
# #                     audio_path.write_bytes(audio_bytes)

# #                     speech_model = load_speech_model()
# #                     transcription = speech_model.transcribe(str(audio_path))

# #                     # Populate the editable text box.
# #                     st.session_state.draft = transcription

# #                     # Mark this recording as processed.
# #                     st.session_state.last_transcribed_audio_hash = audio_hash

# #                     st.success("Transcription completed!")

# #                 except Exception as error:
# #                     st.error(f"Transcription failed: {error}")

# #         else:
# #             st.audio(audio_data)

# #     st.subheader("Your message")

# #     st.text_area(
# #         "Write your message or edit your transcription here:",
# #         key="draft",
# #         height=140,
# #         placeholder="Type your English message...",
# #     )

# #     starters = [
# #         "Practice small talk",
# #         "Correct my grammar",
# #     ]

# #     c1, c2 = st.columns(2)

# #     for col, starter in zip((c1, c2), starters):
# #         col.button(
# #             starter,
# #             key=f"starter_{starter}",
# #             on_click=use_starter,
# #             args=(starter,),
# #             use_container_width=True
# #         )

# #     st.button(
# #         "Send message",
# #         type="primary",
# #         use_container_width=True,
# #         on_click=send_message,
# #     )


# # 12/12/2026
# # import difflib
# # import hashlib
# # import html
# # import re
# # from datetime import datetime
# # from pathlib import Path

# # import streamlit as st

# # import tutor
# # from avatar import render_avatar
# # from speech_to_text import SpeechToText
# # from tts import generate_speech

# # AVATAR_PATH = Path(__file__).parent / "tutor_avatar.png"


# # @st.cache_resource
# # def load_speech_model():
# #     return SpeechToText(model_name="tiny")


# # # --------------------------------------------------
# # # PAGE + THEME
# # # --------------------------------------------------

# # st.set_page_config(page_title="English Tutor", page_icon="🎓", layout="wide")

# # st.markdown(
# #     """
# # <style>
# # @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
# # :root { --cyan:#22d3ee; --pink:#f472b6; --card:#1a1a2e; --edge:rgba(255,255,255,.08); --muted:#9c9cba; }

# # html, body, .stApp, [class*="css"] { font-family:'Inter',system-ui,sans-serif; color:#f2f0ff; }
# # .stApp { background: radial-gradient(60rem 34rem at 50% 28%, rgba(34,211,238,.07), transparent 65%), #080818; }
# # header[data-testid="stHeader"] { background:transparent; }
# # #MainMenu, footer { visibility:hidden; }
# # .block-container { max-width:1180px; padding-top:2.4rem; padding-bottom:4rem; }

# # /* HUD cards */
# # .hud-card { background:var(--card); border:1px solid var(--edge); border-radius:16px; padding:15px 20px; margin-bottom:14px; }
# # .hud-label { font-size:12.5px; color:var(--muted); letter-spacing:.03em; text-transform:uppercase; margin-bottom:6px; }
# # .hud-value { font-size:16px; font-weight:500; line-height:1.4; }
# # .hud-value .old { color:var(--pink); font-weight:600; }
# # .hud-value .new { color:var(--cyan); font-weight:600; }
# # .hud-muted { color:var(--muted); }
# # .hud-score .num { font-size:40px; font-weight:600; color:var(--cyan); line-height:1.1; }
# # .hud-score .sub { font-size:14px; margin:2px 0 12px; }
# # .hud-bar { height:8px; border-radius:99px; background:rgba(255,255,255,.1); overflow:hidden; }
# # .hud-bar > div { height:100%; border-radius:99px; background:linear-gradient(90deg,#22d3ee,#38bdf8); }
# # .caption { text-align:center; font-size:20px; line-height:1.45; min-height:3rem; padding:0 1rem; margin-top:-.6rem; }


# # /* Bottom bar */
# # .st-key-hudbar {
# #     max-width: 760px;
# #     margin: 1.2rem auto 0;
# # }

# # /* Text input: all internal layers */
# # .st-key-hudbar [data-testid="stTextInput"],
# # .st-key-hudbar [data-baseweb="input"],
# # .st-key-hudbar [data-baseweb="base-input"],
# # .st-key-hudbar [data-baseweb="input"] > div {
# #     background-color: #0b1625 !important;
# #     border: 1px solid rgba(34, 211, 238, .35) !important;
# #     border-radius: 16px !important;
# #     box-shadow: none !important;
# # }

# # /* Actual typed text */
# # .st-key-hudbar input,
# # .st-key-hudbar input[type="text"] {
# #     background-color: #0b1625 !important;
# #     color: #e6faff !important;
# #     -webkit-text-fill-color: #e6faff !important;
# #     caret-color: #22d3ee !important;
# #     padding: .95rem 1rem !important;
# #     border: none !important;
# # }

# # /* Placeholder */
# # .st-key-hudbar input::placeholder {
# #     color: #829bad !important;
# #     -webkit-text-fill-color: #829bad !important;
# #     opacity: 1 !important;
# # }

# # /* Focus */
# # .st-key-hudbar [data-baseweb="input"]:focus-within,
# # .st-key-hudbar [data-baseweb="base-input"]:focus-within {
# #     border-color: #22d3ee !important;
# #     box-shadow: 0 0 0 3px rgba(34, 211, 238, .18) !important;
# # }

# # /* Text input label */
# # .st-key-hudbar label {
# #     color: #d9f7ff !important;
# # }

# # /* Voice recorder */
# # [data-testid="stAudioInput"] {
# #     background: transparent !important;
# #     border: 0 !important;
# #     padding: 0 !important;
# # }

# # [data-testid="stAudioInput"] > div {
# #     background: #0c1f2b !important;
# #     border: 1px solid rgba(34, 211, 238, .45) !important;
# #     border-radius: 999px !important;
# # }

# # [data-testid="stAudioInput"] button {
# #     background: #22d3ee !important;
# #     border-radius: 50% !important;
# # }

# # [data-testid="stAudioInput"] span,
# # [data-testid="stAudioInput"] p {
# #     color: #bdefff !important;
# # }

# # /* Buttons */
# # .stButton > button {
# #     border-radius: 16px;
# #     border: 1px solid rgba(255,255,255,.08);
# #     background: rgba(255,255,255,.05);
# #     color: #f2f0ff !important;
# #     font-weight: 600;
# # }

# # .stButton > button:hover {
# #     border-color: #22d3ee !important;
# #     color: #fff !important;
# # }

# # .stButton > button[kind="primary"] {
# #     border: 0;
# #     padding: .85rem 1rem;
# #     background: linear-gradient(95deg,#7c3aed,#db2777) !important;
# #     box-shadow: 0 12px 30px -12px rgba(219,39,119,.8);
# # }

# # .stButton > button p {
# #     color: #fff !important;
# #     font-weight: 600;
# # }
# # /* Voice recorder, compact cyan pill */
# # [data-testid="stAudioInput"] { background:transparent; border:0; padding:0; }
# # [data-testid="stAudioInput"] > div { background:#0c1f2b !important; border:1px solid rgba(34,211,238,.45) !important; border-radius:999px !important; }
# # [data-testid="stAudioInput"] button { background:var(--cyan) !important; border-radius:50% !important; }
# # [data-testid="stAudioInput"] button svg { fill:#04202a !important; color:#04202a !important; }
# # [data-testid="stAudioInput"] span, [data-testid="stAudioInput"] p { color:#bdefff !important; }

# # /* Buttons */
# # .stButton > button { border-radius:16px; border:1px solid var(--edge); background:rgba(255,255,255,.05); color:#f2f0ff; font-weight:600; }
# # .stButton > button:hover { border-color:var(--cyan); color:#fff; }
# # .stButton > button[kind="primary"] { border:0; padding:.85rem 1rem; background:linear-gradient(95deg,#7c3aed,#db2777); box-shadow:0 12px 30px -12px rgba(219,39,119,.8); }
# # .stButton > button p { color:#fff !important; font-weight:600; }
# # .chips { max-width:760px; margin:.6rem auto 0; }

# # [data-testid="stExpander"] { background:var(--card); border:1px solid var(--edge); border-radius:16px; margin-top:2rem; }
# # [data-testid="stChatMessage"] { background:rgba(255,255,255,.04); border-radius:14px; }
# # </style>
# # """,
# #     unsafe_allow_html=True,
# # )


# # # --------------------------------------------------
# # # SESSION STATE
# # # --------------------------------------------------

# # if "messages" not in st.session_state:
# #     st.session_state.messages = []

# # if "draft" not in st.session_state:
# #     st.session_state.draft = ""

# # if "selected_instruction" not in st.session_state:
# #     st.session_state.selected_instruction = ""

# # if "last_transcribed_audio_hash" not in st.session_state:
# #     st.session_state.last_transcribed_audio_hash = None

# # # Pronunciation score (0-100). Nothing computes it yet; set it from your own scorer.
# # if "pron_score" not in st.session_state:
# #     st.session_state.pron_score = None

# # if "tutor_session_id" not in st.session_state:
# #     tutor.init_db()
# #     st.session_state.tutor_session_id = tutor.create_conversation_session()


# # # --------------------------------------------------
# # # LOGIC (unchanged)
# # # --------------------------------------------------

# # def prepare_speech_text(answer):
# #     """
# #     Remove standalone section headings before sending the tutor's answer to TTS.
# #     Keep the actual correction, explanation, and answer content.
# #     """
# #     if not isinstance(answer, str):
# #         answer = str(answer)

# #     headings_to_skip = {
# #         "english correction",
# #         "why / more natural english",
# #         "answer",
# #     }

# #     cleaned_lines = []
# #     for line in answer.splitlines():
# #         if line.strip().rstrip(":").strip().lower() in headings_to_skip:
# #             continue
# #         cleaned_lines.append(line)

# #     return "\n".join(cleaned_lines).strip()


# # def send_message():
# #     text = st.session_state.draft.strip()

# #     if not text:
# #         return

# #     st.session_state.messages.append({
# #         "role": "user",
# #         "content": text,
# #     })

# #     try:
# #         with st.spinner("Tutor is thinking..."):
# #             answer = tutor.main(
# #                 user_message=text,
# #                 session_id=st.session_state.tutor_session_id,
# #             )

# #         if answer:
# #             assistant_message = {
# #                 "role": "assistant",
# #                 "content": answer,
# #                 "audio_path": None,
# #                 "tts_error": None,
# #                 "user_text": text,  # used by the Correction card
# #             }

# #             speech_text = prepare_speech_text(answer)

# #             if speech_text:
# #                 try:
# #                     # with st.spinner("Your tutor is preparing her voice..."):
# #                     #     audio_path = generate_speech(speech_text)
# #                     with st.spinner("JARVIS is preparing his voice..."):

# #                         audio_folder = Path(__file__).parent / "generated_audio"
# #                         audio_folder.mkdir(parents=True, exist_ok=True)

# #                         audio_filename = (
# #                              f"tutor_response_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.wav"
# #                         )

# #                         audio_path = generate_speech(
# #                             speech_text,
# #                             output_file=str(audio_folder / audio_filename)
# #                         )
# #                         if audio_path:
# #                             assistant_message["audio_path"] = str(audio_path)
# #                         else:
# #                             assistant_message["tts_error"] = (
# #                                 "The tutor replied, but the speech engine did not return an audio file."
# #                             )

# #                 except Exception as tts_error:
# #                     assistant_message["tts_error"] = (
# #                         f"The tutor replied in text, but speech generation failed: {tts_error}"
# #                     )

# #             st.session_state.messages.append(assistant_message)
# #             st.session_state.draft = ""

# #         else:
# #             st.session_state.messages.append({
# #                 "role": "assistant",
# #                 "content": (
# #                     "Tutor did not return a response. "
# #                     "Your text is still in the editor so you can retry."
# #                 ),
# #                 "audio_path": None,
# #             })

# #     except Exception as error:
# #         st.session_state.messages.append({
# #             "role": "assistant",
# #             "content": f"Tutor error: {error}. Your text is still in the editor.",
# #             "audio_path": None,
# #         })


# # def use_starter(text):
# #     st.session_state.selected_instruction = text
# #     st.session_state.draft = text


# # # --------------------------------------------------
# # # HUD HELPERS: turn the tutor's reply into card content
# # # --------------------------------------------------

# # _SECTIONS = {
# #     "english correction": "correction",
# #     "correction": "correction",
# #     "why / more natural english": "why",
# #     "answer": "answer",
# #     "new word": "new_word",
# #     "vocabulary": "new_word",
# # }


# # def parse_answer(answer):
# #     """Split the tutor's reply into its headed sections."""
# #     sections, current = {}, None
# #     for line in str(answer).splitlines():
# #         key = re.sub(r"[*#_`]", "", line).strip().rstrip(":").strip().lower()
# #         if key in _SECTIONS:
# #             current = _SECTIONS[key]
# #             sections.setdefault(current, [])
# #         elif current:
# #             sections[current].append(line)
# #     return {k: "\n".join(v).strip() for k, v in sections.items()}


# # def plain(text):
# #     return re.sub(r"\s+", " ", re.sub(r"[*#_`>]", "", text or "")).strip()


# # def short(text, limit=170):
# #     text = plain(text)
# #     return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "…"


# # def correction_html(user_text, correction):
# #     """'I go → I went' style card: old words in pink, new words in cyan."""
# #     esc = html.escape
# #     if not correction:
# #         return '<span class="hud-muted">Corrections will appear here.</span>'

# #     fixed = plain(correction)
# #     if user_text and "\n" not in correction.strip() and len(fixed.split()) <= 30:
# #         a, b = user_text.split(), fixed.split()
# #         norm = lambda w: re.sub(r"\W+", "", w.lower())
# #         sm = difflib.SequenceMatcher(None, [norm(w) for w in a], [norm(w) for w in b])
# #         old, new, changed = [], [], False
# #         for op, i1, i2, j1, j2 in sm.get_opcodes():
# #             if op == "equal":
# #                 old += [esc(w) for w in a[i1:i2]]
# #                 new += [esc(w) for w in b[j1:j2]]
# #             else:
# #                 changed = True
# #                 old += [f'<span class="old">{esc(w)}</span>' for w in a[i1:i2]]
# #                 new += [f'<span class="new">{esc(w)}</span>' for w in b[j1:j2]]
# #         if not changed:
# #             return "Nice, no corrections needed."
# #         return f'{" ".join(old)} → {" ".join(new)}'

# #     return esc(short(correction, 140))


# # def card(label, body, extra_class=""):
# #     return (
# #         f'<div class="hud-card {extra_class}"><div class="hud-label">{label}</div>{body}</div>'
# #     )


# # # --------------------------------------------------
# # # LATEST TUTOR REPLY → HUD DATA
# # # --------------------------------------------------

# # last = next((m for m in reversed(st.session_state.messages) if m["role"] == "assistant"), None)
# # parsed = parse_answer(last["content"]) if last else {}

# # if last:
# #     caption = short(parsed.get("answer") or last["content"])
# # else:
# #     caption = "Hi! Tap the mic or type a message to start."

# # new_word = parsed.get("new_word")
# # score = st.session_state.pron_score


# # # --------------------------------------------------
# # # TOP ROW: cards | avatar | score
# # # --------------------------------------------------

# # left, center, right = st.columns([1, 1.7, 1], gap="large")

# # with left:
# #     st.markdown(
# #         card("Correction", f'<div class="hud-value">{correction_html(last.get("user_text") if last else None, parsed.get("correction"))}</div>')
# #         + card(
# #             "New word",
# #             f'<div class="hud-value">{html.escape(short(new_word, 90))}</div>'
# #             if new_word
# #             else '<div class="hud-value hud-muted">New words will appear here.</div>',
# #         ),
# #         unsafe_allow_html=True,
# #     )

# # with center:
# #     audio_file = last.get("audio_path") if last else None
# #     msg_id = f"{len(st.session_state.messages)}-{Path(audio_file).stem}" if audio_file else "idle"
# #     render_avatar(AVATAR_PATH, audio_path=audio_file, msg_id=msg_id)
# #     st.markdown(f'<div class="caption">{html.escape(caption)}</div>', unsafe_allow_html=True)

# #     if last and last.get("tts_error"):
# #         st.caption(last["tts_error"])

# # with right:
# #     shown = f"{int(score)}%" if score is not None else "—"
# #     width = int(score) if score is not None else 0
# #     st.markdown(
# #         card(
# #             "Today",
# #             f'<div class="num">{shown}</div><div class="sub">Pronunciation score</div>'
# #             f'<div class="hud-bar"><div style="width:{width}%"></div></div>',
# #             "hud-score",
# #         ),
# #         unsafe_allow_html=True,
# #     )


# # # --------------------------------------------------
# # # BOTTOM BAR: mic | message | send
# # # --------------------------------------------------

# # with st.container(key="hudbar"):
# #     mic_col, text_col, send_col = st.columns([2.2, 5, 1.3], gap="small", vertical_alignment="center")

# #     with mic_col:
# #         audio_data = st.audio_input(
# #             "Tap the mic and speak",
# #             key="voice_recording",
# #             label_visibility="collapsed",
# #         )

# #         if audio_data is not None:
# #             audio_bytes = audio_data.getvalue()

# #             # Identify this recording to avoid transcribing it again.
# #             audio_hash = hashlib.sha256(audio_bytes).hexdigest()

# #             if audio_hash != st.session_state.last_transcribed_audio_hash:
# #                 with st.spinner("Transcribing..."):
# #                     try:
# #                         folder = Path("audio_recordings")
# #                         folder.mkdir(parents=True, exist_ok=True)

# #                         filename = datetime.now().strftime("recording_%Y%m%d_%H%M%S_%f.wav")
# #                         rec_path = folder / filename
# #                         rec_path.write_bytes(audio_bytes)

# #                         speech_model = load_speech_model()
# #                         transcription = speech_model.transcribe(str(rec_path))

# #                         # Populate the editable text box.
# #                         st.session_state.draft = transcription

# #                         # Mark this recording as processed.
# #                         st.session_state.last_transcribed_audio_hash = audio_hash

# #                         st.toast("Transcription completed!", icon="✅")

# #                     except Exception as error:
# #                         st.toast(f"Transcription failed: {error}", icon="⚠️")

# #     with text_col:
# #         st.text_input(
# #             "Your message",
# #             key="draft",
# #             placeholder="Edit your words, then send...",
# #             label_visibility="collapsed",
# #         )

# #     with send_col:
# #         st.button("Send", type="primary", use_container_width=True, on_click=send_message)

# #     c1, c2, _ = st.columns([1, 1, 2.2])
# #     for col, starter in zip((c1, c2), ["Practice small talk", "Correct my grammar"]):
# #         col.button(starter, key=f"starter_{starter}", on_click=use_starter, args=(starter,), use_container_width=True)


# # # --------------------------------------------------
# # # CONVERSATION HISTORY (kept from the old layout)
# # # --------------------------------------------------

# # with st.expander("Conversation history"):
# #     if not st.session_state.messages:
# #         st.caption("Nothing here yet.")

# #     for message in st.session_state.messages:
# #         with st.chat_message(message["role"]):
# #             st.markdown(message["content"])

# #             audio_path = message.get("audio_path")
# #             if message["role"] == "assistant" and audio_path:
# #                 audio_file_path = Path(audio_path)
# #                 if audio_file_path.is_file():
# #                     st.audio(str(audio_file_path), format="audio/wav")
# #                 else:
# #                     st.warning("The tutor's audio file is no longer available.")


# import difflib
# import hashlib
# import html
# import re
# from datetime import datetime
# from pathlib import Path

# import streamlit as st

# import tutor
# from avatar import render_avatar
# from speech_to_text import SpeechToText
# from tts import generate_speech


# # --------------------------------------------------
# # PATHS
# # --------------------------------------------------

# BASE_DIR = Path(__file__).parent
# AVATAR_PATH = BASE_DIR / "tutor_avatar.png"


# # --------------------------------------------------
# # SPEECH MODEL
# # --------------------------------------------------


# @st.cache_resource
# def load_speech_model():
#     return SpeechToText(model_name="tiny")


# # --------------------------------------------------
# # PAGE + THEME
# # --------------------------------------------------

# st.set_page_config(page_title="English Tutor", page_icon="🎓", layout="wide")

# st.markdown(
#     """
# <style>
# @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

# :root {
#     --cyan:#22d3ee;
#     --pink:#f472b6;
#     --card:#1a1a2e;
#     --edge:rgba(255,255,255,.08);
#     --muted:#9c9cba;
# }

# html, body, .stApp, [class*="css"] {
#     font-family:'Inter',system-ui,sans-serif;
#     color:#f2f0ff;
# }

# .stApp {
#     background:radial-gradient(
#         60rem 34rem at 50% 28%,
#         rgba(34,211,238,.07),
#         transparent 65%
#     ), #080818;
# }

# header[data-testid="stHeader"] {
#     background:transparent;
# }

# #MainMenu, footer {
#     visibility:hidden;
# }

# .block-container {
#     max-width:1180px;
#     padding-top:2.4rem;
#     padding-bottom:4rem;
# }

# /* HUD CARDS */

# .hud-card {
#     background:var(--card);
#     border:1px solid var(--edge);
#     border-radius:16px;
#     padding:15px 20px;
#     margin-bottom:14px;
# }

# .hud-label {
#     font-size:12.5px;
#     color:var(--muted);
#     letter-spacing:.03em;
#     text-transform:uppercase;
#     margin-bottom:6px;
# }

# .hud-value {
#     font-size:16px;
#     font-weight:500;
#     line-height:1.4;
# }

# .hud-value .old {
#     color:var(--pink);
#     font-weight:600;
# }

# .hud-value .new {
#     color:var(--cyan);
#     font-weight:600;
# }

# .hud-muted {
#     color:var(--muted);
# }

# .hud-score .num {
#     font-size:40px;
#     font-weight:600;
#     color:var(--cyan);
#     line-height:1.1;
# }

# .hud-score .sub {
#     font-size:14px;
#     margin:2px 0 12px;
# }

# .hud-bar {
#     height:8px;
#     border-radius:99px;
#     background:rgba(255,255,255,.1);
#     overflow:hidden;
# }

# .hud-bar > div {
#     height:100%;
#     border-radius:99px;
#     background:linear-gradient(90deg,#22d3ee,#38bdf8);
# }

# .caption {
#     text-align:center;
#     font-size:20px;
#     line-height:1.45;
#     min-height:3rem;
#     padding:0 1rem;
#     margin-top:-.6rem;
# }

# /* BOTTOM BAR */

# .st-key-hudbar {
#     max-width:760px;
#     margin:1.2rem auto 0;
# }

# /* TEXT INPUT */

# .st-key-hudbar [data-testid="stTextInput"],
# .st-key-hudbar [data-baseweb="input"],
# .st-key-hudbar [data-baseweb="base-input"],
# .st-key-hudbar [data-baseweb="input"] > div {
#     background-color:#0b1625 !important;
#     border:1px solid rgba(34,211,238,.35) !important;
#     border-radius:16px !important;
#     box-shadow:none !important;
# }

# .st-key-hudbar input,
# .st-key-hudbar input[type="text"] {
#     background-color:#0b1625 !important;
#     color:#e6faff !important;
#     -webkit-text-fill-color:#e6faff !important;
#     caret-color:#22d3ee !important;
#     padding:.95rem 1rem !important;
#     border:none !important;
# }

# .st-key-hudbar input::placeholder {
#     color:#829bad !important;
#     -webkit-text-fill-color:#829bad !important;
#     opacity:1 !important;
# }

# .st-key-hudbar [data-baseweb="input"]:focus-within,
# .st-key-hudbar [data-baseweb="base-input"]:focus-within {
#     border-color:#22d3ee !important;
#     box-shadow:0 0 0 3px rgba(34,211,238,.18) !important;
# }

# .st-key-hudbar label {
#     color:#d9f7ff !important;
# }

# /* VOICE RECORDER */

# [data-testid="stAudioInput"] {
#     background:transparent !important;
#     border:0 !important;
#     padding:0 !important;
# }

# [data-testid="stAudioInput"] > div {
#     background:#0c1f2b !important;
#     border:1px solid rgba(34,211,238,.45) !important;
#     border-radius:999px !important;
# }

# [data-testid="stAudioInput"] button {
#     background:var(--cyan) !important;
#     border-radius:50% !important;
# }

# [data-testid="stAudioInput"] button svg {
#     fill:#04202a !important;
#     color:#04202a !important;
# }

# [data-testid="stAudioInput"] span,
# [data-testid="stAudioInput"] p {
#     color:#bdefff !important;
# }

# /* BUTTONS */

# .stButton > button {
#     border-radius:16px;
#     border:1px solid var(--edge);
#     background:rgba(255,255,255,.05);
#     color:#f2f0ff !important;
#     font-weight:600;
# }

# .stButton > button:hover {
#     border-color:var(--cyan) !important;
#     color:#fff !important;
# }

# .stButton > button[kind="primary"] {
#     border:0;
#     padding:.85rem 1rem;
#     background:linear-gradient(95deg,#7c3aed,#db2777) !important;
#     box-shadow:0 12px 30px -12px rgba(219,39,119,.8);
# }

# .stButton > button p {
#     color:#fff !important;
#     font-weight:600;
# }

# .chips {
#     max-width:760px;
#     margin:.6rem auto 0;
# }

# [data-testid="stExpander"] {
#     background:var(--card);
#     border:1px solid var(--edge);
#     border-radius:16px;
#     margin-top:2rem;
# }

# [data-testid="stChatMessage"] {
#     background:rgba(255,255,255,.04);
#     border-radius:14px;
# }
# </style>
# """,
#     unsafe_allow_html=True,
# )


# # --------------------------------------------------
# # SESSION STATE
# # --------------------------------------------------

# if "messages" not in st.session_state:
#     st.session_state.messages = []

# if "draft" not in st.session_state:
#     st.session_state.draft = ""

# if "selected_instruction" not in st.session_state:
#     st.session_state.selected_instruction = ""

# if "last_transcribed_audio_hash" not in st.session_state:
#     st.session_state.last_transcribed_audio_hash = None

# if "pron_score" not in st.session_state:
#     st.session_state.pron_score = None

# if "tutor_session_id" not in st.session_state:
#     tutor.init_db()
#     st.session_state.tutor_session_id = tutor.create_conversation_session()


# # --------------------------------------------------
# # SPEECH TEXT PREPARATION
# # --------------------------------------------------


# # def prepare_speech_text(answer):

# #     if not isinstance(answer, str):
# #         answer = str(answer)

# #     # Extract ONLY the Answer section
# #     match = re.search(
# #         r"(?im)^\s*(?:\*\*)?Answer(?:\*\*)?\s*:?\s*\n?(.*)",
# #         answer
# #     )

# #     if match:
# #         speech_text = match.group(1).strip()
# #     else:
# #         # If no Answer heading exists, do not read the whole correction.
# #         return ""

# #     # Remove Markdown formatting
# #     speech_text = re.sub(r"\*\*(.*?)\*\*", r"\1", speech_text)
# #     speech_text = re.sub(r"\*(.*?)\*", r"\1", speech_text)
# #     speech_text = re.sub(r"`(.*?)`", r"\1", speech_text)

# #     return speech_text.strip()


# def prepare_speech_text(answer):

#     if not isinstance(answer, str):
#         answer = str(answer)

#     heading_pattern = re.compile(
#         r"(?im)^\s*\**\s*"
#         r"(English correction|Why\s*/\s*More natural English|Answer)"
#         r"\s*:?\s*\**\s*$"
#     )

#     matches = list(heading_pattern.finditer(answer))
#     sections = {}

#     for index, match in enumerate(matches):
#         section_name = match.group(1).lower()
#         start = match.end()

#         end = matches[index + 1].start() if index + 1 < len(matches) else len(answer)

#         sections[section_name] = answer[start:end].strip()

#     def clean_text(text):
#         text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
#         text = re.sub(r"\*(.*?)\*", r"\1", text)
#         text = re.sub(r"`(.*?)`", r"\1", text)
#         return text.strip()

#     correction = clean_text(sections.get("english correction", ""))

#     tutor_answer = clean_text(sections.get("answer", ""))

#     speech_parts = []

#     if correction:
#         speech_parts.append("First, let's look at the corrected version.")
#         speech_parts.append(correction)

#     if tutor_answer:
#         speech_parts.append("Now, here's my answer.")
#         speech_parts.append(tutor_answer)

#     return "\n\n".join(speech_parts)


# # --------------------------------------------------
# # SEND MESSAGE + JARVIS TTS
# # --------------------------------------------------


# def send_message():

#     text = st.session_state.draft.strip()

#     if not text:
#         return

#     st.session_state.messages.append(
#         {
#             "role": "user",
#             "content": text,
#         }
#     )

#     try:
#         with st.spinner("Tutor is thinking..."):
#             answer = tutor.main(
#                 user_message=text,
#                 session_id=st.session_state.tutor_session_id,
#             )

#         if answer:
#             assistant_message = {
#                 "role": "assistant",
#                 "content": answer,
#                 "audio_path": None,
#                 "tts_error": None,
#                 "user_text": text,
#             }

#             speech_text = prepare_speech_text(answer)

#             if speech_text:
#                 try:
#                     with st.spinner("JARVIS is preparing his voice..."):
#                         audio_folder = BASE_DIR / "generated_audio"
#                         audio_folder.mkdir(parents=True, exist_ok=True)

#                         audio_filename = (
#                             f"tutor_response_"
#                             f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.wav"
#                         )

#                         audio_path = generate_speech(
#                             speech_text, output_file=str(audio_folder / audio_filename)
#                         )

#                         if audio_path:
#                             assistant_message["audio_path"] = str(audio_path)

#                         else:
#                             assistant_message["tts_error"] = (
#                                 "The tutor replied, but the speech engine "
#                                 "did not return an audio file."
#                             )

#                 except Exception as tts_error:
#                     assistant_message["tts_error"] = (
#                         f"The tutor replied in text, but speech generation "
#                         f"failed: {tts_error}"
#                     )

#             st.session_state.messages.append(assistant_message)
#             st.session_state.draft = ""

#         else:
#             st.session_state.messages.append(
#                 {
#                     "role": "assistant",
#                     "content": (
#                         "Tutor did not return a response. "
#                         "Your text is still in the editor so you can retry."
#                     ),
#                     "audio_path": None,
#                 }
#             )

#     except Exception as error:
#         st.session_state.messages.append(
#             {
#                 "role": "assistant",
#                 "content": f"Tutor error: {error}. Your text is still in the editor.",
#                 "audio_path": None,
#             }
#         )


# # --------------------------------------------------
# # STARTER BUTTONS
# # --------------------------------------------------


# def use_starter(text):

#     st.session_state.selected_instruction = text
#     st.session_state.draft = text


# # --------------------------------------------------
# # HUD HELPERS
# # --------------------------------------------------

# _SECTIONS = {
#     "english correction": "correction",
#     "correction": "correction",
#     "why / more natural english": "why",
#     "answer": "answer",
#     "new word": "new_word",
#     "vocabulary": "new_word",
# }


# def parse_answer(answer):

#     sections = {}
#     current = None

#     for line in str(answer).splitlines():
#         key = re.sub(r"[*#_`]", "", line).strip().rstrip(":").strip().lower()

#         if key in _SECTIONS:
#             current = _SECTIONS[key]
#             sections.setdefault(current, [])

#         elif current:
#             sections[current].append(line)

#     return {k: "\n".join(v).strip() for k, v in sections.items()}


# def plain(text):

#     return re.sub(r"\s+", " ", re.sub(r"[*#_`>]", "", text or "")).strip()


# def short(text, limit=170):

#     text = plain(text)

#     return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "…"


# def correction_html(user_text, correction):

#     esc = html.escape

#     if not correction:
#         return '<span class="hud-muted">Corrections will appear here.</span>'

#     fixed = plain(correction)

#     if user_text and "\n" not in correction.strip() and len(fixed.split()) <= 30:
#         a = user_text.split()
#         b = fixed.split()

#         norm = lambda w: re.sub(r"\W+", "", w.lower())

#         sm = difflib.SequenceMatcher(None, [norm(w) for w in a], [norm(w) for w in b])

#         old = []
#         new = []
#         changed = False

#         for op, i1, i2, j1, j2 in sm.get_opcodes():
#             if op == "equal":
#                 old += [esc(w) for w in a[i1:i2]]
#                 new += [esc(w) for w in b[j1:j2]]

#             else:
#                 changed = True

#                 old += [f'<span class="old">{esc(w)}</span>' for w in a[i1:i2]]

#                 new += [f'<span class="new">{esc(w)}</span>' for w in b[j1:j2]]

#         if not changed:
#             return "Nice, no corrections needed."

#         return f"{' '.join(old)} → {' '.join(new)}"

#     return esc(short(correction, 140))


# def card(label, body, extra_class=""):

#     return (
#         f'<div class="hud-card {extra_class}">'
#         f'<div class="hud-label">{label}</div>{body}</div>'
#     )


# # --------------------------------------------------
# # LATEST TUTOR REPLY → HUD DATA
# # --------------------------------------------------

# last = next(
#     (m for m in reversed(st.session_state.messages) if m["role"] == "assistant"), None
# )

# parsed = parse_answer(last["content"]) if last else {}

# if last:
#     caption = short(parsed.get("answer") or last["content"])

# else:
#     caption = "Hi! Tap the mic or type a message to start."

# new_word = parsed.get("new_word")
# score = st.session_state.pron_score


# # --------------------------------------------------
# # TOP ROW: CARDS | AVATAR | SCORE
# # --------------------------------------------------

# left, center, right = st.columns([1, 1.7, 1], gap="large")

# with left:
#     st.markdown(
#         card(
#             "Correction",
#             f'<div class="hud-value">'
#             f"{correction_html(last.get('user_text') if last else None, parsed.get('correction'))}"
#             f"</div>",
#         )
#         + card(
#             "New word",
#             f'<div class="hud-value">{html.escape(short(new_word, 90))}</div>'
#             if new_word
#             else '<div class="hud-value hud-muted">New words will appear here.</div>',
#         ),
#         unsafe_allow_html=True,
#     )


# with center:
#     audio_file = last.get("audio_path") if last else None

#     msg_id = (
#         f"{len(st.session_state.messages)}-{Path(audio_file).stem}"
#         if audio_file
#         else "idle"
#     )

#     render_avatar(AVATAR_PATH, audio_path=audio_file, msg_id=msg_id)

#     st.markdown(
#         f'<div class="caption">{html.escape(caption)}</div>', unsafe_allow_html=True
#     )

#     if last and last.get("tts_error"):
#         st.caption(last["tts_error"])


# with right:
#     shown = f"{int(score)}%" if score is not None else "—"

#     width = int(score) if score is not None else 0

#     st.markdown(
#         card(
#             "Today",
#             f'<div class="num">{shown}</div>'
#             f'<div class="sub">Pronunciation score</div>'
#             f'<div class="hud-bar">'
#             f'<div style="width:{width}%"></div>'
#             f"</div>",
#             "hud-score",
#         ),
#         unsafe_allow_html=True,
#     )


# # --------------------------------------------------
# # BOTTOM BAR: MIC | MESSAGE | SEND
# # --------------------------------------------------

# with st.container(key="hudbar"):
#     mic_col, text_col, send_col = st.columns(
#         [2.2, 5, 1.3], gap="small", vertical_alignment="center"
#     )

#     # MICROPHONE

#     with mic_col:
#         audio_data = st.audio_input(
#             "Tap the mic and speak",
#             key="voice_recording",
#             label_visibility="collapsed",
#         )

#         if audio_data is not None:
#             audio_bytes = audio_data.getvalue()

#             audio_hash = hashlib.sha256(audio_bytes).hexdigest()

#             if audio_hash != st.session_state.last_transcribed_audio_hash:
#                 with st.spinner("Transcribing..."):
#                     try:
#                         folder = BASE_DIR / "audio_recordings"
#                         folder.mkdir(parents=True, exist_ok=True)

#                         filename = datetime.now().strftime(
#                             "recording_%Y%m%d_%H%M%S_%f.wav"
#                         )

#                         rec_path = folder / filename

#                         rec_path.write_bytes(audio_bytes)

#                         speech_model = load_speech_model()

#                         transcription = speech_model.transcribe(str(rec_path))

#                         st.session_state.draft = transcription

#                         st.session_state.last_transcribed_audio_hash = audio_hash

#                         st.toast("Transcription completed!", icon="✅")

#                     except Exception as error:
#                         st.toast(f"Transcription failed: {error}", icon="⚠️")

#     # TEXT INPUT

#     with text_col:
#         st.text_input(
#             "Your message",
#             key="draft",
#             placeholder="Edit your words, then send...",
#             label_visibility="collapsed",
#         )

#     # SEND BUTTON

#     with send_col:
#         st.button(
#             "Send", type="primary", use_container_width=True, on_click=send_message
#         )

#     # STARTER BUTTONS

#     c1, c2, _ = st.columns([1, 1, 2.2])

#     for col, starter in zip((c1, c2), ["Practice small talk", "Correct my grammar"]):
#         col.button(
#             starter,
#             key=f"starter_{starter}",
#             on_click=use_starter,
#             args=(starter,),
#             use_container_width=True,
#         )


# # --------------------------------------------------
# # CONVERSATION HISTORY
# # --------------------------------------------------

# with st.expander("Conversation history"):
#     if not st.session_state.messages:
#         st.caption("Nothing here yet.")

#     for message in st.session_state.messages:
#         with st.chat_message(message["role"]):
#             st.markdown(message["content"])

#             audio_path = message.get("audio_path")

#             if message["role"] == "assistant" and audio_path:
#                 audio_file_path = Path(audio_path)

#                 if audio_file_path.is_file():
#                     st.audio(str(audio_file_path), format="audio/wav")

#                 else:
#                     st.warning("The tutor's audio file is no longer available.")



# # # import streamlit as st
# # # import hashlib
# # # from pathlib import Path
# # # from datetime import datetime

# # # import tutor
# # # from speech_to_text import SpeechToText
# # # from tts import generate_speech
# # # from avatar import render_avatar


# # # @st.cache_resource
# # # def load_speech_model():
# # #     return SpeechToText(model_name="tiny")


# # # # --------------------------------------------------
# # # # PAGE CONFIGURATION
# # # # --------------------------------------------------

# # # st.set_page_config(page_title="English Tutor", page_icon="🎓", layout="wide")

# # # # --------------------------------------------------
# # # # THEME (CSS)
# # # # --------------------------------------------------

# # # st.markdown(
# # #     """
# # # <style>
# # # @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap');

# # # :root {
# # #   --ink: #0d0b24;
# # #   --glass: rgba(255,255,255,.06);
# # #   --edge: rgba(255,255,255,.14);
# # #   --text: #f2f0ff;
# # #   --muted: #a9a4d4;
# # #   --violet: #8b5cf6;
# # #   --pink: #f472b6;
# # #   --cyan: #22d3ee;
# # # }

# # # html, body, .stApp, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; color: var(--text); }
# # # header[data-testid="stHeader"] { background: transparent; }
# # # #MainMenu, footer { visibility: hidden; }
# # # .block-container { max-width: 1180px; padding-top: 2.2rem; }

# # # /* Aurora backdrop: the one big moment */
# # # .stApp {
# # #   background:
# # #     radial-gradient(60rem 40rem at 10% -10%, rgba(139,92,246,.55), transparent 60%),
# # #     radial-gradient(50rem 36rem at 100% 10%, rgba(34,211,238,.28), transparent 60%),
# # #     radial-gradient(46rem 34rem at 60% 110%, rgba(244,114,182,.34), transparent 60%),
# # #     var(--ink);
# # #   background-attachment: fixed;
# # # }
# # # .stApp::before {
# # #   content: ""; position: fixed; inset: -20%; z-index: 0; pointer-events: none;
# # #   background: conic-gradient(from 0deg at 50% 50%, rgba(139,92,246,.18), rgba(34,211,238,.12), rgba(244,114,182,.18), rgba(139,92,246,.18));
# # #   filter: blur(90px); animation: drift 38s linear infinite;
# # # }
# # # @keyframes drift { to { transform: rotate(360deg); } }
# # # .block-container { position: relative; z-index: 1; }

# # # /* Hero */
# # # .hero { text-align: left; margin-bottom: 1.6rem; }
# # # .hero h1 {
# # #   font-family: 'Fraunces', serif; font-weight: 700; font-size: clamp(2.4rem, 6vw, 4.2rem);
# # #   line-height: 1.02; margin: 0; letter-spacing: -.02em;
# # #   background: linear-gradient(95deg, #fff 10%, #c4b5fd 45%, #f9a8d4 80%);
# # #   -webkit-background-clip: text; background-clip: text; color: transparent;
# # # }
# # # .hero p { color: var(--muted); font-size: 1.1rem; margin: .7rem 0 0; max-width: 34rem; }

# # # /* Panel titles */
# # # h3, [data-testid="stSubheader"] { font-family: 'Fraunces', serif !important; font-weight: 500 !important; color: var(--text) !important; letter-spacing: -.01em; }

# # # /* Glass chat panel */
# # # [data-testid="stVerticalBlockBorderWrapper"] {
# # #   background: var(--glass); border: 1px solid var(--edge) !important; border-radius: 26px !important;
# # #   backdrop-filter: blur(22px) saturate(140%); -webkit-backdrop-filter: blur(22px) saturate(140%);
# # #   box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), inset 0 1px 0 rgba(255,255,255,.12);
# # # }

# # # /* Messages */
# # # [data-testid="stChatMessage"] {
# # #   background: linear-gradient(135deg, rgba(139,92,246,.85), rgba(244,114,182,.75));
# # #   border-radius: 20px 20px 6px 20px; padding: .9rem 1.1rem; margin-left: 18%;
# # #   box-shadow: 0 12px 30px -12px rgba(139,92,246,.7);
# # # }
# # # [data-testid="stChatMessage"]:has([data-testid*="Assistant"]) {
# # #   background: var(--glass); border: 1px solid var(--edge);
# # #   border-radius: 20px 20px 20px 6px; margin-left: 0; margin-right: 18%; box-shadow: none;
# # # }
# # # [data-testid="stChatMessage"] p { color: #fff; line-height: 1.55; }

# # # /* Empty state */
# # # [data-testid="stAlert"] { background: transparent; border: 1px dashed var(--edge); border-radius: 18px; color: var(--muted); }

# # # /* Voice recorder */
# # # [data-testid="stAudioInput"] {
# # #   border-radius: 22px; padding: .35rem; background: var(--glass); border: 1px solid var(--edge);
# # #   animation: halo 3.6s ease-in-out infinite;
# # # }
# # # @keyframes halo {
# # #   0%, 100% { box-shadow: 0 0 0 0 rgba(34,211,238,.0), 0 0 28px rgba(139,92,246,.25); }
# # #   50%      { box-shadow: 0 0 0 6px rgba(34,211,238,.10), 0 0 46px rgba(34,211,238,.35); }
# # # }
# # # [data-testid="stAudioInput"] label p, .stTextArea label p { color: var(--muted) !important; font-size: .9rem; }
# # # audio { width: 100%; border-radius: 14px; }

# # # /* Text area */
# # # .stTextArea [data-baseweb="textarea"],
# # # .stTextArea [data-baseweb="base-input"] {
# # #   background: rgba(10,8,32,.72) !important; border: 1px solid var(--edge) !important;
# # #   border-radius: 18px !important; overflow: hidden; transition: border-color .2s, box-shadow .2s;
# # # }
# # # .stTextArea [data-baseweb="textarea"]:focus-within {
# # #   border-color: var(--cyan) !important; box-shadow: 0 0 0 3px rgba(34,211,238,.28), 0 0 30px rgba(34,211,238,.25) !important;
# # # }
# # # .stTextArea textarea {
# # #   background: transparent !important; color: #fff !important; -webkit-text-fill-color: #fff;
# # #   padding: 1rem !important; font-size: 1rem; line-height: 1.5; caret-color: var(--cyan);
# # # }
# # # .stTextArea textarea::placeholder { color: #8e89bd !important; -webkit-text-fill-color: #8e89bd; opacity: 1; }

# # # /* Audio recorder: dark inner bar instead of white */
# # # [data-testid="stAudioInput"] div { background-color: transparent !important; }
# # # [data-testid="stAudioInput"] > div:last-child, [data-testid="stAudioInput"] [data-baseweb] {
# # #   background-color: rgba(10,8,32,.72) !important; border-radius: 16px !important;
# # # }
# # # [data-testid="stAudioInput"] span, [data-testid="stAudioInput"] p, [data-testid="stAudioInput"] code { color: #d9d4ff !important; }
# # # [data-testid="stAudioInput"] svg { fill: var(--cyan) !important; color: var(--cyan) !important; }
# # # [data-testid="stAudioInput"] button { background: rgba(255,255,255,.08) !important; border-radius: 12px !important; }

# # # /* Buttons */
# # # .stButton > button {
# # #   border-radius: 16px; border: 1px solid var(--edge); background: var(--glass); color: var(--text);
# # #   font-weight: 600; padding: .7rem 1.2rem; transition: transform .15s ease, box-shadow .15s ease;
# # # }
# # # .stButton > button:hover { transform: translateY(-2px); border-color: var(--cyan); color: #fff; }
# # # .stButton > button[kind="primary"] {
# # #   border: 0; font-size: 1.05rem; padding: .9rem 1.2rem;
# # #   background: linear-gradient(95deg, var(--violet), var(--pink) 60%, #fb923c);
# # #   box-shadow: 0 16px 40px -12px rgba(244,114,182,.75);
# # # }
# # # .stButton > button[kind="primary"]:hover { box-shadow: 0 20px 50px -10px rgba(244,114,182,.95); }
# # # .stButton > button:focus-visible { outline: 3px solid var(--cyan); outline-offset: 2px; }

# # # /* ---------- ANIMATION ---------- */

# # # /* Headline: flowing gradient */
# # # .hero h1 { background-size: 250% 100%; animation: flow 7s ease-in-out infinite alternate, rise .9s cubic-bezier(.2,.8,.2,1) both; }
# # # @keyframes flow { from { background-position: 0% 50%; } to { background-position: 100% 50%; } }
# # # @keyframes rise { from { opacity: 0; transform: translateY(28px); filter: blur(8px); } to { opacity: 1; transform: none; filter: none; } }
# # # .hero p { animation: rise .9s .2s cubic-bezier(.2,.8,.2,1) both; }

# # # /* Floating glow orbs */
# # # .orb { position: fixed; z-index: 0; border-radius: 50%; pointer-events: none; filter: blur(2px); opacity: .75; }
# # # .o1 { width: 18rem; height: 18rem; top: 8%;  left: -5rem;  background: radial-gradient(circle at 30% 30%, rgba(167,139,250,.9), transparent 70%); animation: float1 14s ease-in-out infinite; }
# # # .o2 { width: 14rem; height: 14rem; top: 50%; right: -4rem; background: radial-gradient(circle at 30% 30%, rgba(34,211,238,.8), transparent 70%);  animation: float2 17s ease-in-out infinite; }
# # # .o3 { width: 11rem; height: 11rem; bottom: 4%; left: 38%;  background: radial-gradient(circle at 30% 30%, rgba(244,114,182,.8), transparent 70%); animation: float3 12s ease-in-out infinite; }
# # # @keyframes float1 { 0%,100% { transform: translate(0,0) scale(1); }   50% { transform: translate(70px,90px) scale(1.15); } }
# # # @keyframes float2 { 0%,100% { transform: translate(0,0) scale(1); }   50% { transform: translate(-90px,-70px) scale(1.2); } }
# # # @keyframes float3 { 0%,100% { transform: translate(0,0) scale(1); }   50% { transform: translate(60px,-80px) scale(.85); } }

# # # /* Equalizer wave */
# # # .wave { display: flex; align-items: center; gap: 6px; height: 46px; margin-top: 1.4rem; animation: rise .9s .4s both; }
# # # .wave span { width: 5px; height: 100%; border-radius: 6px; background: linear-gradient(to top, var(--violet), var(--cyan)); transform-origin: center; animation: eq 1.1s ease-in-out infinite; }
# # # .wave span:nth-child(odd)  { animation-duration: 1.4s; }
# # # .wave span:nth-child(3n)   { animation-duration: .9s; background: linear-gradient(to top, var(--pink), var(--violet)); }
# # # .wave span:nth-child(1)  { animation-delay: -.1s; } .wave span:nth-child(2)  { animation-delay: -.5s; }
# # # .wave span:nth-child(3)  { animation-delay: -.9s; } .wave span:nth-child(4)  { animation-delay: -.3s; }
# # # .wave span:nth-child(5)  { animation-delay: -.7s; } .wave span:nth-child(6)  { animation-delay: -.2s; }
# # # .wave span:nth-child(7)  { animation-delay: -.6s; } .wave span:nth-child(8)  { animation-delay: -.4s; }
# # # .wave span:nth-child(9)  { animation-delay: -.8s; } .wave span:nth-child(10) { animation-delay: -.15s; }
# # # .wave span:nth-child(11) { animation-delay: -.55s; } .wave span:nth-child(12) { animation-delay: -.95s; }
# # # .wave span:nth-child(13) { animation-delay: -.35s; } .wave span:nth-child(14) { animation-delay: -.75s; }
# # # @keyframes eq { 0%,100% { transform: scaleY(.15); } 50% { transform: scaleY(1); } }

# # # /* Panels slide in one after the other */
# # # [data-testid="stHorizontalBlock"] > div { animation: rise .9s cubic-bezier(.2,.8,.2,1) both; }
# # # [data-testid="stHorizontalBlock"] > div:nth-child(1) { animation-delay: .45s; }
# # # [data-testid="stHorizontalBlock"] > div:nth-child(2) { animation-delay: .65s; }

# # # /* Messages pop in */
# # # @keyframes pop { 0% { opacity: 0; transform: translateY(18px) scale(.92); } 60% { transform: translateY(-3px) scale(1.02); } 100% { opacity: 1; transform: none; } }
# # # [data-testid="stChatMessage"] { animation: pop .55s cubic-bezier(.2,.9,.3,1.2) both; }

# # # /* Chat panel: slow breathing glow on its edge */
# # # [data-testid="stVerticalBlockBorderWrapper"] { animation: breathe 6s ease-in-out infinite; }
# # # @keyframes breathe {
# # #   0%,100% { box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), 0 0 0 0 rgba(139,92,246,0), inset 0 1px 0 rgba(255,255,255,.12); }
# # #   50%     { box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), 0 0 40px 0 rgba(139,92,246,.35), inset 0 1px 0 rgba(255,255,255,.12); }
# # # }

# # # /* Send button: moving gradient + light sweep + pulse */
# # # .stButton > button[kind="primary"] {
# # #   position: relative; overflow: hidden; background-size: 220% 100%;
# # #   animation: slide 5s ease-in-out infinite alternate, pulse 2.8s ease-in-out infinite;
# # # }
# # # .stButton > button[kind="primary"]::after {
# # #   content: ""; position: absolute; top: 0; bottom: 0; width: 45%; left: -60%;
# # #   background: linear-gradient(100deg, transparent, rgba(255,255,255,.55), transparent);
# # #   transform: skewX(-20deg); animation: sweep 3.4s ease-in-out infinite;
# # # }
# # # .stButton > button[kind="primary"]:active { transform: scale(.97); }
# # # @keyframes slide { from { background-position: 0% 50%; } to { background-position: 100% 50%; } }
# # # @keyframes sweep { 0% { left: -60%; } 55%,100% { left: 130%; } }
# # # @keyframes pulse { 0%,100% { transform: scale(1); } 50% { transform: scale(1.015); } }

# # # /* Button text: always readable, never cut off */
# # # .stButton > button p { color: #fff !important; white-space: normal; overflow: visible; text-overflow: clip; line-height: 1.25; position: relative; z-index: 2; }
# # # .stButton > button[kind="primary"] p { font-weight: 700; text-shadow: 0 1px 8px rgba(60,10,90,.55); }
# # # .stButton > button[kind="primary"] {
# # #   background-image: linear-gradient(95deg, #7c3aed, #db2777 55%, #ea580c);
# # # }
# # # .stButton > button[kind="primary"]::after { background: linear-gradient(100deg, transparent, rgba(255,255,255,.28), transparent); }

# # # /* Starter buttons lift with a glow */
# # # .stButton > button:not([kind="primary"]):hover { box-shadow: 0 10px 30px -10px rgba(34,211,238,.6); }

# # # @media (prefers-reduced-motion: reduce) {
# # #   *, *::before, *::after { animation: none !important; transition: none !important; }
# # # }
# # # </style>
# # # """,
# # #     unsafe_allow_html=True,
# # # )

# # # st.markdown(
# # #     """
# # # <div class="orb o1"></div><div class="orb o2"></div><div class="orb o3"></div>

# # # """,
# # #     unsafe_allow_html=True,
# # # )

# # # # --------------------------------------------------
# # # # SESSION STATE
# # # # --------------------------------------------------

# # # if "messages" not in st.session_state:
# # #     st.session_state.messages = []

# # # if "draft" not in st.session_state:
# # #     st.session_state.draft = ""

# # # if "selected_instruction" not in st.session_state:
# # #     st.session_state.selected_instruction = ""

# # # if "last_transcribed_audio_hash" not in st.session_state:
# # #     st.session_state.last_transcribed_audio_hash = None

# # # # Initialize the Tutor database and create one persistent conversation
# # # # session for this Streamlit browser session.
# # # if "tutor_session_id" not in st.session_state:
# # #     st.session_state.tutor_session_id = tutor.initialize_tutor_session()


# # # # --------------------------------------------------
# # # # HELPERS
# # # # --------------------------------------------------


# # # def prepare_speech_text(answer):
# # #     headings = {
# # #         "english correction",
# # #         "why / more natural english",
# # #         "answer",
# # #     }

# # #     speech_lines = []

# # #     for line in answer.splitlines():
# # #         heading = line.strip().strip("#").strip("*").strip()
# # #         heading = heading.rstrip(":").strip().lower()

# # #         if heading in headings:
# # #             continue

# # #         speech_lines.append(line)

# # #     return "\n".join(speech_lines).strip()


# # # def send_message():
# # #     text = st.session_state.draft.strip()

# # #     if not text:
# # #         return

# # #     # Show the learner's exact final text in the conversation.
# # #     st.session_state.messages.append(
# # #         {
# # #             "role": "user",
# # #             "content": text,
# # #         }
# # #     )

# # #     try:
# # #         # Send the edited transcription directly to the existing Tutor pipeline.
# # #         with st.spinner("Tutor is thinking..."):
# # #             answer = tutor.main(
# # #                 user_message=text,
# # #                 session_id=st.session_state.tutor_session_id,
# # #             )

# # #         if answer:
# # #             audio_path = None

# # #             # Prepare the Tutor response for Jenny.
# # #             speech_text = prepare_speech_text(answer)

# # #             # Generate a separate audio file for this response.
# # #             if speech_text:
# # #                 try:
# # #                     audio_dir = Path("generated_audio")
# # #                     audio_dir.mkdir(parents=True, exist_ok=True)

# # #                     audio_file = audio_dir / (
# # #                         f"tutor_response_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.mp3"
# # #                     )

# # #                     audio_path = generate_speech(
# # #                         speech_text,
# # #                         output_file=audio_file,
# # #                     )

# # #                 except Exception as tts_error:
# # #                     print(f"TTS error: {tts_error}")

# # #             st.session_state.messages.append(
# # #                 {
# # #                     "role": "assistant",
# # #                     "content": answer,
# # #                     "audio_path": audio_path,
# # #                 }
# # #             )

# # #             # Clear the editor only after Tutor returns a response.
# # #             st.session_state.draft = ""

# # #         else:
# # #             st.session_state.messages.append(
# # #                 {
# # #                     "role": "assistant",
# # #                     "content": (
# # #                         "Tutor did not return a response. "
# # #                         "Your text is still in the editor so you can retry."
# # #                     ),
# # #                 }
# # #             )

# # #     except Exception as error:
# # #         st.session_state.messages.append(
# # #             {
# # #                 "role": "assistant",
# # #                 "content": f"Tutor error: {error}. Your text is still in the editor.",
# # #             }
# # #         )


# # # def use_starter(text):
# # #     st.session_state.selected_instruction = text


# # # # --------------------------------------------------
# # # # LAYOUT
# # # # --------------------------------------------------

# # # avatar_slot = st.container()
# # # right = st.container()
# # # left = st.expander("Conversation history", expanded=False)

# # # with avatar_slot:
# # #     last_reply = next(
# # #         (m for m in reversed(st.session_state.messages) if m["role"] == "assistant"),
# # #         None,
# # #     )
# # #     render_avatar(
# # #         Path(__file__).parent / "avatar.jpeg",
# # #         last_reply.get("audio_path") if last_reply else None,
# # #         prepare_speech_text(last_reply["content"]) if last_reply else "",
# # #     )

# # # # --------------------------------------------------
# # # # CONVERSATION DISPLAY
# # # # --------------------------------------------------

# # # with left:
# # #     st.subheader("Conversation")
# # #     chat_container = st.container(height=520, border=True)

# # #     with chat_container:
# # #         if not st.session_state.messages:
# # #             st.info("Nothing here yet. Record or type a message to start.")
# # #         for message in st.session_state.messages:
# # #             with st.chat_message(message["role"]):
# # #                 st.markdown(message["content"])

# # #                 # Play Jenny's voice below the Tutor's response.
# # #                 if message["role"] == "assistant" and message.get("audio_path"):
# # #                     st.audio(message["audio_path"], format="audio/mp3")

# # # # --------------------------------------------------
# # # # VOICE + MESSAGE EDITOR
# # # # --------------------------------------------------

# # # with right:
# # #     st.subheader("Voice input")

# # #     audio_data = st.audio_input(
# # #         "Tap the mic and speak",
# # #         key="voice_recording",
# # #     )

# # #     if audio_data is not None:
# # #         audio_bytes = audio_data.getvalue()

# # #         # Identify this recording to avoid transcribing it again
# # #         audio_hash = hashlib.sha256(audio_bytes).hexdigest()

# # #         if audio_hash != st.session_state.last_transcribed_audio_hash:
# # #             st.audio(audio_data)

# # #             with st.spinner("Transcribing your voice with Whisper..."):
# # #                 try:
# # #                     # Save the browser recording as a WAV file
# # #                     folder = Path("audio_recordings")
# # #                     folder.mkdir(parents=True, exist_ok=True)

# # #                     filename = datetime.now().strftime("recording_%Y%m%d_%H%M%S_%f.wav")

# # #                     audio_path = folder / filename

# # #                     audio_path.write_bytes(audio_bytes)

# # #                     # Load the existing Whisper model
# # #                     speech_model = load_speech_model()

# # #                     # Convert audio into text
# # #                     transcription = speech_model.transcribe(str(audio_path))

# # #                     # Populate the editable text box
# # #                     st.session_state.draft = transcription

# # #                     # Mark this recording as processed
# # #                     st.session_state.last_transcribed_audio_hash = audio_hash

# # #                     st.success("Transcription completed!")

# # #                 except Exception as e:
# # #                     st.error(f"Transcription failed: {e}")

# # #         else:
# # #             st.audio(audio_data)

# # #     st.subheader("Your message")

# # #     st.text_area(
# # #         "Write your message or edit your transcription here:",
# # #         key="draft",
# # #         height=140,
# # #         placeholder="Type your English message...",
# # #     )

# # #     starters = [
# # #         "Practice small talk",
# # #         "Correct my grammar",
# # #     ]

# # #     c1, c2 = st.columns(2)

# # #     for col, s in zip((c1, c2), starters):
# # #         col.button(
# # #             s,
# # #             key=f"starter_{s}",
# # #             on_click=use_starter,
# # #             args=(s,),
# # #             use_container_width=True,
# # #         )

# # #     st.button(
# # #         "Send message",
# # #         type="primary",
# # #         use_container_width=True,
# # #         on_click=send_message,
# # #     )


# # 11/12/2026
# # import streamlit as st
# # import hashlib
# # from pathlib import Path
# # from datetime import datetime

# # import tutor
# # from speech_to_text import SpeechToText
# # @st.cache_resource
# # def load_speech_model():
# #     return SpeechToText(model_name="tiny")
# # # --------------------------------------------------
# # # PAGE CONFIGURATION
# # # --------------------------------------------------

# # st.set_page_config(page_title="English Tutor", page_icon="🎓", layout="wide")

# # # --------------------------------------------------
# # # THEME (CSS)
# # # --------------------------------------------------

# # st.markdown(
# #     """
# # <style>
# # @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap');

# # :root {
# #   --ink: #0d0b24;
# #   --glass: rgba(255,255,255,.06);
# #   --edge: rgba(255,255,255,.14);
# #   --text: #f2f0ff;
# #   --muted: #a9a4d4;
# #   --violet: #8b5cf6;
# #   --pink: #f472b6;
# #   --cyan: #22d3ee;
# # }

# # html, body, .stApp, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; color: var(--text); }
# # header[data-testid="stHeader"] { background: transparent; }
# # #MainMenu, footer { visibility: hidden; }
# # .block-container { max-width: 1180px; padding-top: 2.2rem; }

# # /* Aurora backdrop: the one big moment */
# # .stApp {
# #   background:
# #     radial-gradient(60rem 40rem at 10% -10%, rgba(139,92,246,.55), transparent 60%),
# #     radial-gradient(50rem 36rem at 100% 10%, rgba(34,211,238,.28), transparent 60%),
# #     radial-gradient(46rem 34rem at 60% 110%, rgba(244,114,182,.34), transparent 60%),
# #     var(--ink);
# #   background-attachment: fixed;
# # }
# # .stApp::before {
# #   content: ""; position: fixed; inset: -20%; z-index: 0; pointer-events: none;
# #   background: conic-gradient(from 0deg at 50% 50%, rgba(139,92,246,.18), rgba(34,211,238,.12), rgba(244,114,182,.18), rgba(139,92,246,.18));
# #   filter: blur(90px); animation: drift 38s linear infinite;
# # }
# # @keyframes drift { to { transform: rotate(360deg); } }
# # .block-container { position: relative; z-index: 1; }

# # /* Hero */
# # .hero { text-align: left; margin-bottom: 1.6rem; }
# # .hero h1 {
# #   font-family: 'Fraunces', serif; font-weight: 700; font-size: clamp(2.4rem, 6vw, 4.2rem);
# #   line-height: 1.02; margin: 0; letter-spacing: -.02em;
# #   background: linear-gradient(95deg, #fff 10%, #c4b5fd 45%, #f9a8d4 80%);
# #   -webkit-background-clip: text; background-clip: text; color: transparent;
# # }
# # .hero p { color: var(--muted); font-size: 1.1rem; margin: .7rem 0 0; max-width: 34rem; }

# # /* Panel titles */
# # h3, [data-testid="stSubheader"] { font-family: 'Fraunces', serif !important; font-weight: 500 !important; color: var(--text) !important; letter-spacing: -.01em; }

# # /* Glass chat panel */
# # [data-testid="stVerticalBlockBorderWrapper"] {
# #   background: var(--glass); border: 1px solid var(--edge) !important; border-radius: 26px !important;
# #   backdrop-filter: blur(22px) saturate(140%); -webkit-backdrop-filter: blur(22px) saturate(140%);
# #   box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), inset 0 1px 0 rgba(255,255,255,.12);
# # }

# # /* Messages */
# # [data-testid="stChatMessage"] {
# #   background: linear-gradient(135deg, rgba(139,92,246,.85), rgba(244,114,182,.75));
# #   border-radius: 20px 20px 6px 20px; padding: .9rem 1.1rem; margin-left: 18%;
# #   box-shadow: 0 12px 30px -12px rgba(139,92,246,.7);
# # }
# # [data-testid="stChatMessage"]:has([data-testid*="Assistant"]) {
# #   background: var(--glass); border: 1px solid var(--edge);
# #   border-radius: 20px 20px 20px 6px; margin-left: 0; margin-right: 18%; box-shadow: none;
# # }
# # [data-testid="stChatMessage"] p { color: #fff; line-height: 1.55; }

# # /* Empty state */
# # [data-testid="stAlert"] { background: transparent; border: 1px dashed var(--edge); border-radius: 18px; color: var(--muted); }

# # /* Voice recorder */
# # [data-testid="stAudioInput"] {
# #   border-radius: 22px; padding: .35rem; background: var(--glass); border: 1px solid var(--edge);
# #   animation: halo 3.6s ease-in-out infinite;
# # }
# # @keyframes halo {
# #   0%, 100% { box-shadow: 0 0 0 0 rgba(34,211,238,.0), 0 0 28px rgba(139,92,246,.25); }
# #   50%      { box-shadow: 0 0 0 6px rgba(34,211,238,.10), 0 0 46px rgba(34,211,238,.35); }
# # }
# # [data-testid="stAudioInput"] label p, .stTextArea label p { color: var(--muted) !important; font-size: .9rem; }
# # audio { width: 100%; border-radius: 14px; }

# # /* Text area */
# # .stTextArea [data-baseweb="textarea"],
# # .stTextArea [data-baseweb="base-input"] {
# #   background: rgba(10,8,32,.72) !important; border: 1px solid var(--edge) !important;
# #   border-radius: 18px !important; overflow: hidden; transition: border-color .2s, box-shadow .2s;
# # }
# # .stTextArea [data-baseweb="textarea"]:focus-within {
# #   border-color: var(--cyan) !important; box-shadow: 0 0 0 3px rgba(34,211,238,.28), 0 0 30px rgba(34,211,238,.25) !important;
# # }
# # .stTextArea textarea {
# #   background: transparent !important; color: #fff !important; -webkit-text-fill-color: #fff;
# #   padding: 1rem !important; font-size: 1rem; line-height: 1.5; caret-color: var(--cyan);
# # }
# # .stTextArea textarea::placeholder { color: #8e89bd !important; -webkit-text-fill-color: #8e89bd; opacity: 1; }

# # /* Audio recorder: dark inner bar instead of white */
# # [data-testid="stAudioInput"] div { background-color: transparent !important; }
# # [data-testid="stAudioInput"] > div:last-child, [data-testid="stAudioInput"] [data-baseweb] {
# #   background-color: rgba(10,8,32,.72) !important; border-radius: 16px !important;
# # }
# # [data-testid="stAudioInput"] span, [data-testid="stAudioInput"] p, [data-testid="stAudioInput"] code { color: #d9d4ff !important; }
# # [data-testid="stAudioInput"] svg { fill: var(--cyan) !important; color: var(--cyan) !important; }
# # [data-testid="stAudioInput"] button { background: rgba(255,255,255,.08) !important; border-radius: 12px !important; }

# # /* Buttons */
# # .stButton > button {
# #   border-radius: 16px; border: 1px solid var(--edge); background: var(--glass); color: var(--text);
# #   font-weight: 600; padding: .7rem 1.2rem; transition: transform .15s ease, box-shadow .15s ease;
# # }
# # .stButton > button:hover { transform: translateY(-2px); border-color: var(--cyan); color: #fff; }
# # .stButton > button[kind="primary"] {
# #   border: 0; font-size: 1.05rem; padding: .9rem 1.2rem;
# #   background: linear-gradient(95deg, var(--violet), var(--pink) 60%, #fb923c);
# #   box-shadow: 0 16px 40px -12px rgba(244,114,182,.75);
# # }
# # .stButton > button[kind="primary"]:hover { box-shadow: 0 20px 50px -10px rgba(244,114,182,.95); }
# # .stButton > button:focus-visible { outline: 3px solid var(--cyan); outline-offset: 2px; }

# # /* ---------- ANIMATION ---------- */

# # /* Headline: flowing gradient */
# # .hero h1 { background-size: 250% 100%; animation: flow 7s ease-in-out infinite alternate, rise .9s cubic-bezier(.2,.8,.2,1) both; }
# # @keyframes flow { from { background-position: 0% 50%; } to { background-position: 100% 50%; } }
# # @keyframes rise { from { opacity: 0; transform: translateY(28px); filter: blur(8px); } to { opacity: 1; transform: none; filter: none; } }
# # .hero p { animation: rise .9s .2s cubic-bezier(.2,.8,.2,1) both; }

# # /* Floating glow orbs */
# # .orb { position: fixed; z-index: 0; border-radius: 50%; pointer-events: none; filter: blur(2px); opacity: .75; }
# # .o1 { width: 18rem; height: 18rem; top: 8%;  left: -5rem;  background: radial-gradient(circle at 30% 30%, rgba(167,139,250,.9), transparent 70%); animation: float1 14s ease-in-out infinite; }
# # .o2 { width: 14rem; height: 14rem; top: 50%; right: -4rem; background: radial-gradient(circle at 30% 30%, rgba(34,211,238,.8), transparent 70%);  animation: float2 17s ease-in-out infinite; }
# # .o3 { width: 11rem; height: 11rem; bottom: 4%; left: 38%;  background: radial-gradient(circle at 30% 30%, rgba(244,114,182,.8), transparent 70%); animation: float3 12s ease-in-out infinite; }
# # @keyframes float1 { 0%,100% { transform: translate(0,0) scale(1); }   50% { transform: translate(70px,90px) scale(1.15); } }
# # @keyframes float2 { 0%,100% { transform: translate(0,0) scale(1); }   50% { transform: translate(-90px,-70px) scale(1.2); } }
# # @keyframes float3 { 0%,100% { transform: translate(0,0) scale(1); }   50% { transform: translate(60px,-80px) scale(.85); } }

# # /* Equalizer wave */
# # .wave { display: flex; align-items: center; gap: 6px; height: 46px; margin-top: 1.4rem; animation: rise .9s .4s both; }
# # .wave span { width: 5px; height: 100%; border-radius: 6px; background: linear-gradient(to top, var(--violet), var(--cyan)); transform-origin: center; animation: eq 1.1s ease-in-out infinite; }
# # .wave span:nth-child(odd)  { animation-duration: 1.4s; }
# # .wave span:nth-child(3n)   { animation-duration: .9s; background: linear-gradient(to top, var(--pink), var(--violet)); }
# # .wave span:nth-child(1)  { animation-delay: -.1s; } .wave span:nth-child(2)  { animation-delay: -.5s; }
# # .wave span:nth-child(3)  { animation-delay: -.9s; } .wave span:nth-child(4)  { animation-delay: -.3s; }
# # .wave span:nth-child(5)  { animation-delay: -.7s; } .wave span:nth-child(6)  { animation-delay: -.2s; }
# # .wave span:nth-child(7)  { animation-delay: -.6s; } .wave span:nth-child(8)  { animation-delay: -.4s; }
# # .wave span:nth-child(9)  { animation-delay: -.8s; } .wave span:nth-child(10) { animation-delay: -.15s; }
# # .wave span:nth-child(11) { animation-delay: -.55s; } .wave span:nth-child(12) { animation-delay: -.95s; }
# # .wave span:nth-child(13) { animation-delay: -.35s; } .wave span:nth-child(14) { animation-delay: -.75s; }
# # @keyframes eq { 0%,100% { transform: scaleY(.15); } 50% { transform: scaleY(1); } }

# # /* Panels slide in one after the other */
# # [data-testid="stHorizontalBlock"] > div { animation: rise .9s cubic-bezier(.2,.8,.2,1) both; }
# # [data-testid="stHorizontalBlock"] > div:nth-child(1) { animation-delay: .45s; }
# # [data-testid="stHorizontalBlock"] > div:nth-child(2) { animation-delay: .65s; }

# # /* Messages pop in */
# # @keyframes pop { 0% { opacity: 0; transform: translateY(18px) scale(.92); } 60% { transform: translateY(-3px) scale(1.02); } 100% { opacity: 1; transform: none; } }
# # [data-testid="stChatMessage"] { animation: pop .55s cubic-bezier(.2,.9,.3,1.2) both; }

# # /* Chat panel: slow breathing glow on its edge */
# # [data-testid="stVerticalBlockBorderWrapper"] { animation: breathe 6s ease-in-out infinite; }
# # @keyframes breathe {
# #   0%,100% { box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), 0 0 0 0 rgba(139,92,246,0), inset 0 1px 0 rgba(255,255,255,.12); }
# #   50%     { box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), 0 0 40px 0 rgba(139,92,246,.35), inset 0 1px 0 rgba(255,255,255,.12); }
# # }

# # /* Send button: moving gradient + light sweep + pulse */
# # .stButton > button[kind="primary"] {
# #   position: relative; overflow: hidden; background-size: 220% 100%;
# #   animation: slide 5s ease-in-out infinite alternate, pulse 2.8s ease-in-out infinite;
# # }
# # .stButton > button[kind="primary"]::after {
# #   content: ""; position: absolute; top: 0; bottom: 0; width: 45%; left: -60%;
# #   background: linear-gradient(100deg, transparent, rgba(255,255,255,.55), transparent);
# #   transform: skewX(-20deg); animation: sweep 3.4s ease-in-out infinite;
# # }
# # .stButton > button[kind="primary"]:active { transform: scale(.97); }
# # @keyframes slide { from { background-position: 0% 50%; } to { background-position: 100% 50%; } }
# # @keyframes sweep { 0% { left: -60%; } 55%,100% { left: 130%; } }
# # @keyframes pulse { 0%,100% { transform: scale(1); } 50% { transform: scale(1.015); } }

# # /* Button text: always readable, never cut off */
# # .stButton > button p { color: #fff !important; white-space: normal; overflow: visible; text-overflow: clip; line-height: 1.25; position: relative; z-index: 2; }
# # .stButton > button[kind="primary"] p { font-weight: 700; text-shadow: 0 1px 8px rgba(60,10,90,.55); }
# # .stButton > button[kind="primary"] {
# #   background-image: linear-gradient(95deg, #7c3aed, #db2777 55%, #ea580c);
# # }
# # .stButton > button[kind="primary"]::after { background: linear-gradient(100deg, transparent, rgba(255,255,255,.28), transparent); }

# # /* Starter buttons lift with a glow */
# # .stButton > button:not([kind="primary"]):hover { box-shadow: 0 10px 30px -10px rgba(34,211,238,.6); }

# # @media (prefers-reduced-motion: reduce) {
# #   *, *::before, *::after { animation: none !important; transition: none !important; }
# # }
# # </style>
# # """,
# #     unsafe_allow_html=True,
# # )

# # st.markdown(
# #     """
# # <div class="orb o1"></div><div class="orb o2"></div><div class="orb o3"></div>
# # <div class="hero">
# #   <h1>Speak it. Write it.<br>Say it better.</h1>
# #   <p>Your personal English tutor. Record your voice or type a message, then refine it before you send.</p>
# #   <div class="wave" aria-hidden="true">
# #     <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
# #     <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
# #   </div>
# # </div>
# # """,
# #     unsafe_allow_html=True,
# # )

# # # --------------------------------------------------
# # # SESSION STATE
# # # --------------------------------------------------

# # if "messages" not in st.session_state:
# #     st.session_state.messages = []

# # if "draft" not in st.session_state:
# #     st.session_state.draft = ""
# # if "selected_instruction" not in st.session_state:
# #     st.session_state.selected_instruction = ""

# # if "last_transcribed_audio_hash" not in st.session_state:
# #     st.session_state.last_transcribed_audio_hash = None

# # # Initialize the Tutor database and create one persistent conversation
# # # session for this Streamlit browser session.
# # if "tutor_session_id" not in st.session_state:
# #     tutor.init_db()
# #     st.session_state.tutor_session_id = tutor.create_conversation_session()


# # def send_message():
# #     text = st.session_state.draft.strip()

# #     if not text:
# #         return

# #     # Show the learner's exact final text in the conversation.
# #     st.session_state.messages.append({
# #         "role": "user",
# #         "content": text,
# #     })

# #     try:
# #         # Send the edited transcription directly to the existing Tutor pipeline.
# #         with st.spinner("Tutor is thinking..."):
# #             answer = tutor.main(
# #                 user_message=text,
# #                 session_id=st.session_state.tutor_session_id,
# #             )

# #         if answer:
# #             st.session_state.messages.append({
# #                 "role": "assistant",
# #                 "content": answer,
# #             })
# #             # Clear the editor only after Tutor returns a response.
# #             st.session_state.draft = ""
# #         else:
# #             st.session_state.messages.append({
# #                 "role": "assistant",
# #                 "content": (
# #                     "Tutor did not return a response. "
# #                     "Your text is still in the editor so you can retry."
# #                 ),
# #             })

# #     except Exception as error:
# #         st.session_state.messages.append({
# #             "role": "assistant",
# #             "content": f"Tutor error: {error}. Your text is still in the editor.",
# #         })


# # def use_starter(text):
# #     st.session_state.selected_instruction = text


# # # --------------------------------------------------
# # # LAYOUT
# # # --------------------------------------------------

# # left, right = st.columns([1.35, 1], gap="large")

# # # --------------------------------------------------
# # # CONVERSATION DISPLAY
# # # --------------------------------------------------

# # with left:
# #     st.subheader("Conversation")
# #     chat_container = st.container(height=520, border=True)

# #     with chat_container:
# #         if not st.session_state.messages:
# #             st.info("Nothing here yet. Record or type a message to start.")
# #         for message in st.session_state.messages:
# #             with st.chat_message(message["role"]):
# #                 st.markdown(message["content"])

# # # --------------------------------------------------
# # # VOICE + MESSAGE EDITOR
# # # --------------------------------------------------

# # # with right:
# # #     st.subheader("Voice input")
# # #     audio_data = st.audio_input("Tap the mic and speak", key="voice_recording")

# # #     if audio_data is not None:
# # #         st.audio(audio_data)
# # #         st.info("Recording received. Whisper transcription will be connected in the next stage.")

# # #     st.subheader("Your message")
# # #     st.text_area(
# # #         "Write your message or edit your transcription here:",
# # #         key="draft",
# # #         height=140,
# # #         placeholder="Type your English message...",
# # #     )

# # #     starters = [
# # #         "Practice small talk",
# # #         "Correct my grammar",
# # #     ]
# # #     c1, c2 = st.columns(2)
# # #     for col, s in zip((c1, c2), starters):
# # #         col.button(s, key=f"starter_{s}", on_click=use_starter, args=(s,), use_container_width=True)

# # #     st.button(
# # #         "Send message",
# # #         type="primary",
# # #         use_container_width=True,
# # #         on_click=send_message,
# # #     )

# # # --------------------------------------------------
# # # VOICE + MESSAGE EDITOR
# # # --------------------------------------------------

# # with right:

# #     st.subheader("Voice input")

# #     audio_data = st.audio_input(
# #         "Tap the mic and speak",
# #         key="voice_recording"
# #     )

# #     if audio_data is not None:

# #         audio_bytes = audio_data.getvalue()

# #         # Identify this recording to avoid transcribing it again
# #         audio_hash = hashlib.sha256(audio_bytes).hexdigest()

# #         if audio_hash != st.session_state.last_transcribed_audio_hash:

# #             st.audio(audio_data)

# #             with st.spinner("Transcribing your voice with Whisper..."):

# #                 try:
# #                     # Save the browser recording as a WAV file
# #                     folder = Path("audio_recordings")
# #                     folder.mkdir(parents=True, exist_ok=True)

# #                     filename = datetime.now().strftime(
# #                         "recording_%Y%m%d_%H%M%S_%f.wav"
# #                     )

# #                     audio_path = folder / filename

# #                     audio_path.write_bytes(audio_bytes)

# #                     # Load the existing Whisper model
# #                     speech_model = load_speech_model()

# #                     # Convert audio into text
# #                     transcription = speech_model.transcribe(
# #                         str(audio_path)
# #                     )

# #                     # Populate the editable text box
# #                     st.session_state.draft = transcription

# #                     # Mark this recording as processed
# #                     st.session_state.last_transcribed_audio_hash = audio_hash

# #                     st.success("Transcription completed!")

# #                 except Exception as e:
# #                     st.error(f"Transcription failed: {e}")

# #         else:
# #             st.audio(audio_data)

# #     st.subheader("Your message")

# #     st.text_area(
# #         "Write your message or edit your transcription here:",
# #         key="draft",
# #         height=140,
# #         placeholder="Type your English message...",
# #     )

# #     starters = [
# #         "Practice small talk",
# #         "Correct my grammar",
# #     ]

# #     c1, c2 = st.columns(2)

# #     for col, s in zip((c1, c2), starters):
# #         col.button(
# #             s,
# #             key=f"starter_{s}",
# #             on_click=use_starter,
# #             args=(s,),
# #             use_container_width=True
# #         )

# #     st.button(
# #         "Send message",
# #         type="primary",
# #         use_container_width=True,
# #         on_click=send_message,
# #     )


# # import streamlit as st
# # import hashlib
# # from pathlib import Path
# # from datetime import datetime

# # import tutor
# # from speech_to_text import SpeechToText
# # from tts import generate_speech


# # @st.cache_resource
# # def load_speech_model():
# #     return SpeechToText(model_name="tiny")


# # # --------------------------------------------------
# # # PAGE CONFIGURATION
# # # --------------------------------------------------

# # st.set_page_config(page_title="English Tutor", page_icon="🎓", layout="wide")


# # # --------------------------------------------------
# # # THEME (CSS)
# # # --------------------------------------------------

# # st.markdown(
# #     """
# # <style>
# # @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap');

# # :root {
# #   --ink: #0d0b24;
# #   --glass: rgba(255,255,255,.06);
# #   --edge: rgba(255,255,255,.14);
# #   --text: #f2f0ff;
# #   --muted: #a9a4d4;
# #   --violet: #8b5cf6;
# #   --pink: #f472b6;
# #   --cyan: #22d3ee;
# # }

# # html, body, .stApp, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; color: var(--text); }
# # header[data-testid="stHeader"] { background: transparent; }
# # #MainMenu, footer { visibility: hidden; }
# # .block-container { max-width: 1180px; padding-top: 2.2rem; }

# # /* Aurora backdrop */
# # .stApp {
# #   background:
# #     radial-gradient(60rem 40rem at 10% -10%, rgba(139,92,246,.55), transparent 60%),
# #     radial-gradient(50rem 36rem at 100% 10%, rgba(34,211,238,.28), transparent 60%),
# #     radial-gradient(46rem 34rem at 60% 110%, rgba(244,114,182,.34), transparent 60%),
# #     var(--ink);
# #   background-attachment: fixed;
# # }
# # .stApp::before {
# #   content: ""; position: fixed; inset: -20%; z-index: 0; pointer-events: none;
# #   background: conic-gradient(from 0deg at 50% 50%, rgba(139,92,246,.18), rgba(34,211,238,.12), rgba(244,114,182,.18), rgba(139,92,246,.18));
# #   filter: blur(90px); animation: drift 38s linear infinite;
# # }
# # @keyframes drift { to { transform: rotate(360deg); } }
# # .block-container { position: relative; z-index: 1; }

# # /* Hero */
# # .hero { text-align: left; margin-bottom: 1.6rem; }
# # .hero h1 {
# #   font-family: 'Fraunces', serif; font-weight: 700; font-size: clamp(2.4rem, 6vw, 4.2rem);
# #   line-height: 1.02; margin: 0; letter-spacing: -.02em;
# #   background: linear-gradient(95deg, #fff 10%, #c4b5fd 45%, #f9a8d4 80%);
# #   -webkit-background-clip: text; background-clip: text; color: transparent;
# # }
# # .hero p { color: var(--muted); font-size: 1.1rem; margin: .7rem 0 0; max-width: 34rem; }

# # /* Panel titles */
# # h3, [data-testid="stSubheader"] { font-family: 'Fraunces', serif !important; font-weight: 500 !important; color: var(--text) !important; letter-spacing: -.01em; }

# # /* Glass chat panel */
# # [data-testid="stVerticalBlockBorderWrapper"] {
# #   background: var(--glass); border: 1px solid var(--edge) !important; border-radius: 26px !important;
# #   backdrop-filter: blur(22px) saturate(140%); -webkit-backdrop-filter: blur(22px) saturate(140%);
# #   box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), inset 0 1px 0 rgba(255,255,255,.12);
# # }

# # /* Messages */
# # [data-testid="stChatMessage"] {
# #   background: linear-gradient(135deg, rgba(139,92,246,.85), rgba(244,114,182,.75));
# #   border-radius: 20px 20px 6px 20px; padding: .9rem 1.1rem; margin-left: 18%;
# #   box-shadow: 0 12px 30px -12px rgba(139,92,246,.7);
# # }
# # [data-testid="stChatMessage"]:has([data-testid*="Assistant"]) {
# #   background: var(--glass); border: 1px solid var(--edge);
# #   border-radius: 20px 20px 20px 6px; margin-left: 0; margin-right: 18%; box-shadow: none;
# # }
# # [data-testid="stChatMessage"] p { color: #fff; line-height: 1.55; }

# # /* Empty state */
# # [data-testid="stAlert"] { background: transparent; border: 1px dashed var(--edge); border-radius: 18px; color: var(--muted); }

# # /* Voice recorder */
# # [data-testid="stAudioInput"] {
# #   border-radius: 22px; padding: .35rem; background: var(--glass); border: 1px solid var(--edge);
# #   animation: halo 3.6s ease-in-out infinite;
# # }
# # @keyframes halo {
# #   0%, 100% { box-shadow: 0 0 0 0 rgba(34,211,238,.0), 0 0 28px rgba(139,92,246,.25); }
# #   50%      { box-shadow: 0 0 0 6px rgba(34,211,238,.10), 0 0 46px rgba(34,211,238,.35); }
# # }
# # [data-testid="stAudioInput"] label p, .stTextArea label p { color: var(--muted) !important; font-size: .9rem; }
# # audio { width: 100%; border-radius: 14px; }

# # /* Text area */
# # .stTextArea [data-baseweb="textarea"],
# # .stTextArea [data-baseweb="base-input"] {
# #   background: rgba(10,8,32,.72) !important; border: 1px solid var(--edge) !important;
# #   border-radius: 18px !important; overflow: hidden; transition: border-color .2s, box-shadow .2s;
# # }
# # .stTextArea [data-baseweb="textarea"]:focus-within {
# #   border-color: var(--cyan) !important; box-shadow: 0 0 0 3px rgba(34,211,238,.28), 0 0 30px rgba(34,211,238,.25) !important;
# # }
# # .stTextArea textarea {
# #   background: transparent !important; color: #fff !important; -webkit-text-fill-color: #fff;
# #   padding: 1rem !important; font-size: 1rem; line-height: 1.5; caret-color: var(--cyan);
# # }
# # .stTextArea textarea::placeholder { color: #8e89bd !important; -webkit-text-fill-color: #8e89bd; opacity: 1; }

# # /* Audio recorder: dark inner bar */
# # [data-testid="stAudioInput"] div { background-color: transparent !important; }
# # [data-testid="stAudioInput"] > div:last-child, [data-testid="stAudioInput"] [data-baseweb] {
# #   background-color: rgba(10,8,32,.72) !important; border-radius: 16px !important;
# # }
# # [data-testid="stAudioInput"] span, [data-testid="stAudioInput"] p, [data-testid="stAudioInput"] code { color: #d9d4ff !important; }
# # [data-testid="stAudioInput"] svg { fill: var(--cyan) !important; color: var(--cyan) !important; }
# # [data-testid="stAudioInput"] button { background: rgba(255,255,255,.08) !important; border-radius: 12px !important; }

# # /* Buttons */
# # .stButton > button {
# #   border-radius: 16px; border: 1px solid var(--edge); background: var(--glass); color: var(--text);
# #   font-weight: 600; padding: .7rem 1.2rem; transition: transform .15s ease, box-shadow .15s ease;
# # }
# # .stButton > button:hover { transform: translateY(-2px); border-color: var(--cyan); color: #fff; }
# # .stButton > button[kind="primary"] {
# #   border: 0; font-size: 1.05rem; padding: .9rem 1.2rem;
# #   background: linear-gradient(95deg, var(--violet), var(--pink) 60%, #fb923c);
# #   box-shadow: 0 16px 40px -12px rgba(244,114,182,.75);
# # }
# # .stButton > button[kind="primary"]:hover { box-shadow: 0 20px 50px -10px rgba(244,114,182,.95); }
# # .stButton > button:focus-visible { outline: 3px solid var(--cyan); outline-offset: 2px; }

# # /* Animations */
# # .hero h1 { background-size: 250% 100%; animation: flow 7s ease-in-out infinite alternate, rise .9s cubic-bezier(.2,.8,.2,1) both; }
# # @keyframes flow { from { background-position: 0% 50%; } to { background-position: 100% 50%; } }
# # @keyframes rise { from { opacity: 0; transform: translateY(28px); filter: blur(8px); } to { opacity: 1; transform: none; filter: none; } }
# # .hero p { animation: rise .9s .2s cubic-bezier(.2,.8,.2,1) both; }
# # .orb { position: fixed; z-index: 0; border-radius: 50%; pointer-events: none; filter: blur(2px); opacity: .75; }
# # .o1 { width: 18rem; height: 18rem; top: 8%; left: -5rem; background: radial-gradient(circle at 30% 30%, rgba(167,139,250,.9), transparent 70%); animation: float1 14s ease-in-out infinite; }
# # .o2 { width: 14rem; height: 14rem; top: 50%; right: -4rem; background: radial-gradient(circle at 30% 30%, rgba(34,211,238,.8), transparent 70%); animation: float2 17s ease-in-out infinite; }
# # .o3 { width: 11rem; height: 11rem; bottom: 4%; left: 38%; background: radial-gradient(circle at 30% 30%, rgba(244,114,182,.8), transparent 70%); animation: float3 12s ease-in-out infinite; }
# # @keyframes float1 { 0%,100% { transform: translate(0,0) scale(1); } 50% { transform: translate(70px,90px) scale(1.15); } }
# # @keyframes float2 { 0%,100% { transform: translate(0,0) scale(1); } 50% { transform: translate(-90px,-70px) scale(1.2); } }
# # @keyframes float3 { 0%,100% { transform: translate(0,0) scale(1); } 50% { transform: translate(60px,-80px) scale(.85); } }
# # .wave { display: flex; align-items: center; gap: 6px; height: 46px; margin-top: 1.4rem; animation: rise .9s .4s both; }
# # .wave span { width: 5px; height: 100%; border-radius: 6px; background: linear-gradient(to top, var(--violet), var(--cyan)); transform-origin: center; animation: eq 1.1s ease-in-out infinite; }
# # .wave span:nth-child(odd) { animation-duration: 1.4s; }
# # .wave span:nth-child(3n) { animation-duration: .9s; background: linear-gradient(to top, var(--pink), var(--violet)); }
# # .wave span:nth-child(1) { animation-delay: -.1s; } .wave span:nth-child(2) { animation-delay: -.5s; }
# # .wave span:nth-child(3) { animation-delay: -.9s; } .wave span:nth-child(4) { animation-delay: -.3s; }
# # .wave span:nth-child(5) { animation-delay: -.7s; } .wave span:nth-child(6) { animation-delay: -.2s; }
# # .wave span:nth-child(7) { animation-delay: -.6s; } .wave span:nth-child(8) { animation-delay: -.4s; }
# # .wave span:nth-child(9) { animation-delay: -.8s; } .wave span:nth-child(10) { animation-delay: -.15s; }
# # .wave span:nth-child(11) { animation-delay: -.55s; } .wave span:nth-child(12) { animation-delay: -.95s; }
# # .wave span:nth-child(13) { animation-delay: -.35s; } .wave span:nth-child(14) { animation-delay: -.75s; }
# # @keyframes eq { 0%,100% { transform: scaleY(.15); } 50% { transform: scaleY(1); } }
# # [data-testid="stHorizontalBlock"] > div { animation: rise .9s cubic-bezier(.2,.8,.2,1) both; }
# # [data-testid="stHorizontalBlock"] > div:nth-child(1) { animation-delay: .45s; }
# # [data-testid="stHorizontalBlock"] > div:nth-child(2) { animation-delay: .65s; }
# # @keyframes pop { 0% { opacity: 0; transform: translateY(18px) scale(.92); } 60% { transform: translateY(-3px) scale(1.02); } 100% { opacity: 1; transform: none; } }
# # [data-testid="stChatMessage"] { animation: pop .55s cubic-bezier(.2,.9,.3,1.2) both; }
# # [data-testid="stVerticalBlockBorderWrapper"] { animation: breathe 6s ease-in-out infinite; }
# # @keyframes breathe {
# #   0%,100% { box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), 0 0 0 0 rgba(139,92,246,0), inset 0 1px 0 rgba(255,255,255,.12); }
# #   50% { box-shadow: 0 30px 80px -30px rgba(0,0,0,.7), 0 0 40px 0 rgba(139,92,246,.35), inset 0 1px 0 rgba(255,255,255,.12); }
# # }
# # .stButton > button[kind="primary"] {
# #   position: relative; overflow: hidden; background-size: 220% 100%;
# #   animation: slide 5s ease-in-out infinite alternate, pulse 2.8s ease-in-out infinite;
# # }
# # .stButton > button[kind="primary"]::after {
# #   content: ""; position: absolute; top: 0; bottom: 0; width: 45%; left: -60%;
# #   background: linear-gradient(100deg, transparent, rgba(255,255,255,.55), transparent);
# #   transform: skewX(-20deg); animation: sweep 3.4s ease-in-out infinite;
# # }
# # .stButton > button[kind="primary"]:active { transform: scale(.97); }
# # @keyframes slide { from { background-position: 0% 50%; } to { background-position: 100% 50%; } }
# # @keyframes sweep { 0% { left: -60%; } 55%,100% { left: 130%; } }
# # @keyframes pulse { 0%,100% { transform: scale(1); } 50% { transform: scale(1.015); } }
# # .stButton > button p { color: #fff !important; white-space: normal; overflow: visible; text-overflow: clip; line-height: 1.25; position: relative; z-index: 2; }
# # .stButton > button[kind="primary"] p { font-weight: 700; text-shadow: 0 1px 8px rgba(60,10,90,.55); }
# # .stButton > button[kind="primary"] { background-image: linear-gradient(95deg, #7c3aed, #db2777 55%, #ea580c); }
# # .stButton > button[kind="primary"]::after { background: linear-gradient(100deg, transparent, rgba(255,255,255,.28), transparent); }
# # .stButton > button:not([kind="primary"]):hover { box-shadow: 0 10px 30px -10px rgba(34,211,238,.6); }
# # @media (prefers-reduced-motion: reduce) {
# #   *, *::before, *::after { animation: none !important; transition: none !important; }
# # }
# # </style>
# # """,
# #     unsafe_allow_html=True,
# # )

# # st.markdown(
# #     """
# # <div class="orb o1"></div><div class="orb o2"></div><div class="orb o3"></div>
# # <div class="hero">
# #   <h1>Speak it. Write it.<br>Say it better.</h1>
# #   <p>Your personal English tutor. Record your voice or type a message, then refine it before you send.</p>
# #   <div class="wave" aria-hidden="true">
# #     <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
# #     <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
# #   </div>
# # </div>
# # """,
# #     unsafe_allow_html=True,
# # )


# # # --------------------------------------------------
# # # SESSION STATE
# # # --------------------------------------------------

# # if "messages" not in st.session_state:
# #     st.session_state.messages = []

# # if "draft" not in st.session_state:
# #     st.session_state.draft = ""

# # if "selected_instruction" not in st.session_state:
# #     st.session_state.selected_instruction = ""

# # if "last_transcribed_audio_hash" not in st.session_state:
# #     st.session_state.last_transcribed_audio_hash = None

# # if "tutor_session_id" not in st.session_state:
# #     tutor.init_db()
# #     st.session_state.tutor_session_id = tutor.create_conversation_session()


# # def prepare_speech_text(answer):
# #     """
# #     Remove standalone section headings before sending the tutor's answer to TTS.
# #     Keep the actual correction, explanation, and answer content.
# #     """
# #     if not isinstance(answer, str):
# #         answer = str(answer)

# #     headings_to_skip = {
# #         "english correction",
# #         "why / more natural english",
# #         "answer",
# #     }

# #     cleaned_lines = []
# #     for line in answer.splitlines():
# #         if line.strip().rstrip(":").strip().lower() in headings_to_skip:
# #             continue
# #         cleaned_lines.append(line)

# #     return "\n".join(cleaned_lines).strip()


# # def send_message():
# #     text = st.session_state.draft.strip()

# #     if not text:
# #         return

# #     # Show the learner's exact final text in the conversation.
# #     st.session_state.messages.append({
# #         "role": "user",
# #         "content": text,
# #     })

# #     try:
# #         # Send the edited transcription or typed text through the existing Tutor pipeline.
# #         with st.spinner("Tutor is thinking..."):
# #             answer = tutor.main(
# #                 user_message=text,
# #                 session_id=st.session_state.tutor_session_id,
# #             )

# #         if answer:
# #             assistant_message = {
# #                 "role": "assistant",
# #                 "content": answer,
# #                 "audio_path": None,
# #                 "tts_error": None,
# #             }

# #             # Generate spoken audio without allowing a TTS failure to
# #             # discard the tutor's written answer.
# #             speech_text = prepare_speech_text(answer)

# #             if speech_text:
# #                 try:
# #                     with st.spinner("Your tutor is preparing her voice..."):
# #                         audio_path = generate_speech(speech_text)

# #                     if audio_path:
# #                         assistant_message["audio_path"] = str(audio_path)
# #                     else:
# #                         assistant_message["tts_error"] = (
# #                             "The tutor replied, but the speech engine did not return an audio file."
# #                         )

# #                 except Exception as tts_error:
# #                     assistant_message["tts_error"] = (
# #                         f"The tutor replied in text, but speech generation failed: {tts_error}"
# #                     )

# #             st.session_state.messages.append(assistant_message)

# #             # Clear the editor only after Tutor returns a response.
# #             st.session_state.draft = ""

# #         else:
# #             st.session_state.messages.append({
# #                 "role": "assistant",
# #                 "content": (
# #                     "Tutor did not return a response. "
# #                     "Your text is still in the editor so you can retry."
# #                 ),
# #                 "audio_path": None,
# #             })

# #     except Exception as error:
# #         st.session_state.messages.append({
# #             "role": "assistant",
# #             "content": f"Tutor error: {error}. Your text is still in the editor.",
# #             "audio_path": None,
# #         })


# # def use_starter(text):
# #     st.session_state.selected_instruction = text
# #     st.session_state.draft = text


# # # --------------------------------------------------
# # # LAYOUT
# # # --------------------------------------------------

# # left, right = st.columns([1.35, 1], gap="large")


# # # --------------------------------------------------
# # # CONVERSATION DISPLAY
# # # --------------------------------------------------

# # with left:
# #     st.subheader("Conversation")
# #     chat_container = st.container(height=520, border=True)

# #     with chat_container:
# #         if not st.session_state.messages:
# #             st.info("Nothing here yet. Record or type a message to start.")

# #         for message in st.session_state.messages:
# #             with st.chat_message(message["role"]):
# #                 st.markdown(message["content"])

# #                 # Display audio directly beneath the tutor's written response.
# #                 audio_path = message.get("audio_path")
# #                 if message["role"] == "assistant" and audio_path:
# #                     try:
# #                         audio_file = Path(audio_path)
# #                         if audio_file.is_file():
# #                             st.audio(str(audio_file), format="audio/mp3")
# #                         else:
# #                             st.warning(
# #                                 "The tutor's audio file is no longer available. "
# #                                 "The written response is still here."
# #                             )
# #                     except Exception as audio_error:
# #                         st.warning(f"Could not load the tutor's audio: {audio_error}")

# #                 tts_error = message.get("tts_error")
# #                 if message["role"] == "assistant" and tts_error:
# #                     st.caption(tts_error)


# # # --------------------------------------------------
# # # VOICE + MESSAGE EDITOR
# # # --------------------------------------------------

# # with right:
# #     st.subheader("Voice input")

# #     audio_data = st.audio_input(
# #         "Tap the mic and speak",
# #         key="voice_recording"
# #     )

# #     if audio_data is not None:
# #         audio_bytes = audio_data.getvalue()

# #         # Identify this recording to avoid transcribing it again.
# #         audio_hash = hashlib.sha256(audio_bytes).hexdigest()

# #         if audio_hash != st.session_state.last_transcribed_audio_hash:
# #             st.audio(audio_data)

# #             with st.spinner("Transcribing your voice with Whisper..."):
# #                 try:
# #                     folder = Path("audio_recordings")
# #                     folder.mkdir(parents=True, exist_ok=True)

# #                     filename = datetime.now().strftime(
# #                         "recording_%Y%m%d_%H%M%S_%f.wav"
# #                     )

# #                     audio_path = folder / filename
# #                     audio_path.write_bytes(audio_bytes)

# #                     speech_model = load_speech_model()
# #                     transcription = speech_model.transcribe(str(audio_path))

# #                     # Populate the editable text box.
# #                     st.session_state.draft = transcription

# #                     # Mark this recording as processed.
# #                     st.session_state.last_transcribed_audio_hash = audio_hash

# #                     st.success("Transcription completed!")

# #                 except Exception as error:
# #                     st.error(f"Transcription failed: {error}")

# #         else:
# #             st.audio(audio_data)

# #     st.subheader("Your message")

# #     st.text_area(
# #         "Write your message or edit your transcription here:",
# #         key="draft",
# #         height=140,
# #         placeholder="Type your English message...",
# #     )

# #     starters = [
# #         "Practice small talk",
# #         "Correct my grammar",
# #     ]

# #     c1, c2 = st.columns(2)

# #     for col, starter in zip((c1, c2), starters):
# #         col.button(
# #             starter,
# #             key=f"starter_{starter}",
# #             on_click=use_starter,
# #             args=(starter,),
# #             use_container_width=True
# #         )

# #     st.button(
# #         "Send message",
# #         type="primary",
# #         use_container_width=True,
# #         on_click=send_message,
# #     )


# # 12/12/2026
# # import difflib
# # import hashlib
# # import html
# # import re
# # from datetime import datetime
# # from pathlib import Path

# # import streamlit as st

# # import tutor
# # from avatar import render_avatar
# # from speech_to_text import SpeechToText
# # from tts import generate_speech

# # AVATAR_PATH = Path(__file__).parent / "tutor_avatar.png"


# # @st.cache_resource
# # def load_speech_model():
# #     return SpeechToText(model_name="tiny")


# # # --------------------------------------------------
# # # PAGE + THEME
# # # --------------------------------------------------

# # st.set_page_config(page_title="English Tutor", page_icon="🎓", layout="wide")

# # st.markdown(
# #     """
# # <style>
# # @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
# # :root { --cyan:#22d3ee; --pink:#f472b6; --card:#1a1a2e; --edge:rgba(255,255,255,.08); --muted:#9c9cba; }

# # html, body, .stApp, [class*="css"] { font-family:'Inter',system-ui,sans-serif; color:#f2f0ff; }
# # .stApp { background: radial-gradient(60rem 34rem at 50% 28%, rgba(34,211,238,.07), transparent 65%), #080818; }
# # header[data-testid="stHeader"] { background:transparent; }
# # #MainMenu, footer { visibility:hidden; }
# # .block-container { max-width:1180px; padding-top:2.4rem; padding-bottom:4rem; }

# # /* HUD cards */
# # .hud-card { background:var(--card); border:1px solid var(--edge); border-radius:16px; padding:15px 20px; margin-bottom:14px; }
# # .hud-label { font-size:12.5px; color:var(--muted); letter-spacing:.03em; text-transform:uppercase; margin-bottom:6px; }
# # .hud-value { font-size:16px; font-weight:500; line-height:1.4; }
# # .hud-value .old { color:var(--pink); font-weight:600; }
# # .hud-value .new { color:var(--cyan); font-weight:600; }
# # .hud-muted { color:var(--muted); }
# # .hud-score .num { font-size:40px; font-weight:600; color:var(--cyan); line-height:1.1; }
# # .hud-score .sub { font-size:14px; margin:2px 0 12px; }
# # .hud-bar { height:8px; border-radius:99px; background:rgba(255,255,255,.1); overflow:hidden; }
# # .hud-bar > div { height:100%; border-radius:99px; background:linear-gradient(90deg,#22d3ee,#38bdf8); }
# # .caption { text-align:center; font-size:20px; line-height:1.45; min-height:3rem; padding:0 1rem; margin-top:-.6rem; }


# # /* Bottom bar */
# # .st-key-hudbar {
# #     max-width: 760px;
# #     margin: 1.2rem auto 0;
# # }

# # /* Text input: all internal layers */
# # .st-key-hudbar [data-testid="stTextInput"],
# # .st-key-hudbar [data-baseweb="input"],
# # .st-key-hudbar [data-baseweb="base-input"],
# # .st-key-hudbar [data-baseweb="input"] > div {
# #     background-color: #0b1625 !important;
# #     border: 1px solid rgba(34, 211, 238, .35) !important;
# #     border-radius: 16px !important;
# #     box-shadow: none !important;
# # }

# # /* Actual typed text */
# # .st-key-hudbar input,
# # .st-key-hudbar input[type="text"] {
# #     background-color: #0b1625 !important;
# #     color: #e6faff !important;
# #     -webkit-text-fill-color: #e6faff !important;
# #     caret-color: #22d3ee !important;
# #     padding: .95rem 1rem !important;
# #     border: none !important;
# # }

# # /* Placeholder */
# # .st-key-hudbar input::placeholder {
# #     color: #829bad !important;
# #     -webkit-text-fill-color: #829bad !important;
# #     opacity: 1 !important;
# # }

# # /* Focus */
# # .st-key-hudbar [data-baseweb="input"]:focus-within,
# # .st-key-hudbar [data-baseweb="base-input"]:focus-within {
# #     border-color: #22d3ee !important;
# #     box-shadow: 0 0 0 3px rgba(34, 211, 238, .18) !important;
# # }

# # /* Text input label */
# # .st-key-hudbar label {
# #     color: #d9f7ff !important;
# # }

# # /* Voice recorder */
# # [data-testid="stAudioInput"] {
# #     background: transparent !important;
# #     border: 0 !important;
# #     padding: 0 !important;
# # }

# # [data-testid="stAudioInput"] > div {
# #     background: #0c1f2b !important;
# #     border: 1px solid rgba(34, 211, 238, .45) !important;
# #     border-radius: 999px !important;
# # }

# # [data-testid="stAudioInput"] button {
# #     background: #22d3ee !important;
# #     border-radius: 50% !important;
# # }

# # [data-testid="stAudioInput"] span,
# # [data-testid="stAudioInput"] p {
# #     color: #bdefff !important;
# # }

# # /* Buttons */
# # .stButton > button {
# #     border-radius: 16px;
# #     border: 1px solid rgba(255,255,255,.08);
# #     background: rgba(255,255,255,.05);
# #     color: #f2f0ff !important;
# #     font-weight: 600;
# # }

# # .stButton > button:hover {
# #     border-color: #22d3ee !important;
# #     color: #fff !important;
# # }

# # .stButton > button[kind="primary"] {
# #     border: 0;
# #     padding: .85rem 1rem;
# #     background: linear-gradient(95deg,#7c3aed,#db2777) !important;
# #     box-shadow: 0 12px 30px -12px rgba(219,39,119,.8);
# # }

# # .stButton > button p {
# #     color: #fff !important;
# #     font-weight: 600;
# # }
# # /* Voice recorder, compact cyan pill */
# # [data-testid="stAudioInput"] { background:transparent; border:0; padding:0; }
# # [data-testid="stAudioInput"] > div { background:#0c1f2b !important; border:1px solid rgba(34,211,238,.45) !important; border-radius:999px !important; }
# # [data-testid="stAudioInput"] button { background:var(--cyan) !important; border-radius:50% !important; }
# # [data-testid="stAudioInput"] button svg { fill:#04202a !important; color:#04202a !important; }
# # [data-testid="stAudioInput"] span, [data-testid="stAudioInput"] p { color:#bdefff !important; }

# # /* Buttons */
# # .stButton > button { border-radius:16px; border:1px solid var(--edge); background:rgba(255,255,255,.05); color:#f2f0ff; font-weight:600; }
# # .stButton > button:hover { border-color:var(--cyan); color:#fff; }
# # .stButton > button[kind="primary"] { border:0; padding:.85rem 1rem; background:linear-gradient(95deg,#7c3aed,#db2777); box-shadow:0 12px 30px -12px rgba(219,39,119,.8); }
# # .stButton > button p { color:#fff !important; font-weight:600; }
# # .chips { max-width:760px; margin:.6rem auto 0; }

# # [data-testid="stExpander"] { background:var(--card); border:1px solid var(--edge); border-radius:16px; margin-top:2rem; }
# # [data-testid="stChatMessage"] { background:rgba(255,255,255,.04); border-radius:14px; }
# # </style>
# # """,
# #     unsafe_allow_html=True,
# # )


# # # --------------------------------------------------
# # # SESSION STATE
# # # --------------------------------------------------

# # if "messages" not in st.session_state:
# #     st.session_state.messages = []

# # if "draft" not in st.session_state:
# #     st.session_state.draft = ""

# # if "selected_instruction" not in st.session_state:
# #     st.session_state.selected_instruction = ""

# # if "last_transcribed_audio_hash" not in st.session_state:
# #     st.session_state.last_transcribed_audio_hash = None

# # # Pronunciation score (0-100). Nothing computes it yet; set it from your own scorer.
# # if "pron_score" not in st.session_state:
# #     st.session_state.pron_score = None

# # if "tutor_session_id" not in st.session_state:
# #     tutor.init_db()
# #     st.session_state.tutor_session_id = tutor.create_conversation_session()


# # # --------------------------------------------------
# # # LOGIC (unchanged)
# # # --------------------------------------------------

# # def prepare_speech_text(answer):
# #     """
# #     Remove standalone section headings before sending the tutor's answer to TTS.
# #     Keep the actual correction, explanation, and answer content.
# #     """
# #     if not isinstance(answer, str):
# #         answer = str(answer)

# #     headings_to_skip = {
# #         "english correction",
# #         "why / more natural english",
# #         "answer",
# #     }

# #     cleaned_lines = []
# #     for line in answer.splitlines():
# #         if line.strip().rstrip(":").strip().lower() in headings_to_skip:
# #             continue
# #         cleaned_lines.append(line)

# #     return "\n".join(cleaned_lines).strip()


# # def send_message():
# #     text = st.session_state.draft.strip()

# #     if not text:
# #         return

# #     st.session_state.messages.append({
# #         "role": "user",
# #         "content": text,
# #     })

# #     try:
# #         with st.spinner("Tutor is thinking..."):
# #             answer = tutor.main(
# #                 user_message=text,
# #                 session_id=st.session_state.tutor_session_id,
# #             )

# #         if answer:
# #             assistant_message = {
# #                 "role": "assistant",
# #                 "content": answer,
# #                 "audio_path": None,
# #                 "tts_error": None,
# #                 "user_text": text,  # used by the Correction card
# #             }

# #             speech_text = prepare_speech_text(answer)

# #             if speech_text:
# #                 try:
# #                     # with st.spinner("Your tutor is preparing her voice..."):
# #                     #     audio_path = generate_speech(speech_text)
# #                     with st.spinner("JARVIS is preparing his voice..."):

# #                         audio_folder = Path(__file__).parent / "generated_audio"
# #                         audio_folder.mkdir(parents=True, exist_ok=True)

# #                         audio_filename = (
# #                              f"tutor_response_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.wav"
# #                         )

# #                         audio_path = generate_speech(
# #                             speech_text,
# #                             output_file=str(audio_folder / audio_filename)
# #                         )
# #                         if audio_path:
# #                             assistant_message["audio_path"] = str(audio_path)
# #                         else:
# #                             assistant_message["tts_error"] = (
# #                                 "The tutor replied, but the speech engine did not return an audio file."
# #                             )

# #                 except Exception as tts_error:
# #                     assistant_message["tts_error"] = (
# #                         f"The tutor replied in text, but speech generation failed: {tts_error}"
# #                     )

# #             st.session_state.messages.append(assistant_message)
# #             st.session_state.draft = ""

# #         else:
# #             st.session_state.messages.append({
# #                 "role": "assistant",
# #                 "content": (
# #                     "Tutor did not return a response. "
# #                     "Your text is still in the editor so you can retry."
# #                 ),
# #                 "audio_path": None,
# #             })

# #     except Exception as error:
# #         st.session_state.messages.append({
# #             "role": "assistant",
# #             "content": f"Tutor error: {error}. Your text is still in the editor.",
# #             "audio_path": None,
# #         })


# # def use_starter(text):
# #     st.session_state.selected_instruction = text
# #     st.session_state.draft = text


# # # --------------------------------------------------
# # # HUD HELPERS: turn the tutor's reply into card content
# # # --------------------------------------------------

# # _SECTIONS = {
# #     "english correction": "correction",
# #     "correction": "correction",
# #     "why / more natural english": "why",
# #     "answer": "answer",
# #     "new word": "new_word",
# #     "vocabulary": "new_word",
# # }


# # def parse_answer(answer):
# #     """Split the tutor's reply into its headed sections."""
# #     sections, current = {}, None
# #     for line in str(answer).splitlines():
# #         key = re.sub(r"[*#_`]", "", line).strip().rstrip(":").strip().lower()
# #         if key in _SECTIONS:
# #             current = _SECTIONS[key]
# #             sections.setdefault(current, [])
# #         elif current:
# #             sections[current].append(line)
# #     return {k: "\n".join(v).strip() for k, v in sections.items()}


# # def plain(text):
# #     return re.sub(r"\s+", " ", re.sub(r"[*#_`>]", "", text or "")).strip()


# # def short(text, limit=170):
# #     text = plain(text)
# #     return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "…"


# # def correction_html(user_text, correction):
# #     """'I go → I went' style card: old words in pink, new words in cyan."""
# #     esc = html.escape
# #     if not correction:
# #         return '<span class="hud-muted">Corrections will appear here.</span>'

# #     fixed = plain(correction)
# #     if user_text and "\n" not in correction.strip() and len(fixed.split()) <= 30:
# #         a, b = user_text.split(), fixed.split()
# #         norm = lambda w: re.sub(r"\W+", "", w.lower())
# #         sm = difflib.SequenceMatcher(None, [norm(w) for w in a], [norm(w) for w in b])
# #         old, new, changed = [], [], False
# #         for op, i1, i2, j1, j2 in sm.get_opcodes():
# #             if op == "equal":
# #                 old += [esc(w) for w in a[i1:i2]]
# #                 new += [esc(w) for w in b[j1:j2]]
# #             else:
# #                 changed = True
# #                 old += [f'<span class="old">{esc(w)}</span>' for w in a[i1:i2]]
# #                 new += [f'<span class="new">{esc(w)}</span>' for w in b[j1:j2]]
# #         if not changed:
# #             return "Nice, no corrections needed."
# #         return f'{" ".join(old)} → {" ".join(new)}'

# #     return esc(short(correction, 140))


# # def card(label, body, extra_class=""):
# #     return (
# #         f'<div class="hud-card {extra_class}"><div class="hud-label">{label}</div>{body}</div>'
# #     )


# # # --------------------------------------------------
# # # LATEST TUTOR REPLY → HUD DATA
# # # --------------------------------------------------

# # last = next((m for m in reversed(st.session_state.messages) if m["role"] == "assistant"), None)
# # parsed = parse_answer(last["content"]) if last else {}

# # if last:
# #     caption = short(parsed.get("answer") or last["content"])
# # else:
# #     caption = "Hi! Tap the mic or type a message to start."

# # new_word = parsed.get("new_word")
# # score = st.session_state.pron_score


# # # --------------------------------------------------
# # # TOP ROW: cards | avatar | score
# # # --------------------------------------------------

# # left, center, right = st.columns([1, 1.7, 1], gap="large")

# # with left:
# #     st.markdown(
# #         card("Correction", f'<div class="hud-value">{correction_html(last.get("user_text") if last else None, parsed.get("correction"))}</div>')
# #         + card(
# #             "New word",
# #             f'<div class="hud-value">{html.escape(short(new_word, 90))}</div>'
# #             if new_word
# #             else '<div class="hud-value hud-muted">New words will appear here.</div>',
# #         ),
# #         unsafe_allow_html=True,
# #     )

# # with center:
# #     audio_file = last.get("audio_path") if last else None
# #     msg_id = f"{len(st.session_state.messages)}-{Path(audio_file).stem}" if audio_file else "idle"
# #     render_avatar(AVATAR_PATH, audio_path=audio_file, msg_id=msg_id)
# #     st.markdown(f'<div class="caption">{html.escape(caption)}</div>', unsafe_allow_html=True)

# #     if last and last.get("tts_error"):
# #         st.caption(last["tts_error"])

# # with right:
# #     shown = f"{int(score)}%" if score is not None else "—"
# #     width = int(score) if score is not None else 0
# #     st.markdown(
# #         card(
# #             "Today",
# #             f'<div class="num">{shown}</div><div class="sub">Pronunciation score</div>'
# #             f'<div class="hud-bar"><div style="width:{width}%"></div></div>',
# #             "hud-score",
# #         ),
# #         unsafe_allow_html=True,
# #     )


# # # --------------------------------------------------
# # # BOTTOM BAR: mic | message | send
# # # --------------------------------------------------

# # with st.container(key="hudbar"):
# #     mic_col, text_col, send_col = st.columns([2.2, 5, 1.3], gap="small", vertical_alignment="center")

# #     with mic_col:
# #         audio_data = st.audio_input(
# #             "Tap the mic and speak",
# #             key="voice_recording",
# #             label_visibility="collapsed",
# #         )

# #         if audio_data is not None:
# #             audio_bytes = audio_data.getvalue()

# #             # Identify this recording to avoid transcribing it again.
# #             audio_hash = hashlib.sha256(audio_bytes).hexdigest()

# #             if audio_hash != st.session_state.last_transcribed_audio_hash:
# #                 with st.spinner("Transcribing..."):
# #                     try:
# #                         folder = Path("audio_recordings")
# #                         folder.mkdir(parents=True, exist_ok=True)

# #                         filename = datetime.now().strftime("recording_%Y%m%d_%H%M%S_%f.wav")
# #                         rec_path = folder / filename
# #                         rec_path.write_bytes(audio_bytes)

# #                         speech_model = load_speech_model()
# #                         transcription = speech_model.transcribe(str(rec_path))

# #                         # Populate the editable text box.
# #                         st.session_state.draft = transcription

# #                         # Mark this recording as processed.
# #                         st.session_state.last_transcribed_audio_hash = audio_hash

# #                         st.toast("Transcription completed!", icon="✅")

# #                     except Exception as error:
# #                         st.toast(f"Transcription failed: {error}", icon="⚠️")

# #     with text_col:
# #         st.text_input(
# #             "Your message",
# #             key="draft",
# #             placeholder="Edit your words, then send...",
# #             label_visibility="collapsed",
# #         )

# #     with send_col:
# #         st.button("Send", type="primary", use_container_width=True, on_click=send_message)

# #     c1, c2, _ = st.columns([1, 1, 2.2])
# #     for col, starter in zip((c1, c2), ["Practice small talk", "Correct my grammar"]):
# #         col.button(starter, key=f"starter_{starter}", on_click=use_starter, args=(starter,), use_container_width=True)


# # # --------------------------------------------------
# # # CONVERSATION HISTORY (kept from the old layout)
# # # --------------------------------------------------

# # with st.expander("Conversation history"):
# #     if not st.session_state.messages:
# #         st.caption("Nothing here yet.")

# #     for message in st.session_state.messages:
# #         with st.chat_message(message["role"]):
# #             st.markdown(message["content"])

# #             audio_path = message.get("audio_path")
# #             if message["role"] == "assistant" and audio_path:
# #                 audio_file_path = Path(audio_path)
# #                 if audio_file_path.is_file():
# #                     st.audio(str(audio_file_path), format="audio/wav")
# #                 else:
# #                     st.warning("The tutor's audio file is no longer available.")


# import difflib
# import hashlib
# import html
# import re
# from datetime import datetime
# from pathlib import Path

# import streamlit as st

# import tutor
# from avatar import render_avatar
# from speech_to_text import SpeechToText
# from tts import generate_speech


# # --------------------------------------------------
# # PATHS
# # --------------------------------------------------

# BASE_DIR = Path(__file__).parent
# AVATAR_PATH = BASE_DIR / "tutor_avatar.png"


# # --------------------------------------------------
# # SPEECH MODEL
# # --------------------------------------------------


# @st.cache_resource
# def load_speech_model():
#     return SpeechToText(model_name="tiny")


# # --------------------------------------------------
# # PAGE + THEME
# # --------------------------------------------------

# st.set_page_config(page_title="English Tutor", page_icon="🎓", layout="wide")

# st.markdown(
#     """
# <style>
# @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

# :root {
#     --cyan:#22d3ee;
#     --pink:#f472b6;
#     --card:#1a1a2e;
#     --edge:rgba(255,255,255,.08);
#     --muted:#9c9cba;
# }

# html, body, .stApp, [class*="css"] {
#     font-family:'Inter',system-ui,sans-serif;
#     color:#f2f0ff;
# }

# .stApp {
#     background:radial-gradient(
#         60rem 34rem at 50% 28%,
#         rgba(34,211,238,.07),
#         transparent 65%
#     ), #080818;
# }

# header[data-testid="stHeader"] {
#     background:transparent;
# }

# #MainMenu, footer {
#     visibility:hidden;
# }

# .block-container {
#     max-width:1180px;
#     padding-top:2.4rem;
#     padding-bottom:4rem;
# }

# /* HUD CARDS */

# .hud-card {
#     background:var(--card);
#     border:1px solid var(--edge);
#     border-radius:16px;
#     padding:15px 20px;
#     margin-bottom:14px;
# }

# .hud-label {
#     font-size:12.5px;
#     color:var(--muted);
#     letter-spacing:.03em;
#     text-transform:uppercase;
#     margin-bottom:6px;
# }

# .hud-value {
#     font-size:16px;
#     font-weight:500;
#     line-height:1.4;
# }

# .hud-value .old {
#     color:var(--pink);
#     font-weight:600;
# }

# .hud-value .new {
#     color:var(--cyan);
#     font-weight:600;
# }

# .hud-muted {
#     color:var(--muted);
# }

# .hud-score .num {
#     font-size:40px;
#     font-weight:600;
#     color:var(--cyan);
#     line-height:1.1;
# }

# .hud-score .sub {
#     font-size:14px;
#     margin:2px 0 12px;
# }

# .hud-bar {
#     height:8px;
#     border-radius:99px;
#     background:rgba(255,255,255,.1);
#     overflow:hidden;
# }

# .hud-bar > div {
#     height:100%;
#     border-radius:99px;
#     background:linear-gradient(90deg,#22d3ee,#38bdf8);
# }

# .caption {
#     text-align:center;
#     font-size:20px;
#     line-height:1.45;
#     min-height:3rem;
#     padding:0 1rem;
#     margin-top:-.6rem;
# }

# /* BOTTOM BAR */

# .st-key-hudbar {
#     max-width:760px;
#     margin:1.2rem auto 0;
# }

# /* TEXT INPUT */

# .st-key-hudbar [data-testid="stTextInput"],
# .st-key-hudbar [data-baseweb="input"],
# .st-key-hudbar [data-baseweb="base-input"],
# .st-key-hudbar [data-baseweb="input"] > div {
#     background-color:#0b1625 !important;
#     border:1px solid rgba(34,211,238,.35) !important;
#     border-radius:16px !important;
#     box-shadow:none !important;
# }

# .st-key-hudbar input,
# .st-key-hudbar input[type="text"] {
#     background-color:#0b1625 !important;
#     color:#e6faff !important;
#     -webkit-text-fill-color:#e6faff !important;
#     caret-color:#22d3ee !important;
#     padding:.95rem 1rem !important;
#     border:none !important;
# }

# .st-key-hudbar input::placeholder {
#     color:#829bad !important;
#     -webkit-text-fill-color:#829bad !important;
#     opacity:1 !important;
# }

# .st-key-hudbar [data-baseweb="input"]:focus-within,
# .st-key-hudbar [data-baseweb="base-input"]:focus-within {
#     border-color:#22d3ee !important;
#     box-shadow:0 0 0 3px rgba(34,211,238,.18) !important;
# }

# .st-key-hudbar label {
#     color:#d9f7ff !important;
# }

# /* VOICE RECORDER */

# [data-testid="stAudioInput"] {
#     background:transparent !important;
#     border:0 !important;
#     padding:0 !important;
# }

# [data-testid="stAudioInput"] > div {
#     background:#0c1f2b !important;
#     border:1px solid rgba(34,211,238,.45) !important;
#     border-radius:999px !important;
# }

# [data-testid="stAudioInput"] button {
#     background:var(--cyan) !important;
#     border-radius:50% !important;
# }

# [data-testid="stAudioInput"] button svg {
#     fill:#04202a !important;
#     color:#04202a !important;
# }

# [data-testid="stAudioInput"] span,
# [data-testid="stAudioInput"] p {
#     color:#bdefff !important;
# }

# /* BUTTONS */

# .stButton > button {
#     border-radius:16px;
#     border:1px solid var(--edge);
#     background:rgba(255,255,255,.05);
#     color:#f2f0ff !important;
#     font-weight:600;
# }

# .stButton > button:hover {
#     border-color:var(--cyan) !important;
#     color:#fff !important;
# }

# .stButton > button[kind="primary"] {
#     border:0;
#     padding:.85rem 1rem;
#     background:linear-gradient(95deg,#7c3aed,#db2777) !important;
#     box-shadow:0 12px 30px -12px rgba(219,39,119,.8);
# }

# .stButton > button p {
#     color:#fff !important;
#     font-weight:600;
# }

# .chips {
#     max-width:760px;
#     margin:.6rem auto 0;
# }

# [data-testid="stExpander"] {
#     background:var(--card);
#     border:1px solid var(--edge);
#     border-radius:16px;
#     margin-top:2rem;
# }

# [data-testid="stChatMessage"] {
#     background:rgba(255,255,255,.04);
#     border-radius:14px;
# }
# </style>
# """,
#     unsafe_allow_html=True,
# )


# # --------------------------------------------------
# # SESSION STATE
# # --------------------------------------------------

# if "messages" not in st.session_state:
#     st.session_state.messages = []

# if "draft" not in st.session_state:
#     st.session_state.draft = ""

# if "selected_instruction" not in st.session_state:
#     st.session_state.selected_instruction = ""

# if "last_transcribed_audio_hash" not in st.session_state:
#     st.session_state.last_transcribed_audio_hash = None

# if "pron_score" not in st.session_state:
#     st.session_state.pron_score = None

# if "tutor_session_id" not in st.session_state:
#     tutor.init_db()
#     st.session_state.tutor_session_id = tutor.create_conversation_session()


# # --------------------------------------------------
# # SPEECH TEXT PREPARATION
# # --------------------------------------------------


# # def prepare_speech_text(answer):

# #     if not isinstance(answer, str):
# #         answer = str(answer)

# #     # Extract ONLY the Answer section
# #     match = re.search(
# #         r"(?im)^\s*(?:\*\*)?Answer(?:\*\*)?\s*:?\s*\n?(.*)",
# #         answer
# #     )

# #     if match:
# #         speech_text = match.group(1).strip()
# #     else:
# #         # If no Answer heading exists, do not read the whole correction.
# #         return ""

# #     # Remove Markdown formatting
# #     speech_text = re.sub(r"\*\*(.*?)\*\*", r"\1", speech_text)
# #     speech_text = re.sub(r"\*(.*?)\*", r"\1", speech_text)
# #     speech_text = re.sub(r"`(.*?)`", r"\1", speech_text)

# #     return speech_text.strip()


# def prepare_speech_text(answer):

#     if not isinstance(answer, str):
#         answer = str(answer)

#     heading_pattern = re.compile(
#         r"(?im)^\s*\**\s*"
#         r"(English correction|Why\s*/\s*More natural English|Answer)"
#         r"\s*:?\s*\**\s*$"
#     )

#     matches = list(heading_pattern.finditer(answer))
#     sections = {}

#     for index, match in enumerate(matches):
#         section_name = match.group(1).lower()
#         start = match.end()

#         end = matches[index + 1].start() if index + 1 < len(matches) else len(answer)

#         sections[section_name] = answer[start:end].strip()

#     def clean_text(text):
#         text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
#         text = re.sub(r"\*(.*?)\*", r"\1", text)
#         text = re.sub(r"`(.*?)`", r"\1", text)
#         return text.strip()

#     correction = clean_text(sections.get("english correction", ""))

#     tutor_answer = clean_text(sections.get("answer", ""))

#     speech_parts = []

#     if correction:
#         speech_parts.append("First, let's look at the corrected version.")
#         speech_parts.append(correction)

#     if tutor_answer:
#         speech_parts.append("Now, here's my answer.")
#         speech_parts.append(tutor_answer)

#     return "\n\n".join(speech_parts)


# # --------------------------------------------------
# # SEND MESSAGE + JARVIS TTS
# # --------------------------------------------------


# def send_message():

#     text = st.session_state.draft.strip()

#     if not text:
#         return

#     st.session_state.messages.append(
#         {
#             "role": "user",
#             "content": text,
#         }
#     )

#     try:
#         with st.spinner("Tutor is thinking..."):
#             answer = tutor.main(
#                 user_message=text,
#                 session_id=st.session_state.tutor_session_id,
#             )

#         if answer:
#             assistant_message = {
#                 "role": "assistant",
#                 "content": answer,
#                 "audio_path": None,
#                 "tts_error": None,
#                 "user_text": text,
#             }

#             speech_text = prepare_speech_text(answer)

#             if speech_text:
#                 try:
#                     with st.spinner("JARVIS is preparing his voice..."):
#                         audio_folder = BASE_DIR / "generated_audio"
#                         audio_folder.mkdir(parents=True, exist_ok=True)

#                         audio_filename = (
#                             f"tutor_response_"
#                             f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.wav"
#                         )

#                         audio_path = generate_speech(
#                             speech_text, output_file=str(audio_folder / audio_filename)
#                         )

#                         if audio_path:
#                             assistant_message["audio_path"] = str(audio_path)

#                         else:
#                             assistant_message["tts_error"] = (
#                                 "The tutor replied, but the speech engine "
#                                 "did not return an audio file."
#                             )

#                 except Exception as tts_error:
#                     assistant_message["tts_error"] = (
#                         f"The tutor replied in text, but speech generation "
#                         f"failed: {tts_error}"
#                     )

#             st.session_state.messages.append(assistant_message)
#             st.session_state.draft = ""

#         else:
#             st.session_state.messages.append(
#                 {
#                     "role": "assistant",
#                     "content": (
#                         "Tutor did not return a response. "
#                         "Your text is still in the editor so you can retry."
#                     ),
#                     "audio_path": None,
#                 }
#             )

#     except Exception as error:
#         st.session_state.messages.append(
#             {
#                 "role": "assistant",
#                 "content": f"Tutor error: {error}. Your text is still in the editor.",
#                 "audio_path": None,
#             }
#         )


# # --------------------------------------------------
# # STARTER BUTTONS
# # --------------------------------------------------


# def use_starter(text):

#     st.session_state.selected_instruction = text
#     st.session_state.draft = text


# # --------------------------------------------------
# # HUD HELPERS
# # --------------------------------------------------

# _SECTIONS = {
#     "english correction": "correction",
#     "correction": "correction",
#     "why / more natural english": "why",
#     "answer": "answer",
#     "new word": "new_word",
#     "vocabulary": "new_word",
# }


# def parse_answer(answer):

#     sections = {}
#     current = None

#     for line in str(answer).splitlines():
#         key = re.sub(r"[*#_`]", "", line).strip().rstrip(":").strip().lower()

#         if key in _SECTIONS:
#             current = _SECTIONS[key]
#             sections.setdefault(current, [])

#         elif current:
#             sections[current].append(line)

#     return {k: "\n".join(v).strip() for k, v in sections.items()}


# def plain(text):

#     return re.sub(r"\s+", " ", re.sub(r"[*#_`>]", "", text or "")).strip()


# def short(text, limit=170):

#     text = plain(text)

#     return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "…"


# def correction_html(user_text, correction):

#     esc = html.escape

#     if not correction:
#         return '<span class="hud-muted">Corrections will appear here.</span>'

#     fixed = plain(correction)

#     if user_text and "\n" not in correction.strip() and len(fixed.split()) <= 30:
#         a = user_text.split()
#         b = fixed.split()

#         norm = lambda w: re.sub(r"\W+", "", w.lower())

#         sm = difflib.SequenceMatcher(None, [norm(w) for w in a], [norm(w) for w in b])

#         old = []
#         new = []
#         changed = False

#         for op, i1, i2, j1, j2 in sm.get_opcodes():
#             if op == "equal":
#                 old += [esc(w) for w in a[i1:i2]]
#                 new += [esc(w) for w in b[j1:j2]]

#             else:
#                 changed = True

#                 old += [f'<span class="old">{esc(w)}</span>' for w in a[i1:i2]]

#                 new += [f'<span class="new">{esc(w)}</span>' for w in b[j1:j2]]

#         if not changed:
#             return "Nice, no corrections needed."

#         return f"{' '.join(old)} → {' '.join(new)}"

#     return esc(short(correction, 140))


# def card(label, body, extra_class=""):

#     return (
#         f'<div class="hud-card {extra_class}">'
#         f'<div class="hud-label">{label}</div>{body}</div>'
#     )


# # --------------------------------------------------
# # LATEST TUTOR REPLY → HUD DATA
# # --------------------------------------------------

# last = next(
#     (m for m in reversed(st.session_state.messages) if m["role"] == "assistant"), None
# )

# parsed = parse_answer(last["content"]) if last else {}

# if last:
#     caption = short(parsed.get("answer") or last["content"])

# else:
#     caption = "Hi! Tap the mic or type a message to start."

# new_word = parsed.get("new_word")
# score = st.session_state.pron_score


# # --------------------------------------------------
# # TOP ROW: CARDS | AVATAR | SCORE
# # --------------------------------------------------

# left, center, right = st.columns([1, 1.7, 1], gap="large")

# with left:
#     st.markdown(
#         card(
#             "Correction",
#             f'<div class="hud-value">'
#             f"{correction_html(last.get('user_text') if last else None, parsed.get('correction'))}"
#             f"</div>",
#         )
#         + card(
#             "New word",
#             f'<div class="hud-value">{html.escape(short(new_word, 90))}</div>'
#             if new_word
#             else '<div class="hud-value hud-muted">New words will appear here.</div>',
#         ),
#         unsafe_allow_html=True,
#     )


# with center:
#     audio_file = last.get("audio_path") if last else None

#     msg_id = (
#         f"{len(st.session_state.messages)}-{Path(audio_file).stem}"
#         if audio_file
#         else "idle"
#     )

#     render_avatar(AVATAR_PATH, audio_path=audio_file, msg_id=msg_id)

#     st.markdown(
#         f'<div class="caption">{html.escape(caption)}</div>', unsafe_allow_html=True
#     )

#     if last and last.get("tts_error"):
#         st.caption(last["tts_error"])


# with right:
#     shown = f"{int(score)}%" if score is not None else "—"

#     width = int(score) if score is not None else 0

#     st.markdown(
#         card(
#             "Today",
#             f'<div class="num">{shown}</div>'
#             f'<div class="sub">Pronunciation score</div>'
#             f'<div class="hud-bar">'
#             f'<div style="width:{width}%"></div>'
#             f"</div>",
#             "hud-score",
#         ),
#         unsafe_allow_html=True,
#     )


# # --------------------------------------------------
# # BOTTOM BAR: MIC | MESSAGE | SEND
# # --------------------------------------------------

# with st.container(key="hudbar"):
#     mic_col, text_col, send_col = st.columns(
#         [2.2, 5, 1.3], gap="small", vertical_alignment="center"
#     )

#     # MICROPHONE

#     with mic_col:
#         audio_data = st.audio_input(
#             "Tap the mic and speak",
#             key="voice_recording",
#             label_visibility="collapsed",
#         )

#         if audio_data is not None:
#             audio_bytes = audio_data.getvalue()

#             audio_hash = hashlib.sha256(audio_bytes).hexdigest()

#             if audio_hash != st.session_state.last_transcribed_audio_hash:
#                 with st.spinner("Transcribing..."):
#                     try:
#                         folder = BASE_DIR / "audio_recordings"
#                         folder.mkdir(parents=True, exist_ok=True)

#                         filename = datetime.now().strftime(
#                             "recording_%Y%m%d_%H%M%S_%f.wav"
#                         )

#                         rec_path = folder / filename

#                         rec_path.write_bytes(audio_bytes)

#                         speech_model = load_speech_model()

#                         transcription = speech_model.transcribe(str(rec_path))

#                         st.session_state.draft = transcription

#                         st.session_state.last_transcribed_audio_hash = audio_hash

#                         st.toast("Transcription completed!", icon="✅")

#                     except Exception as error:
#                         st.toast(f"Transcription failed: {error}", icon="⚠️")

#     # TEXT INPUT

#     with text_col:
#         st.text_input(
#             "Your message",
#             key="draft",
#             placeholder="Edit your words, then send...",
#             label_visibility="collapsed",
#         )

#     # SEND BUTTON

#     with send_col:
#         st.button(
#             "Send", type="primary", use_container_width=True, on_click=send_message
#         )

#     # STARTER BUTTONS

#     c1, c2, _ = st.columns([1, 1, 2.2])

#     for col, starter in zip((c1, c2), ["Practice small talk", "Correct my grammar"]):
#         col.button(
#             starter,
#             key=f"starter_{starter}",
#             on_click=use_starter,
#             args=(starter,),
#             use_container_width=True,
#         )


# # --------------------------------------------------
# # CONVERSATION HISTORY
# # --------------------------------------------------

# with st.expander("Conversation history"):
#     if not st.session_state.messages:
#         st.caption("Nothing here yet.")

#     for message in st.session_state.messages:
#         with st.chat_message(message["role"]):
#             st.markdown(message["content"])

#             audio_path = message.get("audio_path")

#             if message["role"] == "assistant" and audio_path:
#                 audio_file_path = Path(audio_path)

#                 if audio_file_path.is_file():
#                     st.audio(str(audio_file_path), format="audio/wav")

#                 else:
#                     st.warning("The tutor's audio file is no longer available.")



import base64
import difflib
import hashlib
import html
import json
import re
from datetime import datetime
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

import tutor
from speech_to_text import SpeechToText
from tts import generate_speech
from lesson_store import save_file


# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).parent
AVATAR_PATH = BASE_DIR / "cccc.png"


# --------------------------------------------------
# AVATAR
# --------------------------------------------------

# Mouth position, in % of the round avatar.
# Smaller MOUTH_TOP moves it up, smaller MOUTH_LEFT moves it left.
MOUTH_TOP = 38.0
MOUTH_LEFT = 50.7
MOUTH_WIDTH = 10.4


def _data_uri(path, mime):
    data = Path(path).read_bytes()
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def render_video(folder, audio_path):
    idle = _data_uri(folder / "idle.mp4", "video/mp4")
    talking_file = folder / "talking.mp4"
    talking = _data_uri(talking_file, "video/mp4") if talking_file.is_file() else idle

    audio = ""
    if audio_path and Path(audio_path).is_file():
        audio = f'<audio id="voice" src="{_data_uri(audio_path, "audio/wav")}" autoplay></audio>'
        audio += ('<button id="replay" style="padding:8px 18px;border-radius:99px;cursor:pointer;'
                  'background:#1a2030;color:#e6faff;border:1px solid rgba(34,211,238,.35)">'
                  '&#8635; Replay</button>')

    components.html(
        f"""<body style="margin:0;text-align:center">
<video id="face" src="{idle}" autoplay loop muted playsinline
  style="width:min(402px,92vw);aspect-ratio:1;object-fit:cover;border-radius:50%;
  margin:12px auto;display:block;border:1px solid #22d3ee"></video>
{audio}
<script>
  const face = document.getElementById("face"), voice = document.getElementById("voice");
  const show = src => {{ face.src = src; face.play(); }};
  if (voice) {{
    document.getElementById("replay").onclick = () => {{ voice.currentTime = 0; voice.play(); }};
    voice.onplaying = () => show("{talking}");
    voice.onpause = voice.onended = () => show("{idle}");
  }}
</script>""",
        height=480,
    )


def render_avatar(image_path, audio_path=None, msg_id="idle"):
    folder = Path(image_path).parent
    if (folder / "idle.mp4").is_file():
        render_video(folder, audio_path)
        return

    image = _data_uri(image_path, "image/png")

    audio = ""
    if audio_path and Path(audio_path).is_file():
        audio = _data_uri(audio_path, "audio/wav")

    page = """
<style>
  body { margin:0; background:transparent; text-align:center; font-family:sans-serif; }
  .face { position:relative; width:min(402px, 92vw); aspect-ratio:1; margin:12px auto;
          border-radius:50%; overflow:hidden; border:1px solid #22d3ee;
          box-shadow:0 0 12px rgba(34,211,238,.5); }
  .face img { width:100%; height:100%; object-fit:cover; display:block; }
  .face { animation:breathe 4s ease-in-out infinite; }
  @keyframes breathe { 50% { transform:translateY(-5px); box-shadow:0 0 26px rgba(34,211,238,.8); } }
  button { display:none; padding:8px 18px; border-radius:99px; cursor:pointer;
           background:#1a2030; color:#e6faff; border:1px solid rgba(34,211,238,.35); }
  .face.talking { animation:talk 1.6s ease-in-out infinite; }
  @keyframes talk {
    25% { transform:translateY(-3px) rotate(.6deg); }
    50% { box-shadow:0 0 34px rgba(34,211,238,.95); }
    75% { transform:translateY(-2px) rotate(-.6deg); } }
  .head { position:absolute; inset:0; transform-origin:50% 55%; transform:scale(1.04);
          transition:transform 1.4s ease-in-out; }
  .eye { position:absolute; inset:0; transition:transform .12s ease-out; }
  #eyeL { clip-path:circle(1.05% at 44.3% 28.1%); }
  #eyeR { clip-path:circle(1.05% at 57% 28.1%); }
  .lid { position:absolute; top:27.1%; width:5.4%; height:2.2%; margin-left:-2.7%;
         border-radius:50%; background:linear-gradient(#2f6f9c,#4a96c0);
         border-bottom:2px solid #08213a; filter:blur(.4px); transform:scaleY(0); transform-origin:top;
         transition:transform .07s; }
  .blink .lid { transform:scaleY(1); }
</style>
<div class="face"><div class="head" id="head"><img src="__IMAGE__" alt="JARVIS">
<img class="eye" id="eyeL" src="__IMAGE__" alt=""><img class="eye" id="eyeR" src="__IMAGE__" alt="">
<div class="lid" style="left:44.3%"></div><div class="lid" style="left:57%"></div><canvas id="mouth" width="804" height="804" style="position:absolute;inset:0;width:100%;height:100%"></canvas></div></div>
<button id="play">&#8635; Replay</button>
<script>
  const src = __AUDIO__, id = __ID__;
  const mouth = document.getElementById("mouth");
  const face = document.querySelector(".face");
  const button = document.getElementById("play");

  const head = document.getElementById("head");
  const eyes = [document.getElementById("eyeL"), document.getElementById("eyeR")];
  const rand = (a, b) => a + Math.random() * (b - a);

  // Blink at irregular moments, sometimes twice.
  function blink() {
    head.classList.add("blink");
    setTimeout(() => head.classList.remove("blink"), 130);
  }
  (function blinkLoop() {
    setTimeout(() => {
      blink();
      if (Math.random() < 0.2) setTimeout(blink, 280);
      blinkLoop();
    }, rand(2000, 5000));
  })();

  // Glance around, mostly returning to look at the person.
  (function lookLoop() {
    const away = Math.random() < 0.55;
    const x = away ? rand(-0.45, 0.45) : 0, y = away ? rand(-0.2, 0.2) : 0;
    eyes.forEach(e => e.style.transform = `translate(${x}%, ${y}%)`);
    setTimeout(lookLoop, rand(700, 2400));
  })();

  // Small head turns and nods, a bit livelier while talking.
  (function headLoop() {
    const talking = face.classList.contains("talking");
    const k = talking ? 1 : 0.6;
    head.style.transform = `translate(${rand(-.6, .6) * k}%, ${rand(-.6, .6) * k}%) ` +
      `rotate(${rand(-1.4, 1.4) * k}deg) scale(1.04)`;
    setTimeout(headLoop, talking ? rand(700, 1400) : rand(1800, 3200));
  })();

  const pen = mouth.getContext("2d"), photo = head.querySelector("img"), W = 804;

  // open: 0 (closed) to 1. Lips part most in the middle and not at the corners.
  function drawMouth(open) {
    pen.clearRect(0, 0, W, W);
    if (open <= 0 || !photo.naturalWidth) return;
    const side = Math.min(photo.naturalWidth, photo.naturalHeight);
    const sx = (photo.naturalWidth - side) / 2, sy = (photo.naturalHeight - side) / 2;
    const k = side / W;
    const mid = W * __LEFT__ / 100, half = W * __WIDTH__ / 200;
    const lip = W * __TOP__ / 100, chin = W * 0.455;
    for (let x = Math.floor(mid - half); x <= mid + half; x++) {
      const taper = Math.max(0, 1 - ((x - mid) / half) ** 2);
      const gap = open * W * 0.014 * taper;
      if (gap < 0.3) continue;
      pen.fillStyle = "#0b2038";
      pen.fillRect(x, lip, 1, gap + 1);
      // the lower lip and chin move down, squeezed so the jaw line stays joined
      pen.drawImage(photo, sx + x * k, sy + lip * k, k, (chin - lip) * k,
                    x, lip + gap, 1, chin - lip - gap);
    }
  }

  if (src) {
    button.style.display = "inline-block";
    const audio = new Audio(src);
    let levels = [], frame, shown = 0;

    // Read the loudness of the voice once, without routing playback through it.
    fetch(src)
      .then(r => r.arrayBuffer())
      .then(b => new OfflineAudioContext(1, 1, 44100).decodeAudioData(b))
      .then(buffer => {
        const data = buffer.getChannelData(0);
        const step = Math.floor(buffer.sampleRate / 30);
        for (let i = 0; i < data.length; i += step) {
          let sum = 0, n = 0;
          for (let j = i; j < i + step && j < data.length; j++, n++) sum += data[j] ** 2;
          levels.push(Math.sqrt(sum / n));
        }
        const peak = levels.reduce((a, v) => Math.max(a, v), 0.001);
        levels = levels.map(v => v / peak);
      })
      .catch(() => {});

    function animate() {
      if (audio.paused || audio.ended) {
        drawMouth(0); face.classList.remove("talking"); return;
      }
      face.classList.add("talking");
      const t = audio.currentTime;
      // If the loudness could not be read, move the mouth on a steady rhythm.
      const level = levels.length
        ? (levels[Math.floor(t * 30)] || 0)
        : Math.abs(Math.sin(t * 11));
      // ease toward the target so the lips do not flicker
      shown += ((level > 0.06 ? level : 0) - shown) * 0.45;
      drawMouth(Math.min(1, shown));
      frame = requestAnimationFrame(animate);
    }

    audio.onplaying = () => { cancelAnimationFrame(frame); animate(); };

    async function play() {
      audio.currentTime = 0;
      try { await audio.play(); }
      catch (e) { button.innerHTML = "&#9654; Tap to hear"; }
    }

    button.onclick = play;

    let heard = false;
    try { heard = sessionStorage.getItem("heard") === id; } catch (e) {}
    if (!heard) {
      try { sessionStorage.setItem("heard", id); } catch (e) {}
      play();
    }
  }
</script>
"""
    for key, value in {
        "__TOP__": str(MOUTH_TOP),
        "__LEFT__": str(MOUTH_LEFT),
        "__WIDTH__": str(MOUTH_WIDTH),
        "__ID__": json.dumps(str(msg_id)),
        "__AUDIO__": json.dumps(audio),
        "__IMAGE__": image,
    }.items():
        page = page.replace(key, value)

    components.html(page, height=480)


# --------------------------------------------------
# SPEECH MODEL
# --------------------------------------------------


@st.cache_resource
def load_speech_model():
    return SpeechToText(model_name="tiny")


# --------------------------------------------------
# PAGE + THEME
# --------------------------------------------------

st.set_page_config(page_title="English Tutor", page_icon="🎓", layout="wide")

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root { --cyan:#22d3ee; --pink:#f472b6; --card:#1a1a2e;
        --edge:rgba(255,255,255,.08); --muted:#9c9cba; }

html, body, .stApp, [class*="css"] { font-family:'Inter',system-ui,sans-serif; color:#f2f0ff; }
.stApp { background:radial-gradient(60rem 34rem at 50% 28%, rgba(34,211,238,.07), transparent 65%), #080818; }
header[data-testid="stHeader"] { background:transparent; }
#MainMenu, footer { visibility:hidden; }
.block-container { max-width:1180px; padding-top:2.4rem; padding-bottom:4rem; }

/* HUD CARDS */
.hud-card { background:var(--card); border:1px solid var(--edge); border-radius:16px;
            padding:15px 20px; margin-bottom:14px; }
.hud-label { font-size:12.5px; color:var(--muted); letter-spacing:.03em;
             text-transform:uppercase; margin-bottom:6px; }
.hud-value { font-size:16px; font-weight:500; line-height:1.4; }
.hud-value .old { color:var(--pink); font-weight:600; }
.hud-value .new { color:var(--cyan); font-weight:600; }
.hud-muted { color:var(--muted); }
.hud-score .num { font-size:40px; font-weight:600; color:var(--cyan); line-height:1.1; }
.hud-score .sub { font-size:14px; margin:2px 0 12px; }
.hud-bar { height:8px; border-radius:99px; background:rgba(255,255,255,.1); overflow:hidden; }
.hud-bar > div { height:100%; border-radius:99px; background:linear-gradient(90deg,#22d3ee,#38bdf8); }
.caption { text-align:center; font-size:20px; line-height:1.45; min-height:3rem;
           padding:0 1rem; margin-top:-.6rem; }

/* BOTTOM BAR */
.st-key-hudbar { max-width:760px; margin:1.2rem auto 1.5rem; }

/* TEXT INPUT */
.st-key-hudbar [data-testid="stTextInput"],
.st-key-hudbar [data-baseweb="input"],
.st-key-hudbar [data-baseweb="base-input"],
.st-key-hudbar [data-baseweb="input"] > div {
    background-color:#0b1625 !important; border:1px solid rgba(34,211,238,.35) !important;
    border-radius:16px !important; box-shadow:none !important; }
.st-key-hudbar input, .st-key-hudbar input[type="text"] {
    background-color:#0b1625 !important; color:#e6faff !important;
    -webkit-text-fill-color:#e6faff !important; caret-color:#22d3ee !important;
    padding:.95rem 1rem !important; border:none !important; }
.st-key-hudbar input::placeholder { color:#829bad !important;
    -webkit-text-fill-color:#829bad !important; opacity:1 !important; }
.st-key-hudbar [data-baseweb="input"]:focus-within,
.st-key-hudbar [data-baseweb="base-input"]:focus-within {
    border-color:#22d3ee !important; box-shadow:0 0 0 3px rgba(34,211,238,.18) !important; }
.st-key-hudbar label { color:#d9f7ff !important; }

/* VOICE RECORDER */
[data-testid="stAudioInput"] { background:transparent !important; border:0 !important; padding:0 !important; }
[data-testid="stAudioInput"] > div { background:#0c1f2b !important;
    border:1px solid rgba(34,211,238,.45) !important; border-radius:999px !important; }
[data-testid="stAudioInput"] button { background:var(--cyan) !important; border-radius:50% !important; }
[data-testid="stAudioInput"] button svg { fill:#04202a !important; color:#04202a !important; }
[data-testid="stAudioInput"] span, [data-testid="stAudioInput"] p { color:#bdefff !important; }

/* BUTTONS */
[data-testid="stAudioInput"] *:not(button):not(svg):not(path) {
    background-color: transparent !important;
}
[data-testid="stAudioInput"] span {
    color: #e6faff !important;
    -webkit-text-fill-color: #e6faff !important;
}
[data-testid="stAudioInput"] > div {
    background-color: #0c1f2b !important;
}
.stButton > button { border-radius:16px; border:1px solid var(--edge);
    background:rgba(255,255,255,.05); color:#f2f0ff !important; font-weight:600; }
.stButton > button:hover { border-color:var(--cyan) !important; color:#fff !important; }
.stButton > button[kind="primary"] { border:0; padding:.85rem 1rem;
    background:linear-gradient(95deg,#7c3aed,#db2777) !important;
    box-shadow:0 12px 30px -12px rgba(219,39,119,.8); }
.stButton > button p { color:#fff !important; font-weight:600; }
.chips { max-width:760px; margin:.6rem auto 0; }
[data-testid="stExpander"] { background:var(--card); border:1px solid var(--edge);
    border-radius:16px; margin-top:2rem; }
[data-testid="stChatMessage"] { background:rgba(255,255,255,.04); border-radius:14px; }
</style>
""",
    unsafe_allow_html=True,
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

for key, default in {
    "messages": [],
    "draft": "",
    "selected_instruction": "",
    "last_transcribed_audio_hash": None,
    "pron_score": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

if "tutor_session_id" not in st.session_state:
    tutor.init_db()
    st.session_state.tutor_session_id = tutor.create_conversation_session()


# --------------------------------------------------
# SPEECH TEXT PREPARATION
# --------------------------------------------------


def prepare_speech_text(answer):
    answer = str(answer)

    heading_pattern = re.compile(
        r"(?im)^\s*\**\s*"
        r"(English correction|Why\s*/\s*More natural English|Answer)"
        r"\s*:?\s*\**\s*$"
    )

    matches = list(heading_pattern.finditer(answer))
    sections = {}

    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(answer)
        sections[match.group(1).lower()] = answer[start:end].strip()

    def clean_text(text):
        text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
        text = re.sub(r"\*(.*?)\*", r"\1", text)
        text = re.sub(r"`(.*?)`", r"\1", text)
        return text.strip()

    correction = clean_text(sections.get("english correction", ""))
    tutor_answer = clean_text(sections.get("answer", ""))

    speech_parts = []

    if correction:
        speech_parts.append("First, let's look at the corrected version.")
        speech_parts.append(correction)

    if tutor_answer:
        speech_parts.append("Now, here's my answer.")
        speech_parts.append(tutor_answer)

    return "\n\n".join(speech_parts)


# --------------------------------------------------
# SEND MESSAGE + JARVIS TTS
# --------------------------------------------------


def send_message():
    text = st.session_state.draft.strip()

    if not text:
        return

    st.session_state.messages.append({"role": "user", "content": text})

    try:
        with st.spinner("Tutor is thinking..."):
            answer = tutor.main(
                user_message=text,
                session_id=st.session_state.tutor_session_id,
            )

        if answer:
            assistant_message = {
                "role": "assistant",
                "content": answer,
                "audio_path": None,
                "tts_error": None,
                "user_text": text,
            }

            speech_text = prepare_speech_text(answer)

            if speech_text:
                try:
                    with st.spinner("JARVIS is preparing his voice..."):
                        audio_folder = BASE_DIR / "generated_audio"
                        audio_folder.mkdir(parents=True, exist_ok=True)

                        audio_filename = (
                            f"tutor_response_"
                            f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.wav"
                        )

                        audio_path = generate_speech(
                            speech_text, output_file=str(audio_folder / audio_filename)
                        )

                        if audio_path:
                            assistant_message["audio_path"] = str(audio_path)
                        else:
                            assistant_message["tts_error"] = (
                                "The tutor replied, but the speech engine "
                                "did not return an audio file."
                            )

                except Exception as tts_error:
                    assistant_message["tts_error"] = (
                        f"The tutor replied in text, but speech generation "
                        f"failed: {tts_error}"
                    )

            st.session_state.messages.append(assistant_message)
            st.session_state.draft = ""

        else:
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": (
                        "Tutor did not return a response. "
                        "Your text is still in the editor so you can retry."
                    ),
                    "audio_path": None,
                }
            )

    except Exception as error:
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": f"Tutor error: {error}. Your text is still in the editor.",
                "audio_path": None,
            }
        )


# --------------------------------------------------
# STARTER BUTTONS
# --------------------------------------------------


def use_starter(text):
    st.session_state.selected_instruction = text
    st.session_state.draft = text


# --------------------------------------------------
# HUD HELPERS
# --------------------------------------------------

_SECTIONS = {
    "english correction": "correction",
    "correction": "correction",
    "why / more natural english": "why",
    "answer": "answer",
    "new word": "new_word",
    "vocabulary": "new_word",
}


def parse_answer(answer):
    sections = {}
    current = None

    for line in str(answer).splitlines():
        key = re.sub(r"[*#_`]", "", line).strip().rstrip(":").strip().lower()

        if key in _SECTIONS:
            current = _SECTIONS[key]
            sections.setdefault(current, [])
        elif current:
            sections[current].append(line)

    return {k: "\n".join(v).strip() for k, v in sections.items()}


def plain(text):
    return re.sub(r"\s+", " ", re.sub(r"[*#_`>]", "", text or "")).strip()


def short(text, limit=170):
    text = plain(text)
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "…"


def correction_html(user_text, correction):
    esc = html.escape

    if not correction:
        return '<span class="hud-muted">Corrections will appear here.</span>'

    fixed = plain(correction)

    if user_text and "\n" not in correction.strip() and len(fixed.split()) <= 30:
        a = user_text.split()
        b = fixed.split()

        def norm(w):
            return re.sub(r"\W+", "", w.lower())

        sm = difflib.SequenceMatcher(None, [norm(w) for w in a], [norm(w) for w in b])

        old = []
        new = []
        changed = False

        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                old += [esc(w) for w in a[i1:i2]]
                new += [esc(w) for w in b[j1:j2]]
            else:
                changed = True
                old += [f'<span class="old">{esc(w)}</span>' for w in a[i1:i2]]
                new += [f'<span class="new">{esc(w)}</span>' for w in b[j1:j2]]

        if not changed:
            return "Nice, no corrections needed."

        return f"{' '.join(old)} → {' '.join(new)}"

    return esc(short(correction, 140))


def card(label, body, extra_class=""):
    return (
        f'<div class="hud-card {extra_class}">'
        f'<div class="hud-label">{label}</div>{body}</div>'
    )


# --------------------------------------------------
# LATEST TUTOR REPLY → HUD DATA
# --------------------------------------------------

last = next(
    (m for m in reversed(st.session_state.messages) if m["role"] == "assistant"), None
)

parsed = parse_answer(last["content"]) if last else {}

if last:
    caption = short(parsed.get("answer") or last["content"])
else:
    caption = "Hi! Tap the mic or type a message to start."

new_word = parsed.get("new_word")
score = st.session_state.pron_score


# --------------------------------------------------
# TOP ROW: CARDS | AVATAR | SCORE
# --------------------------------------------------

left, center, right = st.columns([1, 1.7, 1], gap="large")

with left:
    st.markdown(
        card(
            "Correction",
            f'<div class="hud-value">'
            f"{correction_html(last.get('user_text') if last else None, parsed.get('correction'))}"
            f"</div>",
        )
        + card(
            "New word",
            f'<div class="hud-value">{html.escape(short(new_word, 90))}</div>'
            if new_word
            else '<div class="hud-value hud-muted">New words will appear here.</div>',
        ),
        unsafe_allow_html=True,
    )


with center:
    audio_file = last.get("audio_path") if last else None

    msg_id = (
        f"{len(st.session_state.messages)}-{Path(audio_file).stem}"
        if audio_file
        else "idle"
    )

    render_avatar(AVATAR_PATH, audio_path=audio_file, msg_id=msg_id)

    st.markdown(
        f'<div class="caption">{html.escape(caption)}</div>', unsafe_allow_html=True
    )

    if last and last.get("tts_error"):
        st.caption(last["tts_error"])


with right:
    shown = f"{int(score)}%" if score is not None else "—"
    width = int(score) if score is not None else 0

    st.markdown(
        card(
            "Today",
            f'<div class="num">{shown}</div>'
            f'<div class="sub">Pronunciation score</div>'
            f'<div class="hud-bar">'
            f'<div style="width:{width}%"></div>'
            f"</div>",
            "hud-score",
        ),
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# BOTTOM BAR: MIC | MESSAGE | SEND
# --------------------------------------------------

with st.container(key="hudbar"):
    mic_col, text_col, send_col = st.columns(
        [2.2, 5, 1.3], gap="small", vertical_alignment="center"
    )

    # MICROPHONE
    with mic_col:
        audio_data = st.audio_input(
            "Tap the mic and speak",
            key="voice_recording",
            label_visibility="collapsed",
        )

        if audio_data is not None:
            audio_bytes = audio_data.getvalue()
            audio_hash = hashlib.sha256(audio_bytes).hexdigest()

            if audio_hash != st.session_state.last_transcribed_audio_hash:
                with st.spinner("Transcribing..."):
                    try:
                        folder = BASE_DIR / "audio_recordings"
                        folder.mkdir(parents=True, exist_ok=True)

                        filename = datetime.now().strftime(
                            "recording_%Y%m%d_%H%M%S_%f.wav"
                        )

                        rec_path = folder / filename
                        rec_path.write_bytes(audio_bytes)

                        speech_model = load_speech_model()
                        transcription = speech_model.transcribe(str(rec_path))

                        st.session_state.draft = transcription
                        st.session_state.last_transcribed_audio_hash = audio_hash

                        st.toast("Transcription completed!", icon="✅")

                    except Exception as error:
                        st.toast(f"Transcription failed: {error}", icon="⚠️")

    # TEXT INPUT
    with text_col:
        st.text_input(
            "Your message",
            key="draft",
            placeholder="Edit your words, then send...",
            label_visibility="collapsed",
        )

    # SEND BUTTON
    with send_col:
        st.button(
            "Send", type="primary", use_container_width=True, on_click=send_message
        )


# --------------------------------------------------
# SIX LEARNING CARDS
# --------------------------------------------------

# title, description, button, icon, colour, message sent to the tutor or panel to open
TILES = [
    ("Daily Conversation", "Practice real English, get corrections and learn new expressions.",
     "Start Chat", "💬", "#2f7bff", "Let's practise a daily conversation. Ask me a question."),
    ("What I’ve Learned", "Explore your grammar notes, vocabulary and key expressions.",
     "View Knowledge", "📖", "#10c9a0", "knowledge"),
    ("Grammar Academy", "Deep explanations and exercises.",
     "Learn Grammar", "🏛️", "#a44bff", "Teach me one grammar point with examples and a short exercise."),
    ("Writing Workshop", "Improve your writing with AI feedback.",
     "Start Writing", "📝", "#ffa51f", "Give me a short writing topic, then correct what I write."),
    ("My Mistakes", "Review your mistakes and practise again.",
     "Review Mistakes", "⚠️", "#ff3b7f", "mistakes"),
    ("My Progress", "Track your progress and see your achievements.",
     "View Report", "🏆", "#16d5e6", "progress"),
]


def open_tile(action):
    if action == "knowledge":
        st.session_state.panel = None
        st.session_state.open_knowledge = True
    elif action in ("mistakes", "progress"):
        st.session_state.panel = None if st.session_state.get("panel") == action else action
    else:
        st.session_state.panel = None
        st.session_state.draft = action
        send_message()


def session_notes():
    replies = [m for m in st.session_state.messages
               if m["role"] == "assistant" and m.get("user_text")]
    words, tips, mistakes = [], [], []
    for m in replies:
        p = parse_answer(m["content"])
        if p.get("new_word"):
            words.append(plain(p["new_word"]))
        if p.get("why"):
            tips.append(plain(p["why"]))
        fixed = plain(p.get("correction", ""))
        # skip praise such as "already correct": it is not a mistake
        if fixed and "already correct" not in fixed.lower():
            clean = lambda t: re.sub(r"\W+", "", t.lower())
            if clean(fixed) != clean(m["user_text"]):
                mistakes.append((m["user_text"], fixed))
    return replies, words, tips, mistakes


for row in range(2):
    for col, i in zip(st.columns(3, gap="medium"), range(row * 3, row * 3 + 3)):
        title, text, label, icon, colour, action = TILES[i]
        with col, st.container(key=f"tile_{i}"):
            st.markdown(
                f"""<style>
.st-key-tile_{i} {{ border:1.5px solid {colour}; border-radius:18px; padding:18px 16px;
  background:linear-gradient(160deg,{colour}44,#0a0f24 75%); box-shadow:0 0 18px {colour}66;
  text-align:center; margin-bottom:8px; }}
.st-key-tile_{i} button {{ border:1px solid {colour} !important; border-radius:99px !important;
  background:{colour}33 !important; }}
</style>
<div style="font-size:46px">{icon}</div>
<div style="font-size:21px;font-weight:700">{title}</div>
<div style="min-height:3.2rem;margin:6px 0;color:#d5d8ef">{text}</div>""",
                unsafe_allow_html=True,
            )
            st.button(f"{label} →", key=f"tile_button_{i}", on_click=open_tile,
                      args=(action,), use_container_width=True)
@st.dialog("What I’ve Learned", width="large")
def knowledge_dialog():
    file = st.file_uploader("Upload your lesson (PDF, DOCX or TXT)",
                            type=["pdf", "docx", "txt"], key="knowledge_file")
    if file is not None:
        try:
            with st.spinner("Saving to MongoDB..."):
                save_file(file.getvalue(), file.name)
            st.success(f"Stored in MongoDB: {file.name} ({file.size / 1024:.1f} KB)")
        except Exception as error:
            st.error(f"Could not save the file: {error}")

    with st.expander("Or paste your lesson"):
        st.text_area("Lesson text", key="knowledge_text", height=160,
                     label_visibility="collapsed")

    _, words, tips, _ = session_notes()
    if words or tips:
        st.markdown("**Notes from this conversation**")
        for item in words + tips:
            st.text("• " + item)

if st.session_state.pop("open_knowledge", False):
    knowledge_dialog()

panel = st.session_state.get("panel")

if panel:
    replies, words, tips, mistakes = session_notes()
    with st.container(border=True):
        if panel == "mistakes":
            st.subheader("My Mistakes")
            if not mistakes:
                st.write("No mistakes recorded yet.")
            for wrong, right in mistakes:
                st.text(f"You: {wrong}\nBetter: {right}")
        else:
            st.subheader("My Progress")
            a, b, c = st.columns(3)
            a.metric("Messages", len(replies))
            b.metric("Corrections", len(mistakes))
            c.metric("Notes", len(words) + len(tips))


# --------------------------------------------------
# CONVERSATION HISTORY
# --------------------------------------------------

with st.expander("Conversation history"):
    if not st.session_state.messages:
        st.caption("Nothing here yet.")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

            audio_path = message.get("audio_path")

            if message["role"] == "assistant" and audio_path:
                audio_file_path = Path(audio_path)

                if audio_file_path.is_file():
                    st.audio(str(audio_file_path), format="audio/wav")
                else:
                    st.warning("The tutor's audio file is no longer available.")