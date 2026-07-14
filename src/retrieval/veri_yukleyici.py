import json


# ============================================================
# CHUNK YÜKLEME — işlenmiş JSON'dan chunk'ları okur
#   alır:  JSON dosya yolu
#   verir: (metinler listesi, metadata listesi)
# ============================================================
def chunklari_yukle(json_yolu):
    with open(json_yolu, "r", encoding="utf-8") as f:
        chunklar = json.load(f)

    # Metinleri ve metadata'yı ayır
    metinler = [chunk["metin"] for chunk in chunklar]
    metadata = [{"kaynak": chunk["kaynak"], "sayfa": chunk["sayfa"]} for chunk in chunklar]

    return metinler, metadata


# ============================================================
# TEST
# ============================================================
if __name__ == "__main__":
    metinler, metadata = chunklari_yukle("data/processed/aselsan_2023_chunks.json")

    print(f"Yüklenen chunk sayısı: {len(metinler)}")
    print(f"\nİlk chunk metni: {metinler[0][:150]}...")
    print(f"İlk chunk metadata: {metadata[0]}")
    print(f"\nSon chunk metadata: {metadata[-1]}")