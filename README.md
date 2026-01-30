# flight-journey-search

Servicio HTTP para buscar **journeys** (itinerarios) a partir de eventos de vuelo, según el enunciado del “Python Test”.

## Requisitos

- Python 3.11+

## Instalación

Crear un entorno virtual e instalar dependencias:

```bash
cd "/Users/jorge/Documents/python_test/flight-journey-search"
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -r requirements.txt -r requirements-dev.txt
```

## Configuración

La API consume una “Flight Events API” que expone `GET /flight-events`.

Variables de entorno:

- `EVENTS_API_BASE_URL` (default: `http://localhost:8001`)
- `PORT` (default: `82`)
- `HOST` (default: `0.0.0.0`)

## Ejecutar el servicio

```bash
export EVENTS_API_BASE_URL="http://localhost:8001"
.venv/bin/python main.py
```

Luego:

- URL (por defecto): `http://localhost:82`
- Endpoint: `GET /journeys/search?date=YYYY-MM-DD&from=BUE&to=MAD`

## Ejecutar tests

```bash
pytest -q
```

## CLI: matriz de conexiones

Genera una matriz de conexiones por fecha (origen->destino alcanzable con 1 o 2 tramos):

```bash
.venv/bin/python -m app.utilities.generate_matrix --start 2024-09-01 --end 2024-09-30 --output connections.json
```