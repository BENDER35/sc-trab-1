# 🤖 Job Hunter — Automatizador de Candidaturas y Mercado Oculto

Script en Python diseñado para rastrear ofertas públicas en portales ATS (Lever, Greenhouse, Workable, etc.) y oportunidades en el **mercado oculto** (candidaturas espontáneas a empresas del sector), extrayendo correos de contacto y enviando tu currículum de forma personalizada.

---

## 🌍 Idiomas / Languages

| Documento | Idioma |
|---|---|
| [README.md](README.md) | Español (este archivo) |
| [README_EN.md](README_EN.md) | English |
| [GUIA_DIDACTICA.md](GUIA_DIDACTICA.md) | 📚 Guía didáctica (Español) |
| [GUIA_DIDACTICA_EN.md](GUIA_DIDACTICA_EN.md) | 📚 Didactic guide (English) |

---

## 📁 Archivos del Proyecto

| Archivo | Descripción |
|---|---|
| [job_hunter.py](job_hunter.py) | Script principal: búsqueda, extracción y envío de candidaturas. |
| [config.yaml](config.yaml) | Configuración (datos personales, SMTP, palabras clave). |
| [requirements.txt](requirements.txt) | Librerías requeridas. |
| [install.sh](install.sh) | ⭐ Instalador del entorno Python (interactivo o por opciones). |
| `run.sh` | Lanzador, generado automáticamente por el instalador. |
| `enviados_log.csv` | Historial generado automáticamente para no duplicar envíos. |

---

## ⚙️ 1. Instalación

### Requisitos

* **Python 3.8** o superior.
* Linux o macOS. En Windows, usa WSL, Git Bash o la [instalación manual](#opción-b--instalación-manual).

### Opción A — Instalador automático (recomendado)

```bash
bash install.sh
```

El instalador comprueba Python, crea el **entorno virtual**, instala las dependencias y genera el lanzador `run.sh`. Te deja elegir dónde crear el entorno:

| Opción | Ruta | ¿Cuándo elegirla? |
|---|---|---|
| **1) Esta carpeta** | `./venv` | Todo queda dentro del proyecto: fácil de copiar, mover o borrar. Ideal para desarrollo. |
| **2) Carpeta por defecto** | `~/.job_hunter/venv` | El entorno vive fuera del proyecto: útil si mueves o compartes la carpeta del script. |
| **3) Ruta personalizada** | La que tú elijas | Si ya tienes una carpeta para tus entornos virtuales. |

También puede usarse de forma no interactiva:

```bash
bash install.sh --here      # entorno en ./venv
bash install.sh --default   # entorno en ~/.job_hunter/venv
bash install.sh --path ~/entornos/job_hunter   # entorno en la ruta indicada
bash install.sh -y          # asume "sí" en todas las preguntas
```

> 💡 El instalador también ofrece crear el **comando global** `job_hunter` en `~/.local/bin` para lanzar el programa desde cualquier carpeta.

Otras utilidades del instalador:

```bash
bash install.sh --update      # actualizar las dependencias del entorno
bash install.sh --uninstall   # eliminar el entorno virtual (conserva config y logs)
```

### Opción B — Instalación manual

