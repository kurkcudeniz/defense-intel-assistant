import math
#===============================================
# 1. Tokenize - metni kelimelere böler, küçük harflere çevirir
# alır: bir metin(string)
# verir: kelime listesi
# ================================================
import re

def tokenize (metin):
    metin = metin.lower()
    # Harf ve rakam dışındaki her şeyi boşlukla değiştir (noktalama temizliği)
    metin = re.sub(r"[^\wçğıöşü]", " ", metin)
    # Boşluklardan böl
    return metin.split()

# TEST
print(tokenize("Aselsan 1975 yılında Ankara'da KURULDU"))

#===============================================
# 2. IDF HESAPLA - her kelimenin ayırt edici özelliğini ölçer
# alır: belge listesi
# verir:{kelime: idf_değeri sözlüğü}
#===============================================
def idf_hesapla(belgeler):
    belge_sayisi = len(belgeler)

    # Her kelimenin kaç belgede geçtiğini say
    her_kelime_kac_belgede = {}
    for belge in belgeler:
        #Bir belgedeki benzersiz kelimeler (set = tekrarsız)
        benzersiz_kelimeler = set(tokenize(belge))
        for kelime in benzersiz_kelimeler:
            her_kelime_kac_belgede[kelime] = her_kelime_kac_belgede.get(kelime, 0) +1
    
    # Her kelime için IDF hesapla
    idf = {}
    for kelime, gecen_belge_sayisi in her_kelime_kac_belgede.items():
        idf[kelime] = math.log((belge_sayisi + 1) / (gecen_belge_sayisi + 1)) +1

    return idf

# TEST
belgeler = [
    "Aselsan savunma şirketidir",
    "Aselsan, Ankara'da kuruldu",
    "Python bir programlama dilidir",
]
idf_degerleri = idf_hesapla(belgeler)
for kelime, deger in idf_degerleri.items():
    print(f"{kelime}: {deger:.2f}")

#===============================================
# 3. BM25 SCORE HESAPLA - her belgenin sorguya uyumluluğunu hesaplar
# alır: sorgu, belge, idf sözlüğü, ortalama belge uzunluğu
# verir: tek bir skor (yüksek = alakalı)
#===============================================
def bm25_skor(sorgu, belge, idf, ortalama_uzunluk, k1=1.5, b=0.75):
    sorgu_kelimeleri = tokenize(sorgu)
    belge_kelimeleri = tokenize(belge)
    belge_uzunlugu = len(belge_kelimeleri)

    skor = 0.0
    for kelime in sorgu_kelimeleri:
        # Bu kelime belgede kaç kez geçiyor? (TF)
        tf = belge_kelimeleri.count(kelime)

        # Kelime IDF sözlüğünde yoksa atla (skora katkısı 0)
        if kelime not in idf:
            continue
        
        # BM25 formülü
        pay = tf * (k1 + 1)
        payda = tf + k1 * (1 - b + b * (belge_uzunlugu / ortalama_uzunluk))
        skor += idf[kelime] * (pay / payda)

    return skor

# ============================================================
# 4. ARA — tüm belgeleri skorlar, en iyi k tanesini getirir
#    alır:  sorgu, belge listesi, kaç sonuç isteniyor
#    verir: [(belge, skor), ...] en yüksekten düşüğe
# ============================================================
def ara(sorgu, belgeler, kac_tane=2):
    # 1. IDF'i hesapla (2. fonksiyonu kullan)
    idf = idf_hesapla(belgeler)

    # 2. Ortalama belge uzunluğunu hesapla
    toplam_uzunluk = 0
    for belge in belgeler:
        toplam_uzunluk += len(tokenize(belge))
    ortalama_uzunluk = toplam_uzunluk / len(belgeler)

    # 3. Her belge için BM25 skorunu hesapla
    skorlar = []
    for belge in belgeler:
        skor = bm25_skor(sorgu, belge, idf, ortalama_uzunluk)
        skorlar.append((belge, skor))

    # 4. Skora göre yüksekten düşüğe sırala
    skorlar.sort(key=lambda x: x[1], reverse=True)

    # 5. En iyi k tanesini döndür
    return skorlar[:kac_tane]


# ============================================================
# TEST — BM25 baştan sona
# ============================================================
test_belgeleri = [
    "Aselsan savunma elektroniği alanında faaliyet gösterir",
    "Aselsan 1975 yılında Ankara'da kuruldu",
    "Baykar TB2 ve Akıncı insansız hava araçları üretir",
    "Python yapay zeka projelerinde kullanılır",
]

sorgu = "Aselsan ne zaman kuruldu"
print(f"\nSorgu: {sorgu}\n")
print("BM25 Sonuçları:")
for belge, skor in ara(sorgu, test_belgeleri):
    print(f"  [{skor:.2f}] {belge}")