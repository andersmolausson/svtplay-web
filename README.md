# SVTPlay-dl Web GUI

Ett webbaserat grafiskt gränssnitt för [svtplay-dl](https://github.com/spaam/svtplay-dl) som gör det enkelt att ladda ner TV-program från svenska streamingsajter.

## Funktioner

- Ladda ner enskilda TV-program
- Webbgränssnitt tillgängligt från alla enheter i nätverket
- Enkel mappväljare för att organisera nedladdningar
- Realtidsvisning av nedladdningsprogress
- Stöd för kvalitetsval (1080p, 720p, 480p)

### Planerade funktioner

- Omslagsbilder för serier/filmer
- Ladda ner hela säsonger
- TV4 Play med premium-stöd
- Schemaläggning av nedladdningar

## Stödda tjänster

- **SVT Play** (svtplay.se)
- **TV4 Play** (tv4play.se) — *kommer i v2*

## Installation

### Docker (rekommenderat)

```bash
docker run -d \
  --name svtplay-web \
  -p 8080:8080 \
  -v /path/to/media:/media/tv \
  andersmolausson/svtplay-web
```

### Docker Compose

```yaml
version: '3.8'
services:
  svtplay-web:
    image: andersmolausson/svtplay-web
    ports:
      - "8080:8080"
    volumes:
      - /path/to/media:/media/tv
    restart: unless-stopped
```

## Användning

1. Öppna `http://<din-server>:8080` i webbläsaren
2. Klistra in URL från SVT Play
3. Välj mapp och kvalitet
4. Klicka "Ladda ner"

## Utveckling

```bash
# Klona
git clone https://github.com/andersmolausson/svtplay-web.git
cd svtplay-web

# Installera dependencies
pip install -r requirements.txt

# Kör lokalt
uvicorn app.main:app --reload --port 8080
```

## Tech stack

- **Backend:** Python, FastAPI
- **Frontend:** HTML, JavaScript
- **Nedladdning:** svtplay-dl
- **Deployment:** Docker

## Licens

MIT

---

*OBS: Detta verktyg är avsett för privat bruk. Respektera upphovsrätt och användarvillkor för respektive tjänst.*
