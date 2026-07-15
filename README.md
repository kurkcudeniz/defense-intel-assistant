# Defense Intel Assistant

**A production-oriented Turkish RAG system for querying complex, real-world documents — built and evaluated on public defense-industry annual reports, and designed to generalize to any domain (finance, legal, healthcare).**

> Ask natural-language questions over a 284-page corporate annual report and get grounded, source-cited answers. Every answer points back to the page it came from, and the system says "not found" instead of hallucinating when the information isn't there.

---

## Why this project

Most public RAG demos run on clean, toy datasets. Real enterprise documents are messy: multi-column layouts, repeating headers, hyphenated line breaks, tables, and numbers split across lines. This project was built specifically to handle that messiness end-to-end, using a genuinely hard document — a public defense-industry annual report — as the test case.

The defense focus reflects domain expertise, but the pipeline is **domain-agnostic**: the same ingestion, hybrid retrieval, and evaluation stack applies directly to financial filings, legal contracts, or healthcare documentation.

---

## What it does

- **Ingests** a real 284-page PDF into 2,202 clean, metadata-tagged chunks
- **Retrieves** relevant passages using a hybrid of custom BM25 + multilingual embeddings, fused with Reciprocal Rank Fusion (RRF)
- **Generates** grounded answers with Claude, always citing the source page and refusing to answer when the context lacks the information
- **Evaluates** answer quality quantitatively with RAGAS (faithfulness + answer relevancy), enabling data-driven iteration

---

## Architecture

```
                    ┌─────────────────────────────────────────┐
                    │              INGESTION                   │
   PDF (284 pages)  │  PyMuPDF (column-aware block extraction) │
        ──────────► │  → header / hyphenation cleaning         │
                    │  → sentence-aware chunking (overlap)     │
                    │  → JSON with page metadata               │
                    └────────────────────┬────────────────────┘
                                         │  2,202 chunks
                                         ▼
                    ┌─────────────────────────────────────────┐
                    │              RETRIEVAL                    │
     User query     │  Custom BM25 (keyword)  ─┐               │
        ──────────► │                          ├─► RRF fusion  │
                    │  Embeddings (semantic)  ─┘               │
                    └────────────────────┬────────────────────┘
                                         │  top-k chunks
                                         ▼
                    ┌─────────────────────────────────────────┐
                    │              GENERATION                  │
                    │  Claude (grounded, source-cited answer)  │
                    │  → refuses when context is insufficient  │
                    └────────────────────┬────────────────────┘
                                         │
                                         ▼
                    ┌─────────────────────────────────────────┐
                    │              EVALUATION                  │
                    │  RAGAS: faithfulness + answer relevancy  │
                    └─────────────────────────────────────────┘
```

---

## Evaluation results

