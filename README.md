# 🎓 Smart Study Assistant (PDF/PPT to Quiz & Flashcards)

Aplikasi asisten belajar berbasis **Python**, **Streamlit**, **SQLite**, dan **Gemini API** yang mengubah file materi kuliah (`.pdf` atau `.pptx`) menjadi ringkasan terstruktur, flashcard interaktif, dan latihan soal otomatis.

## 🚀 Cara Menjalankan Proyek

1. **Ekstrak folder** ini dan buka terminal di dalam folder `smart-study-assistant`.
2. **Buat dan aktifkan Virtual Environment**:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Mac/Linux:
   source venv/bin/activate
   ```
3. **Instal semua library yang dibutuhkan**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Atur API Key**:
   - Ubah nama file `.env.example` menjadi `.env`.
   - Isi `GEMINI_API_KEY` dengan API Key gratis dari [Google AI Studio](https://aistudio.google.com/). *(Atau kamu juga bisa memasukkannya langsung di sidebar aplikasi saat dijalankan).*
5. **Jalankan aplikasi**:
   ```bash
   streamlit run app.py
   ```
