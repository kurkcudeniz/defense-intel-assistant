from sentence_transformers import SentenceTransformer, util
from bm25 import tokenize, idf_hesapla, bm25_skor

#===============================================
# HAZIRLIK
#===============================================
embedding_modeli = SentenceTransformer ("paraphrase-multilingual-MiniLM-L12-v2")

belgeler = [
    "Aselsan savunma elektroniği alanında faaliyet gösterir",
    "Aselsan 1975 yılında Ankara'da kuruldu",
    "Baykar TB2 ve Akıncı insansız hava araçları üretir",
    "Python yapay zeka projelerinde kullanılır",
    "Radar sistemleri hava savunmasında kritik rol oynar",
]

# Embeddingleri önceden hesapla (retriever için)
belge_vektorleri = embedding_modeli.encode(belgeler)

# ============================================================
# 1. BM25 ARAMA → belge indekslerini sıralı döndürür
#    verir: [en_iyi_indeks, ikinci_indeks, ...]
# ============================================================
def bm25_sirala(sorgu):
    idf = idf_hesapla(belgeler)
    ortalama_uzunluk = sum(len(tokenize(b)) for b in belgeler) / len(belgeler)

    skorlar = []
    for i, belge in enumerate(belgeler):
        skor = bm25_skor(sorgu, belge, idf, ortalama_uzunluk)
        skorlar.append((i, skor))

    # skora göre sırala, sadece indeksleri döndür
    skorlar.sort(key=lambda x: x[1], reverse=True)
    return [i for i, skor in skorlar]

# ============================================================
# 2. EMBEDDING ARAMA → belge indekslerini sıralı döndürür
#    verir: [en_iyi_indeks, ikinci_indeks, ...]
# ============================================================
def embedding_sirala(sorgu):
    soru_vektoru = embedding_modeli.encode(sorgu)
    benzerlikler = util.cos_sim(soru_vektoru, belge_vektorleri)[0]
    # En yüksek benzerlikten düşüğe indeksleri sırala
    sirali_indeksler = benzerlikler.argsort(descending=True)
    return [i.item() for i in sirali_indeksler]


# Test — iki yöntem farklı sıralama veriyor mu?
sorgu = "Aselsan ne zaman kuruldu"
print("Sorgu:", sorgu)
print("\nBM25 sıralaması (indeksler):", bm25_sirala(sorgu))
print("Embedding sıralaması (indeksler):", embedding_sirala(sorgu))

# ============================================================
# 3. RRF — iki sıralamayı tek sıralamada birleştirir
#    alır:  sıralama listeleri (indeks listeleri), k sabiti
#    verir: [(indeks, rrf_puani), ...] en yüksekten düşüğe
# ============================================================
def rrf_birlestir(siralamalar, k=60):
    # Her belgenin toplam RRF puanını tutacak sözlük
    rrf_puanlari = {}

    # Her sıralama listesini tek tek işle
    for siralama in siralamalar:
        # Bir listedeki her belgeyi, sırasıyla birlikte al
        for sira, belge_indeksi in enumerate(siralama):
            # Bu belgenin puanına 1/(k + sıra) ekle
            rrf_puanlari[belge_indeksi] = rrf_puanlari.get(belge_indeksi, 0) + 1 / (k + sira)

    # Puanlara göre yüksekten düşüğe sırala
    sirali = sorted(rrf_puanlari.items(), key=lambda x: x[1], reverse=True)
    return sirali


# Test — BM25 ve embedding sıralamalarını birleştir
sorgu = "Aselsan ne zaman kuruldu"
bm25_sonuc = bm25_sirala(sorgu)
embedding_sonuc = embedding_sirala(sorgu)

print("Sorgu:", sorgu)
print("\nBM25 sıralaması:", bm25_sonuc)
print("Embedding sıralaması:", embedding_sonuc)

hibrit = rrf_birlestir([bm25_sonuc, embedding_sonuc])

print("\n--- Hibrit (RRF) Sonuç ---")
for belge_indeksi, puan in hibrit:
    print(f"  [{puan:.4f}] {belgeler[belge_indeksi]}")