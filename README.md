# Ifa Binary

**Educational / research structural toolkit** for the 256 Odu of Ifa.

> This is **not** traditional Ifa consultation.
> It does not contain the living ese corpus and does not replace a babalawo or iyanifa.

## What it does

| Feature | Description |
|--------|-------------|
| **Binary encoding** | Every Odu is two 4-bit legs → one 8-bit pattern (0–255) |
| **16 Meji** | Principal Odu with names, marks, and short thematic hints |
| **Random / manual cast** | Build any combination or decode an 8-bit string |
| **Opele simulator** | Eight pods, one throw → full figure |
| **Ikin simulator** | Sixteen nuts; only remainder 1 or 2 is kept; eight kept draws complete the figure |
| **Name + birth moment** | Study map from solar sector, lunar elongation, and name letter-sum → Odu |
| **REST API** | FastAPI backend for the same operations |

### Encoding convention

| Mark | Meaning | Binary |
|------|---------|--------|
| I (single / open) | light | `1` |
| II (double / closed) | dark | `0` |

Right leg (4 bits) then left leg (4 bits). Meji when both legs match.

### How the instruments are modeled

- **Opele** — each of 8 pods is open or closed with equal chance. Right side = right leg (top→bottom), left side = left leg.
- **Ikin** — 16 nuts; a draw leaves a random count in the left hand (stay-rate ≈ 0.14). Only 1 → single mark, 2 → double mark; other counts are set aside.
- **Sky search** — Sun ecliptic longitude splits the year into 16 sectors of 22.5° (right leg). Moon elongation sector + name letter-sum (A=1…Z=26 mod 16) choose the left leg. Time is treated as **UTC**.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
./run.sh
```

Open **http://localhost:8000**

Or:

```bash
cd backend
python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## Project layout

```
ifa-binary/
├── ifa_binary_core.py      # 256 Odu engine
├── instruments.py          # Ikin + opele simulators
├── sky.py                  # Name + birth-moment correspondence
├── ENCODING_STANDARD.md
├── knowledge_schema.json   # Provenance-ready schema for future corpus work
├── requirements.txt
├── run.sh
├── LICENSE
├── backend/
│   └── main.py             # FastAPI app (serves API + frontend)
└── frontend/
    ├── index.html
    └── static/
        ├── app.js
        └── styles.css
```

## API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/info` | Metadata + disclaimer |
| GET | `/api/meji` | 16 principal Odu |
| GET | `/api/cast` | Random cast |
| POST | `/api/cast` | `{ "right": 0-15, "left": 0-15 }` |
| GET | `/api/odu/{0-255}` | Lookup by integer |
| POST | `/api/decode` | `{ "binary": "11111111" }` |
| POST | `/api/opele` | Cast opele |
| POST | `/api/ikin/draw` | One ikin draw |
| POST | `/api/sky` | `{ "name", "date", "time?" }` natal correspondence |

## Ethics

- Structural and computational only.
- No claim of spiritual authority.
- Sky and instrument modules are **study models**, not consecrated practice.
- Future textual material should use the permissioned schema in `knowledge_schema.json`.

## License

MIT — see [LICENSE](LICENSE).

Built as an exploratory hybrid knowledge system prototype (2026).
