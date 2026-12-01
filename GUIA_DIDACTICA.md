# 📚 Guía Didáctica — Job Hunter

> Material de apoyo para **entender, instalar, usar y modificar** el proyecto *Job Hunter*.
> Pensada para estudiantes o personas que quieran aprender Python aplicado a un caso real: búsqueda automatizada de empleo.
>
> 🇬🇧 English version: [GUIA_DIDACTICA_EN.md](GUIA_DIDACTICA_EN.md)

---

## Índice

1. [Objetivos de aprendizaje](#1-objetivos-de-aprendizaje)
2. [Conceptos previos](#2-conceptos-previos)
3. [Estructura del proyecto](#3-estructura-del-proyecto)
4. [Instalación paso a paso](#4-instalación-paso-a-paso)
5. [Configuración paso a paso](#5-configuración-paso-a-paso)
6. [Primera ejecución (modo simulación)](#6-primera-ejecución-modo-simulación)
7. [Anatomía del código](#7-anatomía-del-código)
8. [Flujo completo de una ejecución](#8-flujo-completo-de-una-ejecución)
9. [Buenas prácticas de uso responsable](#9-buenas-prácticas-de-uso-responsable)
10. [Ejercicios propuestos](#10-ejercicios-propuestos)
11. [Solución de problemas (FAQ)](#11-solución-de-problemas-faq)
12. [Glosario](#12-glosario)
13. [Recursos para seguir aprendiendo](#13-recursos-para-seguir-aprendiendo)

---

## 1. Objetivos de aprendizaje

Al terminar esta guía serás capaz de:

- **Crear y usar entornos virtuales** de Python (`venv`) y entender por qué son necesarios.
- Leer y escribir **archivos de configuración YAML**.
- Entender qué es el **web scraping** y aplicarlo con `requests` + `BeautifulSoup`.
- Buscar información en la web de forma programática con **operadores de búsqueda (dorks)**.
- Extraer datos de texto con **expresiones regulares** (correos electrónicos).
- Enviar correo con Python: **SMTP, STARTTLS y mensajes MIME** con adjuntos.
- Comprender patrones de ingeniería real: **reintentos con backoff, rate limiting, modo simulación (dry run) e idempotencia**.
- Modificar y extender el proyecto con los ejercicios propuestos.

---

## 2. Conceptos previos

### 2.1 Entorno virtual (venv)

Un **entorno virtual** es una copia aislada del intérprete de Python con sus propias librerías. Imagina que cada proyecto tiene su propia caja de herramientas: así el proyecto A puede usar `requests 2.31` y el proyecto B usar `requests 3.0` sin pelearse.

- Se crea con `python3 -m venv <carpeta>`.
- Se activa con `source <carpeta>/bin/activate` (Linux/macOS).
- Dentro del entorno, `pip install` instala librerías **solo para ese proyecto**.
- El archivo `requirements.txt` es la "lista de la compra" del proyecto: qué librerías necesita y en qué versión mínima (`>=` significa "esta versión o superior").

Por eso el instalador (`install.sh`) crea un venv antes de instalar nada: deja tu sistema limpio y el proyecto reproducible.

### 2.2 ¿Qué es un ATS?

**ATS** significa *Applicant Tracking System*: el software con el que las empresas publican vacantes y gestionan candidatos. Muchos usan plataformas públicas con URLs propias:

- Lever → `jobs.lever.co/empresa`
- Greenhouse → `boards.greenhouse.io/empresa`
- Workable → `aplicar.workable.com/empresa`

Consejo clave: como estas páginas son públicas e indexadas por Google, se pueden encontrar con búsquedas como `site:lever.co "Python Developer"`. Eso es exactamente lo que hace el script.

### 2.3 El mercado oculto (hidden job market)

Gran parte de las contrataciones nunca se publica en portales de empleo: se cubren por referencias, networking o candidaturas espontáneas. La estrategia del script: buscar webs corporativas del sector con secciones tipo *"trabaja con nosotros"* o *"careers"*, extraer un correo de contacto y enviar ahí tu candidatura espontánea.

### 2.4 Web scraping

Consiste en **descargar páginas web y extraer información de ellas**. En este proyecto:

- `requests` descarga el HTML (petición HTTP GET).
- `BeautifulSoup` lo parsea (lo convierte en un árbol navegable).
- Una **expresión regular** localiza correos dentro del texto.

> 🤝 **Ética del scraping**: las pausas aleatorias del script (`_random_sleep`) y los reintentos con espera existen para no saturar los servidores. Respétalas.

### 2.5 Correo electrónico con Python: SMTP y MIME

- **SMTP** es el protocolo para enviar correo (`smtplib`).
- **STARTTLS** cifra la conexión en el puerto 587 (de eso va `server.starttls()`).
- **MIME** es el formato de los mensajes con adjuntos: un mensaje `MIMEMultipart` con el texto + el PDF del CV.
- En Gmail ya no se acepta tu contraseña normal: necesitas una **contraseña de aplicación** (16 caracteres) generada tras activar la verificación en dos pasos.

### 2.6 Idempotencia y registro (logging)

Un programa es **idempotente** si ejecutarlo varias veces produce el mismo resultado que ejecutarlo una vez. Aquí se consigue con `enviados_log.csv`: cada correo enviado se guarda, y en la siguiente ejecución los correos ya procesados **se omiten** (contador "omitidos").

### 2.7 Backoff exponencial y el código 429

- HTTP **429** = *"Too Many Requests"*: el servidor te está limitando (rate limit).
- **Backoff exponencial**: cuando algo falla, esperar cada vez más antes de reintentar (2s, 4s, 8s…). Es un patrón estándar en sistemas distribuidados y el script lo usa tanto en las búsquedas de Google como al descargar páginas.

### 2.8 Dry run (modo simulación)

Un **dry run** ejecuta todo el programa **sin efectos reales** (no envía correos) pero mostrando qué *haría*. Es una técnica esencial para probar automatizaciones peligrosas antes de soltarlas al mundo real. Aquí la controla el flag `dry_run` de `config.yaml`.

---

## 3. Estructura del proyecto

```
sc_trab_1/
├── job_hunter.py      # El programa completo (búsqueda → extracción → envío)
├── config.yaml        # TU configuración: datos, SMTP, keywords, dry_run
├── requirements.txt   # Dependencias (requests, beautifulsoup4, pyyaml, googlesearch-python)
├── install.sh         # Instalador del entorno Python (interactivo o por flags)
├── run.sh             # Lanzador generado por install.sh (aparece tras instalar)
├── README.md          # Documentación general (español)
├── README_EN.md       # Documentación general (inglés)
├── GUIA_DIDACTICA.md     # Esta guía (español)
├── GUIA_DIDACTICA_EN.md  # English guide
└── enviados_log.csv   # Historial de envíos (se crea solo, no borrar salvo que quieras reintentar todo)
```

Además, tras instalar verás:

- `venv/` (si elegiste "esta carpeta") o `~/.job_hunter/venv` (si elegiste la carpeta por defecto): el entorno virtual.
- `.install_info`: registro interno del instalador (dónde está el venv). No es necesario tocarlo.

---

## 4. Instalación paso a paso

### 4.1 Con el instalador (recomendado)

1. Abre una terminal en la carpeta del proyecto y ejecuta:

   ```bash
   bash install.sh
   ```

2. El instalador comprueba que tienes **Python ≥ 3.8** y el módulo `venv`. Si falta, te ofrecerá instalarlo con `sudo apt install python3-venv python3-pip`.

3. Te preguntará **dónde crear el entorno virtual**:

   | Opción | Ruta | Ventaja |
   |---|---|---|
   | 1) Esta carpeta | `./venv` | Todo junto al proyecto; fácil de copiar o borrar. |
   | 2) Carpeta por defecto | `~/.job_hunter/venv` | El entorno queda fuera del proyecto; útil si mueves la carpeta. |
   | 3) Personalizada | la que escribas | P. ej. `~/entornos/job_hunter`. |

   > 💡 ¿Cuál elegir? Para aprender y trastear: **opción 1**. Si piensas mover/respaldar la carpeta del proyecto: **opción 2**.

4. Instala `pip` actualizado y las librerías de `requirements.txt`.

5. Genera **`run.sh`** (el lanzador) y, si aceptas, el comando global `job_hunter` en `~/.local/bin`.

También puedes instalar sin menú:

```bash
bash install.sh --here      # venv en ./venv
bash install.sh --default   # venv en ~/.job_hunter/venv
bash install.sh --path ~/entornos/job_hunter   # venv en la ruta que indiques
```

Ver todas las opciones con `bash install.sh --help`.

Otras operaciones útiles:

```bash
bash install.sh --update      # vuelve a instalar/actualizar dependencias
bash install.sh --uninstall   # borra el venv y el lanzador (NO toca config ni logs)
```

### 4.2 Manual (para entender qué hace el instalador)

```bash
python3 -m venv venv          # 1. crear el entorno
source venv/bin/activate      # 2. activarlo (verás "(venv)" en el prompt)
pip install --upgrade pip     # 3. actualizar pip
pip install -r requirements.txt   # 4. instalar dependencias
python3 job_hunter.py        # 5. ejecutar el programa
deactivate                    # 6. salir del entorno cuando termines
```

El instalador no hace magia: automatiza exactamente estos pasos y recuerda dónde quedó el venv para poder lanzar el programa sin activar nada (`./run.sh`).

### 4.3 Comprobación de que todo va bien

```bash
./run.sh
```

Si ves el banner `🚀 JOB HUNTER - Automatizador de Candidaturas` y la validación de configuración, la instalación es correcta.

---

## 5. Configuración paso a paso

Edita `config.yaml` con tu editor favorito (nano, VS Code…). Secciones:

### 5.1 `smtp` — tu cuenta de correo saliente

```yaml
smtp:
  server: "smtp.gmail.com"
  port: 587
  user: "tu_correo@gmail.com"
  password: "xxxx xxxx xxxx xxxx"
```

Para Gmail:

1. Activa la **verificación en dos pasos** en tu cuenta de Google.
2. Ve a <https://myaccount.google.com/apppasswords> y crea una contraseña de aplicación (16 caracteres).
3. Pégala en `password` (los espacios no molestan).

Para Outlook: `server: smtp-mail.outlook.com`, puerto 587, y contraseña normal si no tienes 2FA activo.

### 5.2 `candidate` — tus datos

```yaml
candidate:
  name: "Tu Nombre"
  role_title: "Tu puesto objetivo"   # aparece en el asunto y la carta
  cv_path: "cv.pdf"                  # ruta a tu CV (absoluta o relativa a la carpeta del proyecto)
```

> Comprueba que la ruta existe. Si `dry_run: false` y el CV no se encuentra, el envío se marca como **fallido**.

### 5.3 `search` — criterios de búsqueda

```yaml
search:
  keywords:
    - "Python Developer"
    - "Backend Engineer"
  location:            # texto suelto o lista
    - "España"
    - "Madrid"
  max_results_per_query: 10
```

- `keywords`: cada una genera **2 búsquedas** (ATS + mercado oculto). Más keywords = más tiempo y más riesgo de 429.
- `location`: acepta un solo valor o una lista; el script recorre todas las combinaciones keyword × ubicación.

### 5.4 `dry_run` — el interruptor de seguridad

```yaml
dry_run: true    # SIMULA todo: no envía correos reales
dry_run: false   # envía de verdad
```

> 🧪 **Regla de oro**: las primeras ejecuciones, siempre en `true`. Revisa la simulación y el log, y solo cuando estés conforme pasa a `false`.

---

## 6. Primera ejecución (modo simulación)

```bash
./run.sh
```

Qué verás y qué significa:

```
🚀 JOB HUNTER - Automatizador de Candidaturas
✅ Configuración validada correctamente.     ← validate_config() ha comprobado config.yaml

🔍 [Búsqueda ATS] Consultando: "Python Developer" "Madrid" (site:lever.co OR ...) 
🕵️ [Mercado Oculto] Buscando: "Python Developer" "Madrid" ("trabaja con nosotros" OR ...)
📊 Total de enlaces candidatos recopilados: 24

🌐 Analizando sitio: https://jobs.lever.co/ejemplo
   ℹ️ No se detectó email de contacto en esta página.

🟡 [MODO SIMULACIÓN - DRY RUN]
📬 Para: jobs@empresa.com
🏢 Empresa / Dominio: empresa.com
📝 Asunto: Candidatura: Técnico de soporte - Tu Nombre
📎 Archivo adjunto: cv.pdf
...
📊 RESUMEN DE LA EJECUCIÓN
  🌐 Sitios analizados   : 24
  📧 Emails encontrados  : 6
  ✅ Enviados con éxito  : 0
  🟡 Simulados (dry_run) : 5
  ❌ Fallidos            : 0
  ⏩ Omitidos (ya vistos): 1
```

Puntos clave:

- Las **pausas son normales**: entre búsquedas hay esperas de 10–25 s; entre envíos, 3 s. Sirven para no ser bloqueado.
- **Omitidos**: correos que ya estaban en `enviados_log.csv` (de una ejecución anterior).
- El log `enviados_log.csv` tiene estas columnas: `email, dominio, url, fecha, estado, asunto, smtp_resultado`, con estados `enviado`, `fallido` o `simulado`.

Si el resumen final te convence, cambia `dry_run: false` y vuelve a lanzar. Los correos ya simulados **no se reenvían** (están en el log con estado `simulado`)… ¡ojo!: en la implementación actual solo se marcan como procesados los que terminaron con éxito, así que un `simulado` se contará como omitido en la siguiente ejecución solo si su envío resultó "éxito". Puedes observar ese detalle en el código (`if success: processed_emails.add(email)`).

> ⚠️ Nota de seguridad: no borres `enviados_log.csv` a la ligera: es tu **red anti-duplicados**. Si lo borras, el script puede volver a escribir a los mismos correos.

---

## 7. Anatomía del código

`job_hunter.py` está organizado en bloques. Mapa de funciones:

| Función | Qué hace | Conceptos que practica |
|---|---|---|
| `load_config()` | Lee `config.yaml` con `yaml.safe_load`. | YAML, archivos |
| `validate_config()` | Comprueba campos obligatorios y valores de ejemplo (`PLACEHOLDER_VALUES`). | Validación de entrada |
| `_google_search_safe()` | Envuelve `googlesearch` con reintentos si Google devuelve 429 (esperas de 60·n segundos). | Manejo de errores, backoff |
| `search_ats_offers()` | Construye la query con `site:lever.co OR site:greenhouse.io …` | Operadores de búsqueda (dorks) |
| `search_hidden_market_companies()` | Query de mercado oculto con exclusiones `-site:linkedin.com …` | Búsquedas booleanas |
| `_random_sleep()` | Pausa aleatoria entre peticiones. | Rate limiting "humano" |
| `fetch_url()` | GET con User-Agent de navegador, timeout, 3 reintentos y backoff exponencial (2, 4, 8 s); 429 espera 30·n. | `requests`, robustez HTTP |
| `extract_emails_from_html()` | Regex de emails en el texto + enlaces `mailto:`, filtrando imágenes (.png, .jpg…). | Regex, BeautifulSoup |
| `extract_emails_with_subpages()` | Si la página principal no tiene correo, prueba `/contacto`, `/contact`, `/careers`, `/trabaja-con-nosotros`, `/join-us`. | Estrategias de fallback |
| `generate_email_body()` | Redacta la carta de presentación personalizada. | f-strings |
| `send_application()` | Monta el mensaje MIME, adjunta el PDF y envía por SMTP (o simula si `dry_run`). | `smtplib`, `email.mime` |
| `main()` | Orquesta todo: carga config, evita duplicados, lanza búsquedas, procesa, registra y resume. | Flujo de programa, CSV |

### Detalles de diseño que conviene estudiar

**1) Validación al arrancar.** `validate_config()` corta la ejecución si falta algo, con mensajes concretos. Es mucho mejor fallar rápido que fallar a mitad de 200 envíos.

**2) El "filtro de prioridad" de correos.** No cualquier correo vale: se priorizan los que contienen `jobs`, `careers`, `talent`, `rrhh`, `hr`, `empleo`, `info`, `contacto` o `hola`:

```python
priority_keywords = ['jobs', 'careers', 'talent', 'rrhh', 'hr', ...]
target_emails = [e for e in emails if any(k in e for k in priority_keywords)]
if not target_emails and emails:
    target_emails = emails[:1]        # si no, el primero encontrado
```

**3) Una petición = una estrategia de reintento.** `fetch_url()` distingue errores temporales (timeout, conexión, 429 → reintentar) de permanentes (otros 4xx → abandonar). Esa distinción es fundamental en cualquier cliente HTTP.

**4) El CSV como base de datos mínima.** Se escribe con `csv.writer` en modo *append* y se lee al inicio como un `set` de correos. Simple, transparente y auditable con cualquier hoja de cálculo.

**5) Simulación ≠ envío.** El mismo código sirve para ambos modos: `send_application()` bifurca al principio. Esto se llama **patrón dry-run** y se usa en herramientas como Terraform o Ansible.

---

## 8. Flujo completo de una ejecución

```
                 config.yaml
                     │ (valida: smtp, candidato, keywords…)
                     ▼
        ┌──────────────────────────┐
        │  búsquedas en Google      │  keywords × ubicaciones
        │  1) portales ATS          │──▶ enlaces de ofertas públicas
        │  2) mercado oculto        │──▶ webs corporativas del sector
        └──────────────────────────┘
                     │ lista de URLs candidatas
                     ▼
        fetch_url() + BeautifulSoup
        │  (con reintentos y pausas)
        ▼
  extract_emails_from_html()   ──▶ regex + mailto:  (± subpáginas /contact…)
                     │
                     ▼
  filtro de prioridad (jobs, careers, rrhh, hr…)
                     │
                     ▼
  ¿está en enviados_log.csv?  ──sí──▶ omitir (⏩)
                     │no
                     ▼
  send_application():  dry_run=true ──▶ simula y muestra el correo
                       dry_run=false ─▶ SMTP + CV adjunto
                     │
                     ▼
  registro en enviados_log.csv  +  RESUMEN FINAL (stats)
```

---

## 9. Buenas prácticas de uso responsable

- 🧪 **Primero `dry_run: true`**, siempre. Revisa asunto, carta y destinatarios.
- ⏱️ **Respeta las pausas**: si reduces `_random_sleep` o los backoff, Google te bloqueará (429) y tu IP puede quedar marcada.
- 📉 **No spamees**: 20–40 correos bien elegidos valen más que 400 iguales. Personaliza `role_title` y keywords por sector.
- 🔐 **Cuida tus credenciales**: la contraseña de aplicación está en texto claro en `config.yaml`. No subas ese archivo a repos públicos; si lo hiciste, revoca la contraseña desde tu cuenta de Google y genera otra.
- 📛 Acepta los "no": si una web no publica correo, no lo fuerces. Muchas empresas usan formularios a propósito.
- 🌍 Recuerda que enviar comunicaciones comerciales no solicitadas masivamente puede violar normativa (LSSI en España, RGPD…). Las candidaturas espontáneas individuales y personalizadas son el uso legítimo de esta herramienta.

---

## 10. Ejercicios propuestos

Dificultad: 🟢 fácil · 🟡 media · 🔴 difícil

1. 🟢 **Nuevo ATS.** Añade `site:smartrecruiters.com` a `ats_domains` en `search_ats_offers()` y comprueba si aparecen más ofertas.
2. 🟢 **Tu carta.** Modifica `generate_email_body()` para redactar una carta con tu propio estilo (o que lea el texto desde un archivo `carta.txt`).
3. 🟢 **Vigila el log.** Abre `enviados_log.csv` en una hoja de cálculo y calcula: ¿qué % de webs publican correo? ¿Qué dominio ATS aparece más?
4. 🟡 **Límite por ejecución.** Añade `max_emails_per_run: 5` a `config.yaml` y haz que `main()` respete ese máximo (pista: contador + `break`).
5. 🟡 **Pausas configurables.** Convierte las pausas fijas (3 s entre envíos) en un valor configurable del YAML.
6. 🟡 **Informe HTML.** Genera un pequeño informe resumen de `enviados_log.csv` (con `pandas` o a mano) con conteos por estado.
7. 🔴 **Tests automáticos.** Escribe tests con `pytest` para `extract_emails_from_html()` (pista: pásale HTML de ejemplo en un string) y para `validate_config()`.
8. 🔴 **API de búsqueda.** Sustituye `googlesearch` por una API oficial (SerpAPI, Bing) con clave en `config.yaml`, eliminando el problema de los 429.

---

## 11. Solución de problemas (FAQ)

| Problema | Causa probable | Solución |
|---|---|---|
| `Google devolvió 429` repetido | Demasiadas búsquedas seguidas | Espera unos minutos; reduce `max_results_per_query` o el nº de keywords; no toques las pausas |
| `❌ Fallo` en el login SMTP | Contraseña de aplicación mal copiada o 2FA sin activar | Regenera la contraseña de aplicación en myaccount.google.com |
| No se envía nada y todo sale "⏩ Omitidos" | Ya los enviaste en ejecuciones anteriores | Es el comportamiento correcto; el log evita duplicados |
| `No se encontró el archivo del currículum` | `cv_path` mal escrita | Corrige la ruta en `config.yaml` (puede ser absoluta o relativa al proyecto) |
| `ModuleNotFoundError: yaml` | Ejecutaste sin activar el venv | Usa `./run.sh`, o `source venv/bin/activate` antes de `python3 job_hunter.py` |
| Pocos emails encontrados | Normal: muchas webs no publican correo | Añade keywords de otros sectores; revisa las subpáginas que prueba el script |
| `run.sh: No such file or directory` | No has ejecutado el instalador | `bash install.sh` y vuelve a intentarlo |
| Quiero reintentar correos "fallidos" | El log los bloquea solo si acaban en éxito | Filtra en el CSV los `fallido`/`simulado` y elimina esas filas… o mejor: haz el ejercicio 7 con un modo `--retry-failed` |

---

## 12. Glosario

| Término | Definición breve |
|---|---|
| **ATS** | *Applicant Tracking System*, software de gestión de candidaturas (Lever, Greenhouse, Workable…). |
| **Backoff exponencial** | Estrategia de reintentos que duplica la espera tras cada fallo (2, 4, 8 s…). |
| **Dork** | Operadores avanzados de búsqueda (`site:`, `-site:`, `OR`, comillas exactas). |
| **Dry run** | Ejecución de simulación sin efectos reales. |
| **HTTP 429** | Respuesta del servidor: demasiadas peticiones (*rate limit*). |
| **Idempotencia** | Propiedad de una operación que da el mismo resultado si se repite. |
| **MIME** | Estándar de formato de correo que permite texto y adjuntos. |
| **Mercado oculto** | Vacantes que no se publican en portales públicos. |
| **Rate limiting** | Límite de peticiones que un servicio acepta de un cliente. |
| **SMTP / STARTTLS** | Protocolo de envío de correo / mecanismo para cifrar la conexión. |
| **venv** | Entorno virtual de Python aislado del sistema. |
| **Web scraping** | Extracción automatizada de datos de páginas web. |

---

## 13. Recursos para seguir aprendiendo

- **Python oficial (español)**: <https://docs.python.org/es/3/>
- **requests**: <https://requests.readthedocs.io/>
- **BeautifulSoup**: <https://www.crummy.com/software/BeautifulSoup/bs4/doc/>
- **PyYAML**: <https://pyyaml.org/wiki/PyYAMLDocumentation>
- **smtplib y email** (envío de correo en Python): <https://docs.python.org/es/3/library/email.html>
- **Bash scripting** (para entender `install.sh`): <https://www.gnu.org/software/bash/manual/>
- Contraseñas de aplicación de Google: <https://support.google.com/accounts/answer/185833>

---

*Guía didáctica del proyecto Job Hunter · versión 1.0 · Noviembre 2026*

## Apéndice: Windows

1. Instala WSL2 con `wsl --install` y trabaja desde la distro Ubuntu.
2. Para sincronizar espejos desde PowerShell, define `GITLAB_TOKEN` o `GH_TOKEN` y ejecuta el `.ps1` correspondiente en `scripts/`.
3. Comprueba el resultado con `git status` y con `git ls-remote` en ambas plataformas.


## Apéndice: Android

1. Instala Termux desde F-Droid (no desde Google Play) y ejecuta `pkg update && pkg install git openssh`.
2. Clona el repositorio y entra en él: `git clone <url> && cd <repo>`.
3. Para sincronizar espejos desde el móvil, define `GITLAB_TOKEN` o `GH_TOKEN` y ejecuta `scripts/mirror-to-gitlab.termux.sh` o `scripts/mirror-to-github.termux.sh`.
4. Verifica con `git status`, `git ls-remote` y comprobando que los cambios aparecen en la otra plataforma.


## Apéndice: versión Windows (.NET)

1. Instala el SDK de .NET 10 y abre PowerShell en `dotnet/MirrorNet`.
2. Compila con `dotnet publish -c Release -r win-x64 --self-contained false`.
3. Define `GITLAB_TOKEN` o `GH_TOKEN` y ejecuta `MirrorNet.exe --to=gitlab` o `--to=github`.
4. El programa comprueba cada código de salida de `git` y avisa si falla algo.
