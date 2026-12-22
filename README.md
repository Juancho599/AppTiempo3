# AppTiempo 3

Aplicación web desarrollada en **Python + Flask** que consulta el clima actual de cualquier ciudad del mundo mediante la API de **OpenWeatherMap**. Incluye contenedorización con **Docker/Podman** y un pipeline de **CI/CD con Jenkins** que despliega automáticamente en un servidor **RHEL** como servicio **systemd**.

## Capturas

<img width="1140" height="512" alt="FrontMain" src="https://github.com/user-attachments/assets/5a036aed-24b5-4c1e-802a-c88f2b70f536" />
<img width="929" height="341" alt="NombreDeCiudad" src="https://github.com/user-attachments/assets/899557c5-7b8e-475f-8f59-ed1be15cfba1" />
<img width="926" height="412" alt="DatosClima" src="https://github.com/user-attachments/assets/66bca90c-e142-4168-84cc-7a54d49fb071" />

## Funcionalidades

- Búsqueda del clima por ciudad.
- Muestra temperatura (°C), humedad, viento y descripción del cielo.
- Interfaz web sencilla con Flask + plantillas Jinja2.
- Endpoint `/health` para monitoreo y validación de despliegues.
- Imagen de contenedor lista para producción (gunicorn, usuario no root).
- Pipeline CI/CD: lint, tests, build de imagen, despliegue y rollback automático.

## Tecnologías

| Área | Herramientas |
|---|---|
| Lenguaje y framework | Python 3, Flask, Jinja2 |
| API externa | OpenWeatherMap |
| Servidor de aplicación | gunicorn |
| Contenedores | Docker / Podman |
| Calidad | pytest, flake8 |
| CI/CD | Jenkins (Pipeline declarativo) |
| Despliegue | RHEL, systemd, firewalld |

## Estructura del proyecto

```
AppTiempo3/
├── MainTiempo.py          # App Flask (rutas / y /health)
├── weather_client.py      # Cliente de la API de OpenWeatherMap
├── services.py            # Transforma la respuesta de la API
├── app.py                 # Handler opcional para AWS Lambda
├── templates/index.html   # Interfaz web
├── tests/                 # Tests unitarios (pytest)
├── Dockerfile
├── Jenkinsfile            # Pipeline CI/CD
├── deploy/
│   ├── setup-rhel.sh          # Preparación única del servidor RHEL
│   ├── deploy-app-tiempo.sh   # Deploy + validación + rollback
│   └── app-tiempo.service     # Unidad systemd
├── requirements.txt
└── requirements-dev.txt
```

## Requisitos

- Python 3.10 o superior (la imagen Docker usa 3.12)
- Una API key gratuita de OpenWeatherMap: <https://openweathermap.org/appid>
  (las claves nuevas pueden tardar un rato en activarse)
- Opcional: Docker o Podman

## Ejecución local

```bash
git clone https://github.com/Juancho599/AppTiempo3.git
cd AppTiempo3

python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

pip install -r requirements.txt
```

Creá un archivo `.env` en la raíz del proyecto (ya está en `.gitignore`, **nunca lo subas a Git**):

```
API_KEY=TU_API_KEY_DE_OPENWEATHER
```

Ejecutá la aplicación:

```bash
python MainTiempo.py
```

Abrí <http://127.0.0.1:5000>.

## Ejecución con Docker

```bash
docker build -t app-tiempo .
docker run -d -p 5000:5000 -e API_KEY=TU_API_KEY_DE_OPENWEATHER app-tiempo
```

Abrí <http://localhost:5000>. Con Podman los comandos son los mismos, cambiando `docker` por `podman`.

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Formulario de búsqueda |
| POST | `/` | Consulta el clima de la ciudad enviada en el formulario |
| GET | `/health` | Estado de la aplicación: `{"status": "ok"}` |

## Tests y calidad de código

```bash
pip install -r requirements-dev.txt
pytest
flake8 .
```

Los tests simulan la API de OpenWeatherMap, por lo que no necesitan red ni API key.

## CI/CD con Jenkins y despliegue en RHEL

```
Git → Jenkins → flake8 + pytest → podman build → scp a RHEL
    → deploy-app-tiempo → systemd → validación de /health
```

El pipeline (`Jenkinsfile`) tiene cuatro etapas: **lint y tests**, **build de la imagen**, **deploy a RHEL** (solo desde la rama `main`) y **validación posterior** desde Jenkins. Si el health check falla durante el deploy, el servidor vuelve automáticamente a la versión anterior de la imagen.

### Puesta en marcha

1. **Servidor RHEL:** ejecutá `sudo ./deploy/setup-rhel.sh` y cargá tu API key real en `/etc/app-tiempo.env`.
2. **Jenkins:** creá una credencial SSH llamada `rhel-deploy-key` y pegá la clave pública en `/home/deploy/.ssh/authorized_keys` del servidor.
3. **Jenkinsfile:** reemplazá `DEPLOY_HOST` por la IP o el hostname del RHEL.
4. **Job:** creá un *Pipeline* con *Pipeline script from SCM* apuntando a este repositorio y ejecutalo.

Requisitos del nodo Jenkins: Python 3 con `venv`, Podman, y los plugins Pipeline, Git, SSH Agent y JUnit.

### Seguridad

- La API key nunca está en el repositorio: vive en `.env` (local) o en `/etc/app-tiempo.env` con permisos `600` (servidor).
- El usuario `deploy` solo puede ejecutar un script con `sudo`, no tiene acceso root completo.
- El contenedor no corre como root.

## Mejoras a futuro

- [ ] Pronóstico extendido de varios días
- [ ] Selección de idioma y unidades (°C/°F)
- [ ] Logs estructurados
- [ ] Escaneo de seguridad en el pipeline (Trivy, pip-audit, gitleaks)
- [ ] Registro de imágenes (GHCR/Quay) en lugar de copiar un `.tar`
- [ ] Aprovisionamiento del servidor con Ansible
- [ ] Métricas con Prometheus y paneles en Grafana

## Autor

Proyecto desarrollado por [@Juancho599](https://github.com/Juancho599).
