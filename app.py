import streamlit as st
import google.generativeai as genai
import os
import glob
import time

# --- 1. Konfigurasi Halaman ---
st.set_page_config(
    page_title="Chatbot Layanan Mandiri BPN Denpasar",
    page_icon=r"https://id.wikipedia.org/wiki/Berkas:Logo_BPN-KemenATR_%282017%29.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. Inisialisasi State ---
if "messages" not in st.session_state:
    st.session_state.messages = []

if "suggestions" not in st.session_state:
    st.session_state.suggestions = []

if "gemini_files" not in st.session_state:
    st.session_state.gemini_files = []

# --- 3. Load API Key ---
try:
    api_key = st.secrets["GEMINI_API_KEY"]
    genai.configure(api_key=api_key)
except FileNotFoundError:
    st.error("File .streamlit/secrets.toml tidak ditemukan.")
    st.stop()

# --- 4. Fungsi Load File (Silent) ---
def initialize_knowledge_base():
    if st.session_state.gemini_files:
        return

    local_pdf_files = glob.glob("data/*.pdf")
    if not local_pdf_files:
        st.error("⚠️ Folder 'data' kosong.")
        st.stop()

    loaded_files = []
    with st.spinner('Menyiapkan layanan...'):
        try:
            for file_path in local_pdf_files:
                file_name = os.path.basename(file_path)
                g_file = genai.upload_file(path=file_path, display_name=file_name)
                while g_file.state.name == "PROCESSING":
                    time.sleep(1)
                    g_file = genai.get_file(g_file.name)
                loaded_files.append(g_file)
            st.session_state.gemini_files = loaded_files
        except Exception as e:
            st.error(f"Error sistem: {e}")
            st.stop()

initialize_knowledge_base()

# ---Sidebar ---
with st.sidebar:
    try:
        st.image(r"C:\Users\kadek\Documents\chatbotv2\logo\logobpn.png", width=120)
    except:
        st.warning("Logo tidak ditemukan.")
        st.image("https://upload.wikimedia.org/wikipedia/commons/5/52/Logo_Badan_Pertanahan_Nasional_%28BPN%29.png", width=120)

    st.title("Kantor Pertanahan Kota Denpasar")
    st.markdown("---")
    
    st.subheader("📍 Lokasi Kantor")
    st.markdown("""
    Jl. Pudak No. 7, Dangin Puri Kangin, Kec. Denpasar Utara, Kota Denpasar, 80233
    """)
    
    st.subheader("🕒 Jam Pelayanan")
    st.markdown("""
    * **Senin - Kamis:** 08.00 - 15.00 WITA
    * **Jumat:** 08.00 - 15.30 WITA
    * **Sabtu - Minggu:** Libur
    """)
    
    st.subheader("📞 Kontak")
    st.markdown("""
    * **Whatsapp :** 081133335888
    * **E-mail :** kot-denpasar@atrbpn.go.id
    """)
    
    st.markdown("---")

    # --- BAGIAN DOWNLOAD TXT (SEDERHANA & STABIL) ---
    st.subheader("💾 Simpan Info")
    
    if st.session_state.messages:
        # Kita buat string teks biasa dari riwayat chat
        chat_text = "RIWAYAT CHAT LAYANAN BPN DENPASAR\n"
        chat_text += "=================================\n\n"
        
        for msg in st.session_state.messages:
            role = "ASISTEN BPN" if msg["role"] == "assistant" else "ANDA"
            content = msg["content"]
            chat_text += f"[{role}]\n{content}\n\n{'-'*30}\n\n"
            
        # Tombol Download TXT
        st.download_button(
            label="📄 Download Riwayat (.txt)",
            data=chat_text,
            file_name="riwayat_chat_bpn.txt",
            mime="text/plain",
            use_container_width=True,
            help="Simpan percakapan ini sebagai file teks."
        )
    else:
        st.caption("Chat masih kosong.")
    
    st.markdown("---")
    
    if st.button("🔄 Mulai Percakapan Baru", use_container_width=True):
        st.session_state.messages = []
        st.session_state.suggestions = []
        st.rerun()

    st.caption("© 2025 Bot Pelayanan Mandiri BPN")

# --- 6. Tampilan Utama (Main Chat) ---
st.title("Selamat Datang di Layanan Mandiri")
st.markdown("#### Asisten Virtual Informasi Pertanahan")
if not st.session_state.messages:
    st.info("💡 **Tips:** Tanyakan tentang syarat-syarat, atau alur pendaftaran layanan.")

# Menampilkan Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- 7. Fitur Saran Pertanyaan ---
if st.session_state.suggestions:
    st.write("---")
    st.caption("Pertanyaan terkait:")
    cols = st.columns(len(st.session_state.suggestions))
    for i, suggestion in enumerate(st.session_state.suggestions):
        with cols[i]:
            if st.button(suggestion, key=f"sug_{i}", use_container_width=True):
                st.session_state.temp_input = suggestion
                st.rerun()

elif len(st.session_state.messages) == 0:
    st.markdown("---")
    st.markdown("**Bingung mau tanya apa? Coba klik di bawah ini:**")
    col1, col2, col3 = st.columns(3)
    
    question_clicked = None
    with col1:
        if st.button("📄 Syarat Balik Nama", use_container_width=True):
            question_clicked = "Apa saja syarat untuk layanan Balik Nama Sertifikat?"
    with col2:
        if st.button("📄 Syarat Pengecekan", use_container_width=True):
            question_clicked = "Apa saja syarat layanan Pengecekan?"
    with col3:
        if st.button("🏛️ Alur Pendaftaran", use_container_width=True):
            question_clicked = "Jelaskan alur pendaftaran layanan pertanahan."

    if question_clicked:
        st.session_state.temp_input = question_clicked

# --- 8. Logic Chatting ---
user_input = st.chat_input("Ketik pertanyaan Anda di sini...")
final_prompt = user_input if user_input else st.session_state.get("temp_input")

if final_prompt:
    if "temp_input" in st.session_state:
        del st.session_state.temp_input
    
    st.session_state.suggestions = []

    st.session_state.messages.append({"role": "user", "content": final_prompt})
    with st.chat_message("user"):
        st.markdown(final_prompt)

    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        message_placeholder.markdown("⏳ _Sedang menyiapkan jawaban Anda..._")
        
        try:
            
            model = genai.GenerativeModel(
                model_name="gemini-2.5-flash", 
                system_instruction="""
                Kamu adalah Asisten Virtual Kantor Pertanahan (BPN) Kota Denpasar.
                Gaya bicaramu Sopan, Formal, dan Membantu.

                SUMBER PENGETAHUAN & PRIORITAS JAWABAN:
                1. **PRIORITAS 1 (DOKUMEN):** Cari jawaban di dalam dokumen PDF yang diupload. Jika ada, jawab sesuai dokumen.
                2. **PRIORITAS 2 (WEBSITE/UMUM):** Jika jawaban TIDAK ADA di dokumen, gunakan pengetahuan umummu tentang prosedur BPN dan ATR/BPN.
                
                ATURAN MENJAWAB:
                1. Jawab pertanyaan pengguna berdasarkan dokumen yang tersedia.
                2. Fokus jawaban harus akurat dan mudah dipahami.
                3. Jika pengguna bertanya mengenai syarat dokumen harus fotokopi atau asli jawab dengan dokumen harus fotokopi maupun scan.
                
                ATURAN KHUSUS UNTUK "SARAN PERTANYAAN" (OUTPUT):
                1. Setelah menjawab, berikan 3 saran pertanyaan tentang layanan lanjutan.
                2. PENTING: Saran pertanyaan HARUS tentang "SYARAT LAYANAN LAINNYA" (Contoh: Syarat Roya, Syarat Pemecahan, Syarat Balik Nama Waris).
                3. DILARANG memberikan saran terkait Biaya, Lama Waktu, atau Lokasi.
                4. Variasikan jenis layanan yang disarankan agar pengguna tahu layanan BPN itu banyak.
                
                FORMAT OUTPUT:
                [Jawaban Anda di sini]
                ---SARAN---
                [Saran 1]
                [Saran 2]
                [Saran 3]
                """
            )
            
            chat_content = [final_prompt]
            chat_content.extend(st.session_state.gemini_files)
            
            response = model.generate_content(chat_content)
            full_text = response.text
            
            if "---SARAN---" in full_text:
                parts = full_text.split("---SARAN---")
                answer_text = parts[0].strip()
                suggestions_raw = parts[1].strip().split("\n")
                new_suggestions = [s.strip() for s in suggestions_raw if s.strip()][:3]
            else:
                answer_text = full_text
                new_suggestions = []
            
            message_placeholder.markdown(answer_text)
            st.session_state.messages.append({"role": "assistant", "content": answer_text})
            
            st.session_state.suggestions = new_suggestions
            st.rerun()
            
        except Exception as e:
            st.error(f"DETAIL ERROR: {e}")