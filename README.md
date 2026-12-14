# Agenda Facultad — Bot de Slack

Bot de Slack desarrollado en Python con **Bolt for Python (`slack_bolt`)** en **Socket Mode** para gestionar entregas y exámenes de la facultad, con persistencia en **SQLite** y recordatorios automáticos por mensaje directo 24 horas antes de cada fecha.

## Funcionalidades

- `/recordatorio <materia> <YYYY-MM-DD> <descripción>`: valida el formato y guarda una nueva entrega en SQLite (soporta materias con espacios, por ejemplo `Base de Datos`).
- `/entregas`: lista tus entregas pendientes ordenadas cronológicamente.
- `/completar <ID>`: marca una entrega como completada y la elimina de tus pendientes.
- **Recordatorios automáticos (APScheduler)**: revisa periódicamente las entregas programadas para el día siguiente y envía un DM al usuario, marcando la entrega como notificada para evitar duplicados.
- **Tests y CI**: suite de pruebas con `pytest` y workflow de GitHub Actions en cada `push`.

## Capturas

### Comandos `/recordatorio` y `/entregas`
![Uso de comandos y mención en Slack](docs/screenshot-commands.png)

### Recordatorio automático por DM (24 h antes)
![Recordatorio automático por DM](docs/screenshot-dm.png)

## Estructura del proyecto

```text
.
├── .github/workflows/ci.yml   # Pipeline de CI con pytest
├── src/
│   ├── app.py                 # Punto de entrada (Bolt + Socket Mode + Scheduler)
│   ├── db/
│   │   └── database.py        # Repositorio SQLite (DeliveryRepository)
│   ├── handlers/
│   │   └── commands.py        # Slash commands (/recordatorio, /entregas)
│   └── utils/
│       ├── parser.py          # Validación y parseo de argumentos
│       └── scheduler.py       # Job de recordatorios con APScheduler
├── tests/
│   ├── test_database.py
│   ├── test_parser.py
│   └── test_scheduler.py
├── .env.example
├── .gitignore
└── requirements.txt
```

## Cómo crear la app en Slack

1. Ingresá a [api.slack.com/apps](https://api.slack.com/apps) y creá una nueva app (**From scratch** / **Pick features**).
2. **Socket Mode**:
   - Activá **Enable Socket Mode**.
   - Generá un **App-Level Token** con el scope `connections:write` (empieza con `xapp-`) → será tu `SLACK_APP_TOKEN`.
3. **OAuth & Permissions**:
   - En **Bot Token Scopes**, agregá:
     - `app_mentions:read`
     - `chat:write`
     - `commands`
     - `im:write`
   - Hacé clic en **Install to Workspace** y copiá el **Bot User OAuth Token** (empieza con `xoxb-`) → será tu `SLACK_BOT_TOKEN`.
4. **Slash Commands**:
   - Creá `/recordatorio` (hint: `<materia> <YYYY-MM-DD> <descripción>`).
   - Creá `/entregas`.
   - Creá `/completar` (hint: `<ID>`).
5. *(Opcional)* **Event Subscriptions**:
   - Activá **Enable Events** y suscribite a `app_mention`.

## Instalación

Requisitos: **Python 3.11+**

```bash
# 1. Clonar el repositorio
git clone <url-de-tu-repo>
cd slack.bot

# 2. Crear y activar entorno virtual
python3 -m venv .venv
source .venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar variables de entorno
cp .env.example .env
# Editá .env y pegá tu SLACK_BOT_TOKEN y SLACK_APP_TOKEN
```

## Cómo correrlo

```bash
python -m src.app
```

## Tests

```bash
pytest -v
```

