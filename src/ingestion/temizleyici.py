# ============================================================
# METİN TEMİZLEME — ham PDF metnini RAG için temizler
#   alır:  ham sayfa metni (string)
#   verir: temizlenmiş metin (string) veya None (çöpse)
# ============================================================
def sayfa_metnini_temizle(ham_metin):
    # --- ADIM 1: metni satırlara böl ---
    # Neden? Çünkü header silme ve tire birleştirme satır bazlı işler.
    satirlar = ham_metin.split("\n")

    temiz_satirlar = []

    # --- ADIM 2: her satırı tek tek işle ---
    for satir in satirlar:
        satir = satir.strip()  # baş/son boşlukları temizle

        # ADIM 2a: boş satırı atla
        if not satir:
            continue

       # ADIM 2b: header satırını atla (Sorun 1)
        # Header'ın karakteristik ifadeleri — bunlardan biri varsa satır header'dır
        header_ifadeleri = [
            "FAALİYET RAPORU",
            "BİR BAKIŞTA ASELSAN",
            "Faalİyet ALANLARI",
            "FİNANSAL BİLGİLER",
        ]
        header_mi = False
        for ifade in header_ifadeleri:
            if ifade in satir:
                header_mi = True
                break
        if header_mi:
            continue

        # ADIM 2c: satırı listeye ekle
        temiz_satirlar.append(satir)

    # --- ADIM 3: satırları birleştir, tire bölünmelerini onar (Sorun 2) ---
    metin = ""
    for satir in temiz_satirlar:
        if satir.endswith("-"):
            # tire ile bitiyorsa: tireyi at, boşluk KOYMA (kelime birleşsin)
            metin += satir[:-1]
        else:
            # normal satır: ekle ve sonuna boşluk koy
            metin += satir + " "

    # --- ADIM 4: fazla boşlukları temizle ---
    metin = " ".join(metin.split())

    # --- ADIM 5: çok kısa sayfaları ele (Sorun 3) ---
    if len(metin) < 100:
        return None  # çöp sayfa

    return metin


# ============================================================
# TEST
# ============================================================
if __name__ == "__main__":
    import sys
    sys.path.append("src/ingestion")
    from pdf_okuyucu import pdf_metnini_cikar

    sayfalar = pdf_metnini_cikar("data/raw/aselsan_2023_faaliyet.pdf")

    print("=" * 60)
    print("TEMİZLİK ÖNCESİ (10. sayfa, ilk 500 karakter):")
    print("=" * 60)
    print(sayfalar[10][:500])

    temiz = sayfa_metnini_temizle(sayfalar[10])

    print("\n" + "=" * 60)
    print("TEMİZLİK SONRASI (10. sayfa, ilk 500 karakter):")
    print("=" * 60)
    print(temiz[:500] if temiz else "(çöp sayfa olarak elendi)")