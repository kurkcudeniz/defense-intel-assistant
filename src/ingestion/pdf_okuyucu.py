import pdfplumber


# ============================================================
# PDF'TEN METİN ÇIKAR
#   alır:  PDF dosya yolu
#   verir: her sayfanın metnini içeren liste
# ============================================================
def pdf_metnini_cikar(pdf_yolu):
    sayfa_metinleri = []

    with pdfplumber.open(pdf_yolu) as pdf:
        toplam_sayfa = len(pdf.pages)
        print(f"Toplam sayfa: {toplam_sayfa}")

        for sayfa_no, sayfa in enumerate(pdf.pages):
            metin = sayfa.extract_text()
            if metin:  # boş sayfa değilse
                sayfa_metinleri.append(metin)

    return sayfa_metinleri


# ============================================================
# TEST — ilk birkaç sayfayı incele
# ============================================================
if __name__ == "__main__":
    pdf_yolu = "data/raw/aselsan_2023_faaliyet.pdf"
    sayfalar = pdf_metnini_cikar(pdf_yolu)

    print(f"\nMetin çıkarılan sayfa sayısı: {len(sayfalar)}")
    print("\n" + "=" * 60)
    print("İLK SAYFANIN HAM METNİ (ilk 1000 karakter):")
    print("=" * 60)
    print(sayfalar[0][:1000])
    print("\n" + "=" * 60)
    print("ORTALARDAN BİR SAYFA (10. sayfa, ilk 800 karakter):")
    print("=" * 60)
    if len(sayfalar) > 10:
        print(sayfalar[10][:800])
#========================================================================================================================


# ============================================================
# SÜTUN-FARKINDA METİN ÇIKARMA
#   Sayfayı ortadan ikiye böler, önce sol sonra sağ sütunu okur
#   alır:  bir pdfplumber sayfası
#   verir: sütun sırasına göre düzenlenmiş metin
# ============================================================
def sayfayi_sutunlu_oku(sayfa):
    # ADIM 1: sayfanın genişliğini al, ortasını bul
    sayfa_genisligi = sayfa.width
    orta_nokta = sayfa_genisligi / 2

    # ADIM 2: tüm kelimeleri konumlarıyla al
    kelimeler = sayfa.extract_words()

    # ADIM 3: kelimeleri sol/sağ sütuna ayır
    sol_kelimeler = []
    sag_kelimeler = []
    for kelime in kelimeler:
        # kelimenin sol kenarı (x0) ortadan solda mı sağda mı?
        if kelime["x0"] < orta_nokta:
            sol_kelimeler.append(kelime)
        else:
            sag_kelimeler.append(kelime)

    # ADIM 4: her sütunu yukarıdan aşağı sırala (top = üstten uzaklık)
    sol_kelimeler.sort(key=lambda k: k["top"])
    sag_kelimeler.sort(key=lambda k: k["top"])

    # ADIM 5: kelimeleri metne çevir (önce sol sütun, sonra sağ)
    sol_metin = " ".join([k["text"] for k in sol_kelimeler])
    sag_metin = " ".join([k["text"] for k in sag_kelimeler])

    # Sol sütun bitince sağ sütun başlasın
    return sol_metin + "\n" + sag_metin


# ============================================================
# TEST — sütunlu okuma vs normal okuma
# ============================================================
if __name__ == "__main__":
    import pdfplumber

    with pdfplumber.open("data/raw/aselsan_2023_faaliyet.pdf") as pdf:
        sayfa = pdf.pages[10]  # o sütunlu değerler sayfası

        print("=" * 60)
        print("NORMAL OKUMA (soldan sağa, karışık):")
        print("=" * 60)
        print(sayfa.extract_text()[:500])

        print("\n" + "=" * 60)
        print("SÜTUNLU OKUMA (sol sütun → sağ sütun):")
        print("=" * 60)
        print(sayfayi_sutunlu_oku(sayfa)[:500])

# ============================================================
# SÜTUN SINIRLARINI TESPİT ET
#   Sayfadaki kelimelerin x konumlarına bakar,
#   boş dikey şeritleri (sütun aralarını) bulur.
#   alır:  bir pdfplumber sayfası
#   verir: sütun sınırlarının x değerleri listesi
# ============================================================


def sutun_sinirlarini_bul(sayfa, serit_genisligi=5, min_bosluk=15):
    kelimeler = sayfa.extract_words()
    if not kelimeler:
        return []

    # ADIM 0: metnin gerçek sol ve sağ sınırını bul (kenar marjinini dışla)
    en_sol = min(k["x0"] for k in kelimeler)
    en_sag = max(k["x1"] for k in kelimeler)

    serit_sayisi = int(sayfa.width / serit_genisligi) + 1
    dolu_mu = [False] * serit_sayisi

    # Header'ı atlamak için: sayfanın en üstündeki kelimeleri bul
    en_ust = min(k["top"] for k in kelimeler)
    header_siniri = en_ust + 40  # en üstteki 40 piksel = header bölgesi

    for kelime in kelimeler:
        # Header bölgesindeki kelimeleri sütun tespitine KATMA
        if kelime["top"] < header_siniri:
            continue
        bas_serit = int(kelime["x0"] / serit_genisligi)
        bit_serit = int(kelime["x1"] / serit_genisligi)
        for s in range(bas_serit, bit_serit + 1):
            if 0 <= s < serit_sayisi:
                dolu_mu[s] = True

    # ADIM 2: SADECE metin alanı içindeki boşlukları ara
    sol_serit = int(en_sol / serit_genisligi)
    sag_serit = int(en_sag / serit_genisligi)

    sinirlar = []
    bos_baslangic = None
    for i in range(sol_serit, sag_serit + 1):   # sadece metin alanı içinde tara
        if not dolu_mu[i]:
            if bos_baslangic is None:
                bos_baslangic = i
        else:
            if bos_baslangic is not None:
                bosluk_uzunlugu = (i - bos_baslangic) * serit_genisligi
                if bosluk_uzunlugu >= min_bosluk:
                    orta = (bos_baslangic + i) / 2 * serit_genisligi
                    sinirlar.append(orta)
                bos_baslangic = None
    
    # GEÇİCİ DEBUG — doluluk haritasını göster
    harita = ""
    for i in range(sol_serit, sag_serit + 1):
        harita += "█" if dolu_mu[i] else "."
    print(f"  Doluluk haritası: {harita}")
    print(f"  Metin alanı: x={en_sol:.0f} - {en_sag:.0f}")

    return sinirlar


# ============================================================
# TEST — farklı sayfalarda kaç sütun buluyor?
# ============================================================
if __name__ == "__main__":
    import pdfplumber

    with pdfplumber.open("data/raw/aselsan_2023_faaliyet.pdf") as pdf:
        for sayfa_no in [10, 12, 50]:  # değerler, iştirakler, içerik sayfası
            sayfa = pdf.pages[sayfa_no]
            sinirlar = sutun_sinirlarini_bul(sayfa)
            sutun_sayisi = len(sinirlar) + 1
            print(f"Sayfa {sayfa_no}: {sutun_sayisi} sütun tespit edildi")
            print(f"  Sınır x konumları: {[round(s) for s in sinirlar]}")