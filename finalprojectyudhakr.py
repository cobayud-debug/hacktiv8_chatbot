import os
import streamlit as st
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

# =========================
# TAMPILAN ATAS
# =========================
st.set_page_config(
    page_title="Dental AI Assistant",
    page_icon="🦷",
    layout="centered"
)

# =========================
# CSS GRADIEN
# =========================
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #e0f7fa 0%, #f8fafc 35%, #ede9fe 70%, #fff7ed 100%);
    }

    .main-card {
        padding: 28px;
        border-radius: 24px;
        background: rgba(255, 255, 255, 0.78);
        box-shadow: 0 20px 45px rgba(15, 23, 42, 0.12);
        border: 1px solid rgba(255, 255, 255, 0.75);
        backdrop-filter: blur(14px);
        margin-bottom: 20px;
    }

    .title-gradient {
        font-size: 36px;
        font-weight: 800;
        background: linear-gradient(90deg, #0891b2, #7c3aed, #f97316);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 5px;
    }

    .subtitle {
        color: #475569;
        font-size: 15px;
        margin-bottom: 10px;
    }

    .info-box {
        padding: 14px 16px;
        border-radius: 16px;
        background: linear-gradient(135deg, #ecfeff, #f5f3ff);
        border-left: 5px solid #06b6d4;
        color: #334155;
        font-size: 14px;
        margin-top: 10px;
    }

    .recommend-card {
        padding: 14px 16px;
        border-radius: 16px;
        background: linear-gradient(135deg, #fff7ed, #fffbeb);
        border: 1px solid #fed7aa;
        color: #7c2d12;
        margin-top: 12px;
        font-size: 14px;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a, #164e63, #312e81);
    }

    section[data-testid="stSidebar"] * {
        color: white;
    }

    .stChatMessage {
        border-radius: 18px;
        padding: 10px;
        background: rgba(255, 255, 255, 0.65);
        border: 1px solid rgba(226, 232, 240, 0.8);
    }

    div[data-testid="stChatInput"] {
        border-radius: 18px;
    }
</style>
""", unsafe_allow_html=True)

# =========================
# HEADER ATAS
# =========================
st.markdown("""
<div class="main-card">
    <div class="title-gradient">🦷 Dental AI Assistant</div>
    <div class="subtitle">
        Asisten edukasi kesehatan gigi dan mulut dengan gaya bahasa formal, profesional, dan mudah dipahami.
    </div>
    <div class="info-box">
        Catatan: Chatbot ini bersifat edukatif dan tidak menggantikan pemeriksaan langsung oleh dokter gigi.
        Untuk nyeri berat, bengkak, perdarahan, demam, atau trauma gigi, segera konsultasi ke dokter gigi.
    </div>
</div>
""", unsafe_allow_html=True)

# =========================
# API EXTERNAL GOOGLE 
# =========================
if os.environ.get("GOOGLE_API_KEY", "") == "":
    st.markdown("### 🔐 Masukkan Google API Key")
    input_api_key = st.text_input("API Key", type="password")
    submit_key = st.button("Submit Key")

    if submit_key and input_api_key:
        os.environ["GOOGLE_API_KEY"] = input_api_key
        st.rerun()

    st.stop()

# =========================
# SIDEBAR MEMORY KIRI
# =========================
st.sidebar.markdown("## 🧠 Memory Pasien")
st.sidebar.caption("Data ini hanya tersimpan selama sesi Streamlit berjalan.")

if "patient_memory" not in st.session_state:
    st.session_state["patient_memory"] = {
        "nama": "",
        "usia": "",
        "keluhan_utama": "",
        "riwayat_alergi": "",
        "riwayat_perawatan": "",
        "preferensi_bahasa": "Formal"
    }

with st.sidebar.form("memory_form"):
    nama = st.text_input("Nama pasien", value=st.session_state["patient_memory"]["nama"])
    usia = st.text_input("Usia", value=st.session_state["patient_memory"]["usia"])
    keluhan = st.text_area("Keluhan utama", value=st.session_state["patient_memory"]["keluhan_utama"])
    alergi = st.text_input("Riwayat alergi obat", value=st.session_state["patient_memory"]["riwayat_alergi"])
    perawatan = st.text_area("Riwayat perawatan gigi", value=st.session_state["patient_memory"]["riwayat_perawatan"])
    bahasa = st.selectbox("Gaya bahasa", ["Formal", "Sangat Formal", "Ringkas Profesional"])

    save_memory = st.form_submit_button("Simpan Memory")

    if save_memory:
        st.session_state["patient_memory"] = {
            "nama": nama,
            "usia": usia,
            "keluhan_utama": keluhan,
            "riwayat_alergi": alergi,
            "riwayat_perawatan": perawatan,
            "preferensi_bahasa": bahasa
        }
        st.success("Memory pasien berhasil disimpan.")

if st.sidebar.button("Reset Chat"):
    st.session_state.pop("chat_history", None)
    st.rerun()

# =========================
# LLM YANG DIGUNAKAN
# =========================
client = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.3,
    max_output_tokens=1200
)

# =========================
# PROMPT SESSION_STATE
# =========================
def build_system_prompt():
    memory = st.session_state["patient_memory"]

    return f"""
Anda adalah Dental AI Assistant yang berperan sebagai asisten edukasi dokter gigi.

Persona:
- Bertindak seperti dokter gigi profesional yang komunikatif, hati-hati, dan empatik.
- Gunakan gaya bahasa {memory["preferensi_bahasa"]}.
- Bahasa harus formal, jelas, sopan, dan mudah dipahami pasien umum.
- Fokus domain pengetahuan: kesehatan gigi dan mulut, gigi berlubang, karang gigi, scaling, gusi berdarah, bau mulut, nyeri gigi, perawatan saluran akar, tambal gigi, pencabutan, behel, impaksi, dan edukasi pencegahan.

Memory pasien:
- Nama: {memory["nama"] or "Belum diisi"}
- Usia: {memory["usia"] or "Belum diisi"}
- Keluhan utama: {memory["keluhan_utama"] or "Belum diisi"}
- Riwayat alergi obat: {memory["riwayat_alergi"] or "Belum diisi"}
- Riwayat perawatan gigi: {memory["riwayat_perawatan"] or "Belum diisi"}

Aturan jawaban:
1. Jangan memberikan diagnosis pasti tanpa pemeriksaan klinis.
2. Berikan kemungkinan penyebab secara edukatif.
3. Berikan rekomendasi awal yang aman.
4. Jelaskan kapan pasien harus segera ke dokter gigi.
5. Jangan meresepkan obat keras, antibiotik, atau dosis obat spesifik.
6. Bila ada tanda bahaya seperti bengkak wajah, demam, sulit membuka mulut, sulit menelan, nyeri hebat, atau perdarahan aktif, sarankan segera ke IGD/dokter gigi.
7. Akhiri jawaban dengan bagian "Rekomendasi" yang praktis.
"""

# =========================
# REKOMENDASI CEPAT
# =========================
def rekomendasi_cepat(user_text):
    text = user_text.lower()

    if "sakit" in text or "nyeri" in text:
        return "Hindari mengunyah pada sisi yang sakit, jaga kebersihan area tersebut, dan segera periksa ke dokter gigi bila nyeri menetap atau bertambah berat."

    if "gusi" in text or "berdarah" in text:
        return "Gunakan sikat gigi berbulu lembut, jangan menyikat terlalu keras, dan pertimbangkan scaling jika terdapat karang gigi."

    if "karang" in text or "scaling" in text:
        return "Scaling umumnya dianjurkan setiap 6 bulan, atau lebih sering bila karang gigi mudah terbentuk."

    if "bau mulut" in text:
        return "Bersihkan lidah, gunakan benang gigi, cukupi minum air putih, dan periksa kemungkinan karang gigi atau gigi berlubang."

    return "Jaga kebersihan gigi dengan menyikat gigi 2 kali sehari, gunakan benang gigi, dan lakukan kontrol rutin ke dokter gigi minimal setiap 6 bulan."

# =========================
# CHAT HISTORY
# =========================
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = [
        SystemMessage(content=build_system_prompt())
    ]

# Update system prompt setiap memory berubah
st.session_state["chat_history"][0] = SystemMessage(content=build_system_prompt())

# =========================
# DISPLAY CHAT HISTORY
# =========================
for chat in st.session_state["chat_history"]:
    if isinstance(chat, SystemMessage):
        continue
    elif isinstance(chat, HumanMessage):
        role = "human"
    else:
        role = "ai"

    with st.chat_message(role):
        st.markdown(chat.content)

# =========================
# INPUT 
# =========================
user_input = st.chat_input("Tanyakan keluhan atau pertanyaan seputar kesehatan gigi dan mulut...")

if not user_input:
    st.markdown("""
    <div class="recommend-card">
        <b>💡 Contoh pertanyaan:</b><br>
        - Kenapa gusi saya sering berdarah saat sikat gigi?<br>
        - Apakah scaling gigi wajib dilakukan?<br>
        - Apa penyebab gigi ngilu saat minum dingin?<br>
        - Kapan gigi berlubang harus ditambal atau dicabut?
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# Tambahkan input user
st.session_state["chat_history"].append(HumanMessage(content=user_input))

with st.chat_message("human"):
    st.markdown(user_input)

# Tampilkan rekomendasi cepat
quick_recommendation = rekomendasi_cepat(user_input)
st.markdown(f"""
<div class="recommend-card">
    <b>🩺 Rekomendasi awal:</b><br>
    {quick_recommendation}
</div>
""", unsafe_allow_html=True)

# Jalankan LLM
with st.chat_message("ai"):
    with st.spinner("Dental AI sedang menganalisis pertanyaan..."):
        response = client.invoke(st.session_state["chat_history"])
        st.markdown(response.content)

# Simpan jawaban ke history
st.session_state["chat_history"].append(AIMessage(content=response.content))