The system is evaluated with [RAGAS](https://docs.ragas.io/) using Claude as the judge LLM and a hand-built, source-verified test set (every ground-truth answer was confirmed against the original PDF).

A per-question analysis revealed the bottleneck was **retrieval, not generation** — the generator correctly refused to answer when the right chunks weren't retrieved, rather than hallucinating. Increasing retrieved chunks from k=3 to k=5 brought the correct passages into context:

| Metric            | k = 3  | k = 5  | Change      |
|-------------------|--------|--------|-------------|
| Faithfulness      | 0.54   | **0.71** | **+31%**  |
| Answer Relevancy  | 0.46   | **0.57** | +24%      |

The remaining weak spots are number-dense, multi-column table pages (e.g. shareholding tables), which are candidates for the reranking and contextual-retrieval improvements listed below.

**This measure → diagnose → fix → re-measure loop is the core of the project.** The goal was never a single high score, but a system whose quality can be observed and improved with evidence.

---

## Key engineering decisions

**Custom BM25, then hybrid.** BM25 was implemented from scratch (term saturation `k1`, length normalization `b`) to understand keyword ranking mechanics, then combined with semantic embeddings. Neither alone is enough: keyword search misses paraphrases, semantic search misses exact terms (product codes, company names).

**RRF over score-blending.** BM25 and embedding scores live on different scales and can't be added directly. Reciprocal Rank Fusion combines *ranks* instead of scores — each document scores `1/(k+rank)` per list, so passages ranked highly by both methods rise to the top.

**Column detection: custom algorithm → PyMuPDF.** A custom column-detection algorithm (x-coordinate gap histogram) was written first to understand the problem, but a single threshold didn't generalize across 2-column and 4-column layouts. Production switched to PyMuPDF's block-based extraction — a deliberate "understand it, then use the battle-tested tool" decision.

**Precomputed embeddings.** All 2,202 chunks are embedded once at startup (~22s), so queries run in seconds instead of re-embedding the corpus each time.

**Honest generation.** The prompt instructs the model to use only the retrieved context and to explicitly say when information is absent — measurably reducing hallucination (reflected in faithfulness scores).

---

## Tech stack

- **Python** · **PyMuPDF** (PDF extraction) · **sentence-transformers** (`paraphrase-multilingual-MiniLM-L12-v2`)
- **Custom BM25 + RRF** (no black-box retrieval library)
- **Anthropic Claude** (generation + evaluation judge)
- **RAGAS** (evaluation) · **Qdrant**, **FastAPI** (planned, see roadmap)

---

## Project structure

```
defense-intel-assistant/
├── src/
│   ├── ingestion/      # PDF → clean, chunked, metadata-tagged JSON
│   ├── retrieval/      # BM25 + embeddings + RRF hybrid search
│   ├── evaluation/     # RAGAS evaluation pipeline
│   └── api/            # FastAPI service (planned)
├── data/
│   ├── raw/            # source PDFs (gitignored)
│   └── processed/      # chunked JSON (gitignored)
└── tests/
```

---

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Add your Anthropic API key
echo "ANTHROPIC_API_KEY=your_key_here" > .env

# 3. Place a source PDF in data/raw/ and run the pipeline
python src/ingestion/pipeline.py

# 4. Ask a question
python src/retrieval/gercek_arama.py

# 5. Run evaluation
python src/evaluation/degerlendirme.py
```

---

## Roadmap

- [ ] **Reranking** — cross-encoder reranker to fix number-dense table retrieval
- [ ] **Contextual retrieval** — prepend LLM-generated context to each chunk (Anthropic's technique)
- [ ] **Metadata filtering** — Qdrant vector DB with company/year/source-type filters
- [ ] **Guardrails** — input (off-topic, injection) and output (citation enforcement) checks
- [ ] **Agentic layer** — query decomposition and self-correction for multi-hop questions
- [ ] **Production API** — FastAPI service + Docker Compose + live demo

---

## Note on data

This project uses a publicly available corporate annual report solely as a realistic test document for the RAG pipeline. It is an independent technical project and is not affiliated with or endorsed by any company.

---

<details>
<summary><b>🇹🇷 Türkçe Özet</b></summary>

<br>

## Savunma İstihbarat Asistanı

**Karmaşık, gerçek-dünya belgelerini sorgulamak için üretim odaklı bir Türkçe RAG sistemi — kamuya açık savunma sanayii faaliyet raporları üzerinde kurulup değerlendirildi, her sektöre (finans, hukuk, sağlık) uygulanabilir olacak şekilde tasarlandı.**

### Ne yapıyor?

284 sayfalık gerçek bir kurumsal faaliyet raporu hakkında doğal dilde soru sorup, kaynak-gösteren, belgeye sadık cevaplar alabilirsiniz. Her cevap hangi sayfadan geldiğini belirtir; bilgi belgede yoksa uydurmak yerine "bulunamadı" der.

### Neden bu proje?

Çoğu RAG demosu tertemiz, oyuncak verilerle çalışır. Gerçek kurumsal belgeler ise dağınıktır: çok sütunlu düzenler, tekrarlayan başlıklar, satır sonu bölünmeleri, tablolar. Bu proje tam da bu dağınıklıkla başa çıkmak için, gerçekten zor bir belge (savunma sanayii faaliyet raporu) üzerinde kuruldu. Savunma odağı alan uzmanlığını yansıtır, ama sistem **domain-agnostic** — aynı yapı finansal raporlara, hukuki sözleşmelere de uygulanır.

### Mimari

```
PDF (284 sayfa)
   → İNGESTION: PyMuPDF (sütun-farkında) → temizlik → chunk'lama → metadata'lı JSON (2.202 chunk)
   → RETRIEVAL: BM25 (kelime) + Embedding (anlam) → RRF ile birleştirme
   → GENERATION: Claude (kaynak-gösteren, sadık cevap; bilgi yoksa reddeder)
   → EVALUATION: RAGAS (faithfulness + answer relevancy)
```

### Değerlendirme sonuçları

Sistem RAGAS ile, Claude judge kullanılarak, kaynaktan doğrulanmış bir test seti üzerinde ölçüldü. Soru-bazında analiz, darboğazın **generation değil retrieval** olduğunu gösterdi — generator doğru chunk gelmeyince uydurmak yerine "bulunamadı" diyordu. Getirilen chunk sayısı k=3'ten k=5'e çıkarılınca:

| Metrik            | k = 3  | k = 5  | Değişim   |
|-------------------|--------|--------|-----------|
| Faithfulness      | 0.54   | **0.71** | **+%31** |
| Answer Relevancy  | 0.46   | **0.57** | +%24     |

Bu **ölç → teşhis et → düzelt → tekrar ölç** döngüsü projenin kalbidir. Amaç tek bir yüksek skor değil, kalitesi kanıtla gözlemlenip iyileştirilebilen bir sistemdi.

### Temel mühendislik kararları

- **Sıfırdan BM25, sonra hybrid:** BM25 kütüphanesiz yazıldı (term saturation, length normalization mantığını öğrenmek için), sonra semantic embedding ile birleştirildi.
- **Skor yerine RRF:** BM25 ve embedding skorları farklı ölçekte, doğrudan toplanamaz. RRF *sıraları* birleştirir — iki yöntemin de üstte tuttuğu chunk kazanır.
- **Sütun tespiti: kendi algoritmam → PyMuPDF:** Önce x-koordinatı histogramıyla kendi sütun tespitimi yazdım (mantığı anlamak için), sonra production için test edilmiş PyMuPDF'e geçtim.

Bu proje, kamuya açık bir faaliyet raporunu yalnızca gerçekçi bir test belgesi olarak kullanan, bağımsız bir teknik çalışmadır.

</details>
