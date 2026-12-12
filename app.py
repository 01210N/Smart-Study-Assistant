import os
import streamlit as st
from dotenv import load_dotenv
import database as db
from extractor import extract_content
from ai_generator import generate_study_pack

# Muat variabel lingkungan dari .env
load_dotenv()
db.init_db()

st.set_page_config(
    page_title="Smart Study Assistant",
    page_icon="🎓",
    layout="wide",
)

# Custom CSS untuk tampilan kartu yang lebih bersih
st.markdown(
    """
    <style>
    .flashcard-box {
        background-color: #1e293b;
        color: #f8fafc;
        padding: 2rem;
        border-radius: 14px;
        border: 1px solid #334155;
        min-height: 200px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
        margin-bottom: 1rem;
    }
    .flashcard-label {
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        color: #38bdf8;
        margin-bottom: 0.75rem;
    }
    .flashcard-text {
        font-size: 1.35rem;
        font-weight: 600;
        line-height: 1.5;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Inisialisasi Session State
if "active_materi_id" not in st.session_state:
    st.session_state.active_materi_id = None
if "fc_index" not in st.session_state:
    st.session_state.fc_index = 0
if "fc_flipped" not in st.session_state:
    st.session_state.fc_flipped = False
if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False

# ================= SIDEBAR =================
with st.sidebar:
    st.title("🎓 Smart Study AI")
    st.caption("Asisten Belajar & Generator Kuis dari PDF/PPT")

    st.divider()
    st.subheader("📤 Unggah Materi Baru")
    uploaded_file = st.file_uploader("Pilih file PDF atau PPTX", type=["pdf", "pptx"])
    num_questions = st.slider("Jumlah Soal Kuis", min_value=3, max_value=10, value=5)

    if st.button("✨ Proses Materi", type="primary", use_container_width=True):
        if not uploaded_file:
            st.warning("Silakan pilih file PDF atau PPTX terlebih dahulu.")
        else:
            with st.spinner("Membaca dokumen & menyusun materi belajar..."):
                try:
                    raw_text = extract_content(uploaded_file)
                    if len(raw_text.strip()) < 50:
                        st.error("Teks dalam dokumen terlalu sedikit atau berupa gambar hasil scan.")
                    else:
                        study_pack = generate_study_pack(
                            raw_text, num_questions=num_questions
                        )
                        new_id = db.save_materi(uploaded_file.name, study_pack.model_dump())
                        st.session_state.active_materi_id = new_id
                        st.session_state.fc_index = 0
                        st.session_state.fc_flipped = False
                        st.session_state.quiz_submitted = False
                        st.success("Materi berhasil diproses!")
                        st.rerun()
                except Exception as e:
                    st.error(f"Terjadi kesalahan: {e}")

    st.divider()
    st.subheader("📚 Riwayat Materi")
    daftar_materi = db.get_all_materi()
    if not daftar_materi:
        st.info("Belum ada materi tersimpan.")
    else:
        for item in daftar_materi:
            col1, col2 = st.columns([4, 1])
            with col1:
                label = f"{item['judul_materi'][:28]}..." if len(item["judul_materi"]) > 28 else item["judul_materi"]
                if st.button(f"📄 {label}", key=f"select_{item['id']}", use_container_width=True):
                    st.session_state.active_materi_id = item["id"]
                    st.session_state.fc_index = 0
                    st.session_state.fc_flipped = False
                    st.session_state.quiz_submitted = False
                    st.rerun()
            with col2:
                if st.button("🗑️", key=f"del_{item['id']}", help="Hapus materi"):
                    db.delete_materi(item["id"])
                    if st.session_state.active_materi_id == item["id"]:
                        st.session_state.active_materi_id = None
                    st.rerun()

# ================= MAIN AREA =================
if not st.session_state.active_materi_id:
    st.header("Selamat Datang di Smart Study Assistant 👋")
    st.markdown(
        """
        Ubah slide presentasi atau modul PDF kuliahmu menjadi **ringkasan terstruktur**, **flashcard interaktif**, dan **latihan soal otomatis** dalam hitungan detik.

        **Cara Mulai:**
        1. Masukkan **Gemini API Key** di menu sebelah kiri (atau isi di file `.env`).
        2. Unggah file materi kuliah berformat `.pdf` atau `.pptx`.
        3. Klik **Proses Materi** dan mulai belajar!
        """
    )
else:
    data = db.get_materi_by_id(st.session_state.active_materi_id)
    if not data:
        st.session_state.active_materi_id = None
        st.rerun()

    pack = data["study_pack"]
    st.title(pack["judul_materi"])
    st.caption(f"Sumber file: `{data['nama_file']}` • Diproses pada: {data['tanggal_dibuat']}")

    tab_ringkasan, tab_flashcard, tab_kuis, tab_riwayat = st.tabs(
        ["📝 Ringkasan Materi", "🗂️ Mode Flashcard", "🎯 Simulasi Kuis", "📊 Riwayat Skor"]
    )

    # --- TAB 1: RINGKASAN ---
    with tab_ringkasan:
        st.markdown(pack["ringkasan"])
        st.divider()
        export_md = f"# {pack['judul_materi']}\n\n## Ringkasan\n{pack['ringkasan']}\n\n## Bank Soal\n"
        for idx, q in enumerate(pack["kuis"], 1):
            export_md += f"\n{idx}. {q['pertanyaan']}\n- A. {q['opsi_a']}\n- B. {q['opsi_b']}\n- C. {q['opsi_c']}\n- D. {q['opsi_d']}\n**Jawaban: {q['jawaban_benar']}** ({q['penjelasan']})\n"

        st.download_button(
            label="⬇️ Unduh Catatan & Bank Soal (.md)",
            data=export_md,
            file_name=f"Catatan_{data['nama_file']}.md",
            mime="text/markdown",
        )

    # --- TAB 2: FLASHCARD ---
    with tab_flashcard:
        cards = pack["flashcards"]
        total_cards = len(cards)
        idx = st.session_state.fc_index % total_cards
        current_card = cards[idx]

        st.progress((idx + 1) / total_cards, text=f"Kartu {idx + 1} dari {total_cards}")

        if not st.session_state.fc_flipped:
            st.markdown(
                f"""
                <div class="flashcard-box">
                    <div class="flashcard-label">Konsep / Istilah</div>
                    <div class="flashcard-text">{current_card['istilah']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"""
                <div class="flashcard-box" style="border-color: #22c55e;">
                    <div class="flashcard-label" style="color: #4ade80;">Penjelasan</div>
                    <div class="flashcard-text" style="font-size: 1.15rem; font-weight: 400;">{current_card['definisi']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        c1, c2, c3 = st.columns([1, 2, 1])
        with c1:
            if st.button("⬅️ Sebelumnya", use_container_width=True):
                st.session_state.fc_index = (idx - 1) % total_cards
                st.session_state.fc_flipped = False
                st.rerun()
        with c2:
            if st.button("🔄 Balik Kartu", type="primary", use_container_width=True):
                st.session_state.fc_flipped = not st.session_state.fc_flipped
                st.rerun()
        with c3:
            if st.button("Selanjutnya ➡️", use_container_width=True):
                st.session_state.fc_index = (idx + 1) % total_cards
                st.session_state.fc_flipped = False
                st.rerun()

    # --- TAB 3: KUIS ---
    with tab_kuis:
        questions = pack["kuis"]
        with st.form(key=f"quiz_form_{data['id']}"):
            user_answers = {}
            for i, q in enumerate(questions):
                st.markdown(f"**{i + 1}. {q['pertanyaan']}**")
                options = [
                    f"A. {q['opsi_a']}",
                    f"B. {q['opsi_b']}",
                    f"C. {q['opsi_c']}",
                    f"D. {q['opsi_d']}",
                ]
                choice = st.radio(
                    f"Pilih jawaban untuk soal {i + 1}:",
                    options,
                    index=None,
                    key=f"q_{data['id']}_{i}",
                    label_visibility="collapsed",
                )
                user_answers[i] = choice[0] if choice else None
                st.write("")

            submitted = st.form_submit_button("✅ Kumpulkan Jawaban", type="primary")
            if submitted:
                if None in user_answers.values():
                    st.warning("Harap jawab semua soal sebelum mengumpulkan.")
                else:
                    benar = sum(
                        1 for i, q in enumerate(questions) if user_answers[i] == q["jawaban_benar"]
                    )
                    total = len(questions)
                    skor = round((benar / total) * 100)
                    db.save_quiz_result(data["id"], skor, benar, total)
                    st.session_state.quiz_submitted = True
                    st.session_state.last_quiz_result = (skor, benar, total, user_answers)

        if st.session_state.quiz_submitted and "last_quiz_result" in st.session_state:
            skor, benar, total, saved_answers = st.session_state.last_quiz_result
            st.divider()
            if skor >= 80:
                st.balloons()
                st.success(f"🎉 Luar Biasa! Skor Kamu: **{skor}/100** ({benar} dari {total} benar)")
            elif skor >= 60:
                st.info(f"👍 Cukup Baik! Skor Kamu: **{skor}/100** ({benar} dari {total} benar)")
            else:
                st.error(f"📖 Perlu Belajar Lagi! Skor Kamu: **{skor}/100** ({benar} dari {total} benar)")

            st.subheader("Pembahasan Jawaban:")
            for i, q in enumerate(questions):
                ans = saved_answers.get(i)
                is_correct = ans == q["jawaban_benar"]
                icon = "✅" if is_correct else "❌"
                with st.expander(f"{icon} Soal {i + 1}: Jawabanmu ({ans}) | Kunci ({q['jawaban_benar']})"):
                    st.write(f"**Pertanyaan:** {q['pertanyaan']}")
                    st.write(f"**Penjelasan:** {q['penjelasan']}")

    # --- TAB 4: RIWAYAT SKOR ---
    with tab_riwayat:
        history = db.get_quiz_history(data["id"])
        if not history:
            st.info("Belum ada riwayat pengerjaan kuis untuk materi ini.")
        else:
            st.subheader("Perkembangan Nilai Latihan")
            chart_data = [h["skor"] for h in reversed(history)]
            st.line_chart(chart_data)

            for h in history:
                st.write(
                    f"- **{h['tanggal_ujian']}** — Skor: **{h['skor']}/100** ({h['benar']}/{h['total_soal']} benar)"
                )
