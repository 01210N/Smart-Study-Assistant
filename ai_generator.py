import os
from typing import List
from pydantic import BaseModel, Field
from google import genai
from google.genai import types


class Flashcard(BaseModel):
    istilah: str = Field(description="Konsep kunci, istilah, atau pertanyaan singkat")
    definisi: str = Field(description="Penjelasan ringkas dan jelas dari istilah tersebut")


class QuizQuestion(BaseModel):
    pertanyaan: str = Field(description="Pertanyaan pilihan ganda yang menguji pemahaman materi")
    opsi_a: str = Field(description="Pilihan jawaban A")
    opsi_b: str = Field(description="Pilihan jawaban B")
    opsi_c: str = Field(description="Pilihan jawaban C")
    opsi_d: str = Field(description="Pilihan jawaban D")
    jawaban_benar: str = Field(description="Huruf jawaban yang benar: 'A', 'B', 'C', atau 'D'")
    penjelasan: str = Field(description="Alasan singkat mengapa jawaban tersebut benar")


class StudyPack(BaseModel):
    judul_materi: str = Field(description="Judul topik utama dari materi")
    ringkasan: str = Field(description="Ringkasan terstruktur dalam format Markdown dengan poin-poin penting")
    flashcards: List[Flashcard] = Field(description="Daftar 6 hingga 8 kartu hafalan dari konsep terpenting")
    kuis: List[QuizQuestion] = Field(description="Daftar soal pilihan ganda berkualitas tinggi")


def generate_study_pack(text_content: str, num_questions: int = 5, api_key: str = None) -> StudyPack:
    """Mengirim teks materi ke Gemini API dan mengembalikan paket belajar terstruktur."""
    key = api_key or os.getenv("GEMINI_API_KEY")
    if not key or key == "masukkan_api_key_kamu_di_sini":
        raise ValueError("GEMINI_API_KEY belum diatur. Masukkan API Key di file .env atau sidebar aplikasi.")

    client = genai.Client(api_key=key)

    # Batasi panjang teks agar tetap cepat dan hemat token
    max_chars = 35000
    trimmed_text = text_content[:max_chars]

    prompt = f"""
Kamu adalah asisten belajar akademik untuk mahasiswa. Analisis teks materi kuliah berikut dan buatkan paket belajar lengkap dalam Bahasa Indonesia yang jelas, akurat, dan mudah dipahami:

1. Judul materi yang relevan.
2. Ringkasan komprehensif (gunakan bullet points dan bold pada istilah penting).
3. 6-8 Flashcards berisi istilah/konsep kunci dan penjelasannya.
4. Tepat {num_questions} soal kuis pilihan ganda (A, B, C, D) yang menguji pemahaman konsep (bukan sekadar hafalan kata), lengkap dengan kunci jawaban ('A'/'B'/'C'/'D') dan pembahasannya.

Materi Kuliah:
{trimmed_text}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=StudyPack,
            temperature=0.3,
        ),
    )

    return StudyPack.model_validate_json(response.text)