```bash
# Crear entorno virtual
python3 -m venv venv

# Activar entorno virtual
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

> En Debian/Ubuntu, si `venv` falla: `sudo apt install python3-venv python3-pip`.
> En Windows: `py -m venv venv` y activa con `venv\Scripts\activate`.

---

## 🛠️ 2. Configuración (`config.yaml`)

Edita el archivo [config.yaml](config.yaml):

1. **Coloca tu CV en PDF** en esta carpeta (por ejemplo, `cv.pdf`) y verifica su ruta en `cv_path`.
2. **Configura tu correo SMTP**:
   * Para **Gmail**: activa la verificación en dos pasos y crea una **"Contraseña de aplicación"** desde [tu cuenta de Google](https://myaccount.google.com/apppasswords).
3. **Ajusta tus palabras clave y ubicación**:
   * Palabras clave (`keywords`): puestos o tecnologías deseados.
   * Ubicación (`location`): un texto o una lista de países/ciudades.
4. **Modo Simulación (`dry_run`)**:
   * Déjalo en `true` para hacer pruebas **sin enviar correos reales**.
   * Cámbialo a `false` cuando estés listo para los envíos reales.

> ⚠️ **Seguridad**: `config.yaml` contiene credenciales SMTP en texto claro. No lo subas a repositorios públicos y, si lo compartes, borra antes la contraseña de aplicación.

---

## 🚀 3. Ejecución

Con el instalador (no hace falta activar nada):

```bash
./run.sh          # desde la carpeta del proyecto
job_hunter        # si creaste el comando global
```

De forma manual:

```bash
source venv/bin/activate
python3 job_hunter.py
```

El programa:

1. Busca ofertas en ATS públicos y webs corporativas del sector (mercado oculto).
2. Extrae correos de contacto de cada página (y de subpáginas tipo `/contact`, `/careers`).
3. Envía (o simula) la candidatura con tu CV adjunto.
4. Registra cada envío en `enviados_log.csv` para **no duplicar** en futuras ejecuciones.

Al terminar muestra un **resumen**: sitios analizados, emails encontrados, enviados, simulados, fallidos y omitidos.

---

## 📚 Más documentación

* [Guía didáctica en español](GUIA_DIDACTICA.md) — conceptos, recorrido por el código, ejercicios y FAQ.
* [English README](README_EN.md) · [Didactic guide (English)](GUIA_DIDACTICA_EN.md)

## ⚠️ Uso responsable

Este herramienta automatiza envíos de correo. Úsala con criterio: haz primeras pruebas con `dry_run: true`, respeta las pausas que el script aplica entre peticiones y envíos, y evita el spam masivo (puede dañar tu reputación como candidato y violar la ley anti-spam de tu país).

## Uso en Windows

- **WSL2 (recomendado):** `wsl --install`, después abre Ubuntu y ejecuta los scripts `.sh` como en Linux.
- **PowerShell nativo:** los scripts de espejo tienen versión `.ps1` en `scripts/`:

```powershell
$env:GITLAB_TOKEN = "tu-token-de-gitlab"
.\scripts\mirror-to-gitlab.ps1
$env:GH_TOKEN = "tu-token-de-github"
.\scripts\mirror-to-github.ps1
```

- Si el script principal solo existe en Bash, ejecútalo desde WSL o Git Bash.


## Uso en Android

- **Termux (recomendado):** instala Termux desde F-Droid y ejecuta `pkg update && pkg install git openssh`; después clona el repositorio con `git clone <url>`.
- **Scripts de espejo para Termux:** están en `scripts/` con el sufijo `.termux.sh`:

```bash
export GITLAB_TOKEN="tu-token-de-gitlab"
./scripts/mirror-to-gitlab.termux.sh
export GH_TOKEN="tu-token-de-github"
./scripts/mirror-to-github.termux.sh
```

- Los scripts `.sh` originales también funcionan en Termux. Si alguna herramienta requiere escritorio, usa `proot-distro install ubuntu`.


## Versión Windows (.NET)

El espejo también está implementado en C#/.NET 10 en `dotnet/MirrorNet`:

```powershell
cd dotnet\MirrorNet
dotnet publish -c Release -r win-x64 --self-contained false
$env:GITLAB_TOKEN = "tu-token-de-gitlab"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=gitlab
$env:GH_TOKEN = "tu-token-de-github"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=github
```

Los repositorios de destino ya vienen configurados en `mirror.json`; también puedes indicarlos con `--repo=owner/name.git`.

<!-- PLATAFORMAS:INICIO -->
## Plataformas: Windows · Android (APK) · Termux y espejo GitHub <-> GitLab

| Plataforma | Versión en este repo | Uso |
|---|---|---|
| Linux | Programa principal del repo (`job_hunter.py`) | Ejecuta el programa como indica el README principal |
| Windows | `windows/sc-trab-1.cmd` / `windows/sc-trab-1.ps1` | `powershell -ExecutionPolicy Bypass -File windows\sc-trab-1.ps1 --list` · `windows\sc-trab-1.cmd` |
| Android (APK) | `android/sc-trab-1.apk` (WebView + puente a Termux) | Instala el APK y pulsa «Ejecutar en Termux» (requiere Termux de F-Droid) |
| Termux | `termux/sc-trab-1.sh` | `bash termux/sc-trab-1.sh --install` · `bash termux/sc-trab-1.sh --list` · `bash termux/sc-trab-1.sh --run 1` |

- **Espejo bidireccional automático:** GitHub: https://github.com/BENDER35/sc-trab-1 · GitLab: https://gitlab.com/BENDER_5000/sc-trab-1
- GitLab → GitHub: *push mirror* nativo de GitLab (Settings → Repository → Mirroring) + respaldo `mirror-pull-gitlab.yml`.
- GitHub → GitLab: workflow `mirror-to-gitlab.yml` + `scripts/mirror.sh --to gitlab` (sin `--force`; si diverge, avisa).
- Verificar sin escribir: `bash scripts/mirror.sh --to gitlab --verify` y `bash scripts/mirror.sh --to github --verify`.
- Detalle completo y comandos de compilación: [`PLATAFORMAS.md`](PLATAFORMAS.md).
<!-- PLATAFORMAS:FIN -->
