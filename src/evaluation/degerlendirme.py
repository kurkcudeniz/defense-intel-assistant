import sys
sys.path.append("src/retrieval")

from gercek_arama import cevap_uret, hybrid_ara, metinler, metadata

from langchain_anthropic import ChatAnthropic
from ragas import evaluate
from ragas.metrics import Faithfulness, ResponseRelevancy
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from langchain_huggingface import HuggingFaceEmbeddings
from datasets import Dataset


# ============================================================
# JUDGE — değerlendirmeyi yapacak Claude + embedding
# ============================================================
judge_llm = LangchainLLMWrapper(
    ChatAnthropic(model="claude-sonnet-4-6", temperature=0)
)
judge_embeddings = LangchainEmbeddingsWrapper(
    HuggingFaceEmbeddings(model_name="paraphrase-multilingual-MiniLM-L12-v2")
)


# ============================================================
# TEST SETİ — soru + doğru cevap (ground truth)
# ============================================================
test_sorulari = [
    {
        "soru": "ASELSAN'ın Azerbaycan'daki iştiraki hangisidir ve ASELSAN'ın payı nedir?",
        "dogru_cevap": "ASELSAN Bakü Şirketi'dir ve ASELSAN'ın payı %100'dür.",
    },
    {
        "soru": "ASELSAN Ukraine LLC ne zaman ve hangi amaçla kuruldu?",
        "dogru_cevap": "2020 yılında, Ukrayna'da pazarlama ve iş geliştirme faaliyetlerini yürütmek amacıyla kuruldu.",
    },
    {
        "soru": "ASELSAN hangi tankın modernizasyonu için yurt dışı satış sözleşmesi imzaladı?",
        "dogru_cevap": "Leopard 2A4 tankının modernizasyonu için yurt dışı satış sözleşmesi imzaladı.",
    },
    {
        "soru": "ASELSAN'ın en büyük ortağı kimdir ve payı ne kadardır?",
        "dogru_cevap": "Türk Silahlı Kuvvetlerini Güçlendirme Vakfı'dır ve %74,20 paya sahiptir.",
    },
    {
        "soru": "ASELSAN'ın Roketsan'daki pay oranı nedir?",
        "dogru_cevap": "ASELSAN'ın Roketsan'daki payı yaklaşık %14,9'dur.",
    },
    {
        "soru": "ASELSAN Konya Silah Sistemleri A.Ş.'de ASELSAN'ın payı nedir?",
        "dogru_cevap": "ASELSAN'ın payı %51'dir.",
    },
]


# ============================================================
# HER SORU İÇİN RAG'İ ÇALIŞTIR, VERİLERİ TOPLA
# ============================================================
sorular = []
cevaplar = []
baglamlar = []
dogru_cevaplar = []

for test in test_sorulari:
    soru = test["soru"]
    print(f"İşleniyor: {soru[:50]}...")

    # RAG'i çalıştır: cevap üret
    cevap = cevap_uret(soru, kac_tane=5)

    # Bağlamı topla (getirilen chunk'lar)
    sonuclar = hybrid_ara(soru, kac_tane=5)
    baglam_listesi = [metinler[indeks] for indeks, puan in sonuclar]

    sorular.append(soru)
    cevaplar.append(cevap)
    baglamlar.append(baglam_listesi)
    dogru_cevaplar.append(test["dogru_cevap"])


# ============================================================
# RAGAS FORMATINA ÇEVİR VE DEĞERLENDİR
# ============================================================
veri = Dataset.from_dict({
    "question": sorular,
    "answer": cevaplar,
    "contexts": baglamlar,
    "ground_truth": dogru_cevaplar,
})

print("\nDeğerlendirme başlıyor (Claude judge)...\n")

sonuc = evaluate(
    veri,
    metrics=[Faithfulness(), ResponseRelevancy()],
    llm=judge_llm,
    embeddings=judge_embeddings,
)

print("\n" + "=" * 50)
print("RAGAS SONUÇLARI — Gerçek ASELSAN RAG'i")
print("=" * 50)
print("\n" + "=" * 50)
print("RAGAS SONUÇLARI — Gerçek ASELSAN RAG'i")
print("=" * 50)
print(sonuc)

# Soru bazında detay — hangi soru iyi, hangisi kötü?
print("\n--- Soru Bazında Detay ---")
df = sonuc.to_pandas()
for i in range(len(df)):
    print(f"\nSoru {i+1}: {df.iloc[i]['user_input'][:55]}...")
    print(f"  faithfulness: {df.iloc[i]['faithfulness']:.2f}")
    print(f"  answer_relevancy: {df.iloc[i]['answer_relevancy']:.2f}")
    print(f"  RAG cevabı: {df.iloc[i]['response'][:120]}...")