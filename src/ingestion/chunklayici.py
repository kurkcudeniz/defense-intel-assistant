# ============================================================
# CHUNK'LAMA — uzun metni örtüşmeli parçalara böler
#   alır:  temiz metin, hedef boyut, örtüşme miktarı
#   verir: chunk listesi (her biri string)
# ============================================================
def metni_chunkla(metin, hedef_boyut=500, ortusme=100):
    # ADIM 1: metni cümlelere böl (nokta, ünlem, soru işareti)
    # Basit yaklaşım: noktadan böl
    cumleler = metin.replace("!", ".").replace("?", ".").split(".")
    cumleler = [c.strip() for c in cumleler if c.strip()]

    chunklar = []
    mevcut_chunk = ""

    # ADIM 2: cümleleri sırayla ekle, hedef boyuta ulaşınca chunk'ı kapat
    for cumle in cumleler:
        # Bu cümleyi eklersek hedef boyutu aşar mı?
        if len(mevcut_chunk) + len(cumle) > hedef_boyut and mevcut_chunk:
            # Mevcut chunk'ı kaydet
            chunklar.append(mevcut_chunk.strip())
            # ADIM 3: overlap — son kısmı yeni chunk'a taşı
            mevcut_chunk = mevcut_chunk[-ortusme:] + " " + cumle + ". "
        else:
            # Cümleyi mevcut chunk'a ekle
            mevcut_chunk += cumle + ". "

    # Son chunk'ı da ekle (döngü bitince elde kalan)
    if mevcut_chunk.strip():
        chunklar.append(mevcut_chunk.strip())

    return chunklar


# ============================================================
# TEST
# ============================================================
if __name__ == "__main__":
    ornek_metin = (
        "ASELSAN 1975 yılında kuruldu. Savunma elektroniği alanında çalışır. "
        "Ankara'da merkezi bulunur. Radar sistemleri üretir. "
        "Haberleşme cihazları geliştirir. Elektronik harp sistemleri yapar. "
        "5 ilde iştiraki vardır. Türkiye'nin en büyük savunma şirketidir."
    ) * 3  # metni uzatmak için 3 kez tekrarla

    chunklar = metni_chunkla(ornek_metin, hedef_boyut=200, ortusme=50)

    print(f"Metin uzunluğu: {len(ornek_metin)} karakter")
    print(f"Chunk sayısı: {len(chunklar)}\n")
    for i, chunk in enumerate(chunklar):
        print(f"--- Chunk {i} ({len(chunk)} karakter) ---")
        print(chunk)
        print()