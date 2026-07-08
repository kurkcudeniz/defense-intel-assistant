import json
from pdf_okuyucu_v2 import pdf_metnini_cikar_v2
from temizleyici import sayfa_metnini_temizle
from chunklayici import metni_chunkla


# ============================================================
# TAM PIPELINE — PDF'i işlenmiş chunk'lara dönüştürür
#   alır:  PDF yolu, kaynak adı
#   verir: chunk sözlüklerinin listesi
# ============================================================
def pdfi_isle(pdf_yolu, kaynak_adi):
    # ADIM 1: PDF'ten sütunlu metin çıkar (PyMuPDF)
    print(f"1. PDF okunuyor: {pdf_yolu}")
    sayfalar = pdf_metnini_cikar_v2(pdf_yolu)
    print(f"   {len(sayfalar)} sayfa okundu")

    tum_chunklar = []

    # ADIM 2: her sayfayı temizle ve chunk'la
    print("2. Sayfalar temizleniyor ve chunk'lanıyor...")
    for sayfa_no, ham_metin in enumerate(sayfalar):
        # Temizle
        temiz = sayfa_metnini_temizle(ham_metin)
        if temiz is None:  # çöp sayfa (kapak vs)
            continue

        # Chunk'la
        chunklar = metni_chunkla(temiz, hedef_boyut=500, ortusme=100)

        # Her chunk'ı metadata ile sakla
        for chunk_metni in chunklar:
            tum_chunklar.append({
                "metin": chunk_metni,
                "kaynak": kaynak_adi,
                "sayfa": sayfa_no,
            })

    print(f"   Toplam {len(tum_chunklar)} chunk üretildi")
    return tum_chunklar


# ============================================================
# KAYDETME — chunk'ları JSON dosyasına yaz
# ============================================================
def chunklari_kaydet(chunklar, cikti_yolu):
    with open(cikti_yolu, "w", encoding="utf-8") as f:
        json.dump(chunklar, f, ensure_ascii=False, indent=2)
    print(f"3. Kaydedildi: {cikti_yolu}")


# ============================================================
# ANA ÇALIŞTIRMA
# ============================================================
if __name__ == "__main__":
    chunklar = pdfi_isle(
        pdf_yolu="data/raw/aselsan_2023_faaliyet.pdf",
        kaynak_adi="ASELSAN 2023 Faaliyet Raporu",
    )

    chunklari_kaydet(chunklar, "data/processed/aselsan_2023_chunks.json")

    # İlk birkaç chunk'ı göster
    print("\n--- İlk 2 chunk örneği ---")
    for chunk in chunklar[:2]:
        print(f"\n[Sayfa {chunk['sayfa']}] {chunk['metin'][:200]}...")