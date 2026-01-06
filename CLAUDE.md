# SVTPlay-dl Web GUI

## Vad är detta?
Web GUI för svtplay-dl - ett verktyg för att ladda ner videos från SVT Play och TV4 Play.

## Tech stack
- **Backend:** FastAPI (Python)
- **Frontend:** Vanilla HTML + JavaScript
- **Nedladdning:** svtplay-dl (körs som subprocess)
- **Deployment:** Docker

## Arkitektur

```
app/
├── main.py              # FastAPI entrypoint
├── api/
│   ├── routes.py        # REST API endpoints
│   └── websocket.py     # WebSocket för progress
├── services/
│   ├── downloader.py    # svtplay-dl wrapper
│   └── metadata.py      # Hämta omslagsbilder
└── static/
    ├── index.html
    ├── app.js
    └── style.css
```

## API-design

```
GET  /api/status              # Hälsokontroll
GET  /api/folders             # Lista mappar
GET  /api/folders/{path}      # Lista undermappar
POST /api/download            # Starta nedladdning
GET  /api/downloads           # Lista nedladdningar
WS   /api/ws/progress         # WebSocket för realtid
```

## Konventioner
- Python: snake_case för funktioner/variabler
- API: RESTful, JSON responses
- Frontend: Minimal dependencies, vanilla JS

## Nuvarande fokus
MVP: Ladda ner enskilt program från SVT Play med mappväljare och progress.

## Viktigt
- svtplay-dl körs som subprocess, output parsas för progress
- Filer sparas till monterad volym (/media/tv)
- TV4-tokens hanteras via miljövariabler, aldrig i kod
