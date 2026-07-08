import fitz  # PyMuPDF


# ============================================================
# PyMuPDF ile SÜTUN-FARKINDA METİN ÇIKARMA
#   PyMuPDF'in "blocks" özelliği metni mantıksal bloklar
#   halinde verir — sütunları otomatik ayırır.
#   alır:  PDF dosya yolu
#   verir: her sayfanın düzgün sıralı metnini içeren liste
# ============================================================
def pdf_metnini_cikar_v2(pdf_yolu):
    belge = fitz.open(pdf_yolu)
    sayfa_metinleri = []

    for sayfa in belge:
        # "blocks" modu: metni mantıksal bloklar halinde verir
        # Her blok: (x0, y0, x1, y1, metin, blok_no, tip)
        bloklar = sayfa.get_text("blocks")

        # Blokları önce sütuna (x), sonra satıra (y) göre sırala
        # Bu, "önce sol sütunu yukarıdan aşağı, sonra sağ sütun" sağlar
        bloklar.sort(key=lambda b: (b[0], b[1]))

        # Blokların metinlerini birleştir
        sayfa_metni = ""
        for blok in bloklar:
            metin = blok[4]  # bloğun metni 5. eleman (indeks 4)
            sayfa_metni += metin + "\n"

        sayfa_metinleri.append(sayfa_metni)

    belge.close()
    return sayfa_metinleri


# ============================================================
# TEST
# ============================================================
if __name__ == "__main__":
    sayfalar = pdf_metnini_cikar_v2("data/raw/aselsan_2023_faaliyet.pdf")

    print(f"Toplam sayfa: {len(sayfalar)}")

    for sayfa_no in [10, 12, 50]:
        print("\n" + "=" * 60)
        print(f"SAYFA {sayfa_no} (PyMuPDF ile, ilk 600 karakter):")
        print("=" * 60)
        print(sayfalar[sayfa_no][:600])