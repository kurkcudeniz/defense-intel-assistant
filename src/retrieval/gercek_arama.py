from sentence_transformers import SentenceTransformer, util
from veri_yukleyici import chunklari_yukle
from bm25 import tokenize, idf_hesapla, bm25_skor


# ============================================================
# HAZIRLIK — bir kere çalışır, her şeyi hazırlar
# ============================================================
print("1. Chunk'lar yükleniyor...")
metinler, metadata = chunklari_yukle("data/processed/aselsan_2023_chunks.json")
print(f"   {len(metinler)} chunk yüklendi")

print("2. Embedding modeli yükleniyor...")
embedding_modeli = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

print("3. Tüm chunk'lar embedding'e çevriliyor (biraz sürebilir)...")
chunk_vektorleri = embedding_modeli.encode(metinler, show_progress_bar=True)
print(f"   {len(chunk_vektorleri)} vektör hazır")


# ============================================================
# EMBEDDING ARAMA — anlam bazlı, sıralı indeksler döndürür
# ============================================================
def embedding_sirala(soru):
    soru_vektoru = embedding_modeli.encode(soru)
    benzerlikler = util.cos_sim(soru_vektoru, chunk_vektorleri)[0]
    sirali_indeksler = benzerlikler.argsort(descending=True)
    return [i.item() for i in sirali_indeksler]


# ============================================================
# BM25 ARAMA — kelime bazlı, sıralı indeksler döndürür
# ============================================================
def bm25_sirala(soru):
    idf = idf_hesapla(metinler)
    ortalama_uzunluk = sum(len(tokenize(m)) for m in metinler) / len(metinler)
    skorlar = []
    for i, metin in enumerate(metinler):
        skor = bm25_skor(soru, metin, idf, ortalama_uzunluk)
        skorlar.append((i, skor))
    skorlar.sort(key=lambda x: x[1], reverse=True)
    return [i for i, skor in skorlar]


# ============================================================
# RRF — iki sıralamayı birleştir
# ============================================================
def rrf_birlestir(siralamalar, k=60):
    rrf_puanlari = {}
    for siralama in siralamalar:
        for sira, indeks in enumerate(siralama):
            rrf_puanlari[indeks] = rrf_puanlari.get(indeks, 0) + 1 / (k + sira)
    sirali = sorted(rrf_puanlari.items(), key=lambda x: x[1], reverse=True)
    return sirali


# ============================================================
# HYBRID ARAMA — hepsini birleştirir, en iyi k sonucu getirir
# ============================================================
def hybrid_ara(soru, kac_tane=3):
    emb_siralama = embedding_sirala(soru)
    bm25_siralama = bm25_sirala(soru)
    hibrit = rrf_birlestir([emb_siralama, bm25_siralama])
    return hibrit[:kac_tane]

# ============================================================
# GENERATOR — bulunan chunk'lara bakıp Claude ile cevap üretir
# ============================================================
import os
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
claude = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def cevap_uret(soru, kac_tane=3):
    # 1. Hybrid arama ile alakalı chunk'ları bul
    sonuclar = hybrid_ara(soru, kac_tane=kac_tane)

    # 2. Bulunan chunk'ları tek bağlama birleştir (kaynak bilgisiyle)
    baglam = ""
    for indeks, puan in sonuclar:
        sayfa = metadata[indeks]["sayfa"]
        baglam += f"[Sayfa {sayfa}]\n{metinler[indeks]}\n\n"

    # 3. Claude'a gönderilecek prompt
    prompt = f"""Aşağıdaki ASELSAN faaliyet raporu alıntılarına dayanarak soruyu cevapla.
Sadece verilen bilgileri kullan. Bilgi yoksa "Bu bilgi belgede bulunamadı" de.
Cevabında hangi sayfadan bilgi aldığını belirt.

Bilgiler:
{baglam}

Soru: {soru}

Cevap:"""

    # 4. Claude'dan cevap al
    yanit = claude.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}],
    )

    return yanit.content[0].text


# ============================================================
# TEST — gerçek soru sor!
# ============================================================
if __name__ == "__main__":
    soru = "ASELSAN'ın Azerbaycan ile ilgili projeleri neler?"
    print(f"\n{'='*60}")
    print(f"SORU: {soru}")
    print('='*60)

    cevap = cevap_uret(soru)
    print(f"\nCEVAP:\n{cevap}")