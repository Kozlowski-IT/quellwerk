# Quellwerk

**Semantische Dokumentensuche mit Quellenangabe, selbst gehostet.** Frag deinen Dokumentenbestand in natürlicher Sprache („Wie viele Urlaubstage habe ich?") und bekomme die relevanten Passagen mit Dokument, Abschnitt und Relevanz-Score. Optional ergänzt ein LLM eine generierte Antwort über den Quellen (RAG), per Konfiguration zuschaltbar.

> **Live-Demo: [quellwerk.kozlowski-it.de](https://quellwerk.kozlowski-it.de)** mit einem fiktiven Firmen-Korpus.
> Ein Open-Source-Projekt von [Kozlowski IT](https://kozlowski-it.de).

## Warum

Firmenwissen steckt in Handbüchern, Richtlinien und Anleitungen, aber niemand findet es. Quellwerk beantwortet Fragen **mit Beleg statt mit Halluzination**: Die semantische Suche läuft komplett lokal (keine Cloud, keine Datenabgabe), und wenn ein LLM zugeschaltet ist, darf es nur aus den gefundenen Quellen antworten und muss sie zitieren.

## Architektur

Python-Backend in Domain-Driven-Design-Schichtung, drei Bounded Contexts:

```
backend/quellwerk/
├── ingestion/   Dokumente → Abschnitts-Chunks → Embeddings → Store
├── search/      Frage → Embedding → Cosine-Top-K → Treffer mit Score
├── answer/      optionaler LLM-Schritt (Port; Default: aus = 0 € Betrieb)
├── api/         FastAPI-Adapter (REST + Rate-Limit)
└── shared/      Konfiguration
```

- `domain/`-Schichten sind framework-frei (kein FastAPI/SQLite/Torch-Import) — Geschäftslogik bleibt testbar und austauschbar.
- Embeddings: [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small), lokal auf CPU. Vektorsuche: NumPy über SQLite — bewusst ohne zusätzlichen Vektor-Datenbank-Dienst (für Korpora bis in die Zehntausende Chunks völlig ausreichend).
- Frontend: Vite + TypeScript ohne Framework, selbst gehostete Fonts, keine Cookies/Tracker.

## Selbst hosten

```bash
git clone https://github.com/Kozlowski-IT/quellwerk && cd quellwerk
# Eigene Dokumente: Markdown-Dateien nach backend/data/corpus/ legen
docker compose up -d --build     # baut Index beim ersten Start automatisch
# → http://localhost:8812
```

Ohne Docker (Entwicklung):

```bash
cd backend && python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m quellwerk.api.main          # Index aufbauen
.venv/bin/uvicorn quellwerk.api.main:app --port 8810
cd ../frontend && npm install && npm run dev    # http://localhost:5173
```

## LLM-Antworten aktivieren (optional)

```bash
export QUELLWERK_ANTHROPIC_KEY=sk-ant-...
export QUELLWERK_DAILY_ANSWER_BUDGET=200   # hartes Tageslimit, danach Quellen-Modus
```

Ohne Schlüssel läuft Quellwerk im **Quellen-Modus**: gleiche Suche, gleiche UI, null laufende Kosten. Mit Schlüssel erscheint über den Treffern eine kurze, strikt quellengebundene Antwort mit Zitat-Verweisen.

## Qualität

```bash
cd backend && .venv/bin/ruff check quellwerk tests && .venv/bin/pytest
cd frontend && npm run build   # enthält tsc --noEmit
```

## Lizenz

MIT — siehe [LICENSE](LICENSE).
