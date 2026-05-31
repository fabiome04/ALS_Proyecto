# TutorTrack

Aplicación web para profesores particulares que necesitan organizar sus alumnos, las materias que imparten y el seguimiento del progreso de cada alumno a lo largo del tiempo.

## Ejecución

### Primera vez

```bash
docker compose up -d
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
py -m flask run
```

redis se levanta automaticamente con docker compose up -d, en lugar de redis-server

### Siguientes veces

```bash
docker compose up -d
source .venv/Scripts/activate
py -m flask run
```

La aplicación estará disponible en `http://localhost:5000`.
