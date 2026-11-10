#!/usr/bin/env python3
"""
Job Hunter - Búsqueda de empleo automatizada (ATS + Mercado Oculto) y envío de candidaturas.
"""

import os
import re
import csv
import time
import random
import smtplib
import logging
import argparse
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta

import yaml
import requests
from bs4 import BeautifulSoup
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from googlesearch import search

# ----------------------------------------------------------------------------
# Logging setup
# ----------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("job_hunter")

# Constants for placeholder detection in config
PLACEHOLDER_VALUES = {
    "tu_correo@gmail.com",
    "tu_app_password",
    "tu nombre completo",
}

REQUIRED_FIELDS = [
    ("smtp", "server"),
    ("smtp", "port"),
    ("smtp", "user"),
    ("smtp", "password"),
    ("candidate", "name"),
    ("candidate", "role_title"),
    ("candidate", "cv_path"),
    ("search", "keywords"),
    ("search", "location"),
]

EMAIL_REGEX = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
PRIORITY_KEYWORDS = ["jobs", "careers", "talent", "rrhh", "hr", "empleo", "info", "contacto", "hola"]
GENERIC_EMAIL_DOMAINS = {"gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "live.com"}


# ----------------------------------------------------------------------------
# Helper functions
# ----------------------------------------------------------------------------


def jittered_sleep(min_s: float, max_s: float) -> None:
    """Sleep with random jitter to avoid pattern detection.
    
    Adds ±20% variation to the base interval, making timing less predictable.
    """
    base = random.uniform(min_s, max_s)
    jitter = random.uniform(0.8, 1.2)
    delay = base * jitter
    logger.debug(f"Sleeping {delay:.2f}s (base={base:.2f} * jitter={jitter:.2f})")
    time.sleep(delay)


def is_valid_email(email: str) -> bool:
    """Check if email matches standard pattern and is not generic."""
    if not re.fullmatch(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", email):
        return False
    # Exclude generic free-email domains
    domain = email.split("@")[-1].lower()
    if domain in GENERIC_EMAIL_DOMAINS:
        logger.debug(f"Filtered generic email domain: {email}")
        return False
    return True


def parse_config_path(path: str) -> str:
    """Expand user path and resolve relative to script directory if not absolute."""
    expanded = os.path.expanduser(path)
    if os.path.isabs(expanded):
        return expanded
    # Relative to script directory
    script_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else "."
    resolved = os.path.join(script_dir, expanded)
    logger.debug(f"Resolved path '{path}' -> '{resolved}'")
    return resolved


# ----------------------------------------------------------------------------
# Configuración
# ----------------------------------------------------------------------------


def load_config(config_file: str = "config.yaml") -> dict:
    """Carga el archivo de configuración YAML.
    
    Returns:
        dict: Configuración cargada.
    """
    resolved_path = parse_config_path(config_file)
    if not os.path.exists(resolved_path):
        raise FileNotFoundError(f"No se encontró el archivo de configuración: {resolved_path}")
    with open(resolved_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    logger.info(f"Configuración cargada desde: {resolved_path}")
    return config


def validate_config(config: dict) -> List[str]:
    """Valida que el config.yaml tenga todos los campos obligatorios con valores reales.
    
    Returns:
        List[str]: Lista de advertencias/errores (vacía si todo es correcto).
    """
    errors: List[str] = []

    for section, key in REQUIRED_FIELDS:
        value = config.get(section, {}).get(key)
        if value is None:
            errors.append(f"❌ Falta el campo '{key}' en la sección '{section}'.")
        elif isinstance(value, str) and value.strip().lower() in PLACEHOLDER_VALUES:
            errors.append(
                f"⚠️  El campo '{key}' en '{section}' parece tener un valor de ejemplo: '{value}'."
            )
        elif isinstance(value, list) and len(value) == 0:
            errors.append(f"❌ La lista '{key}' en '{section}' está vacía.")

    location = config.get("search", {}).get("location")
    if isinstance(location, list) and len(location) == 0:
        errors.append("❌ La lista 'location' en 'search' está vacía.")

    # Validate CV path exists
    cv_path = config.get("candidate", {}).get("cv_path", "")
    resolved_cv = parse_config_path(cv_path)
    if not os.path.exists(resolved_cv):
        errors.append(f"❌ No se encontró el CV en la ruta: '{resolved_cv}' (original: '{cv_path}')")
    else:
        logger.info(f"CV validado: {resolved_cv}")

    if errors:
        logger.error("Errores de validación en config.yaml:")
        for err in errors:
            logger.error(err)
    else:
        logger.info("✅ Configuración validada correctamente.")

    return errors


# ----------------------------------------------------------------------------
# Búsqueda
# ----------------------------------------------------------------------------


def _google_search_safe(query: str, max_results: int = 10) -> List[str]:
    """Wrapper sobre googlesearch con manejo de 429 y backoff exponencial.
    
    Uses jittered sleep to make timing less predictable for Google's rate limits.
    """
    MAX_RETRIES = 4
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            # Random sleep interval within the library
            sleep_interval = random.uniform(3.0, 6.0)
            results = list(search(query, num_results=max_results, lang="es",
                                  sleep_interval=sleep_interval))
            logger.info(f"[Búsqueda Google] Query: '{query[:50]}...' → {len(results)} resultados")
            return results
        except Exception as e:
            err_str = str(e)
            if "429" in err_str or "Too Many Requests" in err_str:
                wait = 60 * attempt  # 60s, 120s, 180s, 240s
                logger.warning(f"Google 429 (intento {attempt}/{MAX_RETRIES}). Esperando {wait}s antes de reintentar…")
                time.sleep(wait)
            else:
                logger.warning(f"Error en búsqueda Google: {e}")
                return []
    logger.error("Google bloqueó las búsquedas repetidamente. Omitiendo esta consulta.")
    return []


def search_ats_offers(keywords: str, location: str, max_results: int = 10) -> List[Dict[str, str]]:
    """Busca ofertas directamente alojadas en ATS públicos (Lever, Greenhouse, Workable, etc.)."""
    offers = []
    ats_domains = "site:lever.co OR site:greenhouse.io OR site:workable.com OR site:join.com OR site:personio.de"
    query = f'"{keywords}" "{location}" ({ats_domains})'

    logger.info(f"[Búsqueda ATS] Consultando: {query}")
    jittered_sleep(min_s=10, max_s=25)
    for url in _google_search_safe(query, max_results):
        domain = url.split("/")[2] if len(url.split("/")) > 2 else url
        offers.append({
            "source": "ATS / Public Job Board",
            "url": url,
            "domain": domain,
        })

    return offers


def search_hidden_market_companies(sector_keywords: str, location: str, max_results: int = 10) -> List[Dict[str, str]]:
    """Busca páginas corporativas del sector para candidaturas espontáneas (Mercado Oculto)."""
    companies = []
    query = (
        f'"{sector_keywords}" "{location}" '
        '("trabaja con nosotros" OR "únete al equipo" OR "careers" OR "contact") '
        "-site:linkedin.com -site:infojobs.net -site:indeed.com"
    )

    logger.info(f"[Mercado Oculto] Buscando: {query}")
    jittered_sleep(min_s=10, max_s=25)
    for url in _google_search_safe(query, max_results):
        domain = url.split("/")[2] if len(url.split("/")) > 2 else url
        companies.append({
            "source": "Hidden Market (Spontaneous)",
            "url": url,
            "domain": domain,
        })

    return companies


# ----------------------------------------------------------------------------
# Utilidades HTTP
# ----------------------------------------------------------------------------


def fetch_url(url: str, timeout: int = 7, max_retries: int = 3) -> Optional[str]:
    """Realiza una petición HTTP con User-Agent de navegador moderno.
    
    Reintenta hasta max_retries veces con backoff exponencial ante errores
    temporales (timeout, connection error, 429, etc.).
    
    Respecta la cabecera Retry-After si el servidor la proporciona (código 429).
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/122.0.0.0 Safari/537.36"
        )
    }
    for attempt in range(1, max_retries + 1):
        try:
            response = requests.get(url, headers=headers, timeout=timeout)
            # Respetar cabecera Retry-After para 429
            if response.status_code == 429:
                retry_after = response.headers.get("Retry-After")
                if retry_after:
                    wait = int(retry_after)
                    logger.warning(f"HTTP 429 en {url}. Servidor sugiere esperar {wait}s.")
                else:
                    wait = 30 * attempt  # 30s, 60s, 90s
                    logger.warning(f"HTTP 429 en {url}. Esperando {wait}s… (intento {attempt}/{max_retries})")
                time.sleep(wait)
                continue
            if response.status_code == 200:
                return response.text
            # No reintentar en otros errores permanentes (4xx, excepto 429)
            if 400 <= response.status_code < 500:
                logger.debug(f"Error permanente {response.status_code} en {url}. No reintentando.")
                return None
        except requests.exceptions.Timeout:
            wait = 2 ** attempt  # 2s, 4s, 8s
            logger.warning(f"Timeout para {url} (intento {attempt}/{max_retries}). Reintentando en {wait}s…")
            time.sleep(wait)
        except requests.exceptions.ConnectionError:
            wait = 2 ** attempt
            logger.warning(f"Error de conexión para {url} (intento {attempt}/{max_retries}). Reintentando en {wait}s…")
            time.sleep(wait)
        except Exception as e:
            logger.error(f"Error inesperado para {url}: {e}")
            return None
    logger.error(f"Todos los intentos fallaron para {url}")
    return None


# ----------------------------------------------------------------------------
# Extracción de emails
# ----------------------------------------------------------------------------


def extract_emails_from_html(html_content: str) -> List[str]:
    """Extrae y limpia correos electrónicos del contenido HTML.
    
    Returns:
        List[str]: Lista de emails únicos encontrados.
    """
    if not html_content:
        return []

    emails_found = set()
    soup = BeautifulSoup(html_content, "html.parser")

    # 1. Búsqueda por expresión regular en texto
    email_pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
    for email in re.findall(email_pattern, soup.get_text()):
        email_clean = email.strip().lower()
        # Filtrar extensiones de archivo incrustadas en texto
        if not email_clean.endswith(('.png', '.jpg', '.jpeg', '.svg', '.webp', '.css', '.js')):
            # Validar email y filtrar dominios genéricos
            if is_valid_email(email_clean):
                emails_found.add(email_clean)

    # 2. Búsqueda en enlaces mailto:
    for a_tag in soup.find_all('a', href=True):
        href = a_tag['href'].strip()
        if href.startswith('mailto:'):
            clean_email = href.replace('mailto:', '').split('?')[0].strip().lower()
            if clean_email and '@' in clean_email:
                if is_valid_email(clean_email):
                    emails_found.add(clean_email)

    logger.debug(f"extract_emails_from_html encontró {len(emails_found)} emails")
    return list(emails_found)


def extract_emails_with_subpages(base_url: str) -> List[str]:
    """Intenta extraer emails de la página principal y de subpáginas de contacto/careers."""
    html = fetch_url(base_url)
    emails = extract_emails_from_html(html) if html else []
    if emails:
        logger.debug(f"Found emails on main page for {base_url}")
        return emails

    parsed_domain = (
        base_url.split("/")[0] + "//" + base_url.split("/")[2]
        if len(base_url.split("/")) > 2
        else base_url
    )
    candidate_paths = ["/contacto", "/contact", "/careers", "/trabaja-con-nosotros", "/join-us"]

    for path in candidate_paths:
        target = parsed_domain + path
        sub_html = fetch_url(target, timeout=4)
        if sub_html:
            found = extract_emails_from_html(sub_html)
            if found:
                emails.extend(found)
                logger.debug(f"Found emails on subpage {target}")
                break

    # Filtrar prioridad: preferir correos con keywords de RRHH/empleo
    target_emails = [e for e in emails if any(k in e for k in PRIORITY_KEYWORDS)]
    if not target_emails and emails:
        target_emails = emails[:1]  # Si no hay prioritarios, tomar el primero

    # Filtrar emails genéricos
    filtered = [e for e in target_emails if not any(g in e for g in ["@gmail.com", "@outlook.com"])]
    if filtered:
        logger.debug(f"Filtered to {len(filtered)} non-generic emails")
    return filtered if filtered else list(set(emails))


# ----------------------------------------------------------------------------
# Generación y envío de correo
# ----------------------------------------------------------------------------


def load_email_template(template_name: str = "default") -> str:
    """Carga una plantilla de carta de presentación.
    
    Busca plantillas en el directorio del proyecto. Soporta plantillas nombradas
    o usa la plantilla por defecto incrustada.
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    template_dir = os.path.join(script_dir, "templates")
    
    # Plantilla por defecto incrustada si no existen archivos de plantilla
    default_template = f"""Estimado equipo de {{clean_company}},

Mi nombre es {{candidate_name}} y me dirijo a ustedes en calidad de {{role_title}}.

Sigo con gran interés el trabajo y proyectos que desarrollan en {{clean_company}} y considero que mi perfil técnico y experiencia pueden integrarse aportando valor inmediato a sus equipos y objetivos de negocio.

Adjunto a este correo mi Currículum Vitae en formato PDF, donde detallo mi stack tecnológico, proyectos y trayectoria profesional.

Agradezco de antemano su atención y quedo a su entera disposición para ampliar cualquier información o mantener una entrevista cuando resulte oportuno.

Un cordial saludo,

{{candidate_name}}
"""
    
    if template_name == "default" and not os.path.exists(template_dir):
        logger.debug("Usando plantilla por defecto incrustada")
        return default_template
    
    if os.path.exists(template_dir):
        template_file = os.path.join(template_dir, f"{template_name}.txt")
        if os.path.exists(template_file):
            with open(template_file, "r", encoding="utf-8") as f:
                logger.info(f"Cargando plantilla: {template_file}")
                return f.read()
    
    logger.warning(f"Plantilla '{template_name}' no encontrada, usando por defecto")
    return default_template


def generate_email_body(candidate_name: str, role_title: str, company_name: str, 
                        template_name: str = "default") -> str:
    """Genera la carta de presentación personalizada para la candidatura.
    
    Usa una plantilla configurable o la por defecto.
    """
    clean_company = company_name.replace("www.", "").split(".")[0].capitalize()
    template = load_email_template(template_name)
    
    body = template.replace("{{clean_company}}", clean_company)
    body = body.replace("{{candidate_name}}", candidate_name)
    body = body.replace("{{role_title}}", role_title)
    
    logger.debug(f"Generated email body for {candidate_name} at {company_name}")
    return body


def send_application(smtp_cfg: dict, candidate_cfg: dict, target_email: str, 
                     company_name: str, cv_path: str, dry_run: bool = True,
                     template_name: str = "default") -> Tuple[bool, str]:
    """Envía el correo electrónico con el CV adjunto o simula el envío si dry_run está activo.
    
    Returns:
        tuple[bool, str]: (éxito, estado_para_log)
            estado puede ser: 'enviado', 'fallido', 'simulado'
    """
    subject = f"Candidatura: {candidate_cfg['role_title']} - {candidate_cfg['name']}"
    body = generate_email_body(
        candidate_cfg["name"], candidate_cfg["role_title"], company_name, 
        template_name
    )
    
    if dry_run:
        logger.info(f"[DRY RUN] Simulando envío a: {target_email}")
        logger.info(f"📬 Para: {target_email}")
        logger.info(f"🏢 Empresa / Dominio: {company_name}")
        logger.info(f"📝 Asunto: {subject}")
        logger.info("-" * 50)
        logger.info("📄 Contenido del correo:\n" + body)
        logger.info("=" * 50 + "\n")
        return True, "simulado"

    # Comprobar que existe el archivo del CV
    if not os.path.exists(cv_path):
        logger.error(f"No se encontró el archivo del currículum: '{cv_path}'")
        return False, "fallido"

    # Construir mensaje MIME
    msg = MIMEMultipart()
    msg['From'] = smtp_cfg['user']
    msg['To'] = target_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain', 'utf-8'))

    # Adjuntar PDF
    try:
        with open(cv_path, "rb") as f:
            attach = MIMEApplication(f.read(), _subtype="pdf")
            attach.add_header('Content-Disposition', 'attachment', filename=os.path.basename(cv_path))
            msg.attach(attach)
        logger.debug(f"CV adjunto: {os.path.basename(cv_path)}")
    except Exception as e:
        logger.error(f"Error al adjuntar CV: {e}")
        return False, "fallido"

    # Conectar y enviar vía SMTP
    try:
        server = smtplib.SMTP(smtp_cfg['server'], smtp_cfg['port'])
        server.starttls()
        server.login(smtp_cfg['user'], smtp_cfg['password'])
        server.sendmail(smtp_cfg['user'], target_email, msg.as_string())
        server.quit()
        logger.info(f"✅ [ENVIADO] Correo enviado exitosamente a: {target_email}")
        return True, "enviado"
    except Exception as e:
        logger.error(f"❌ [FALLO] Error al enviar a {target_email}: {e}")
        return False, "fallido"


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------


def parse_arguments() -> argparse.Namespace:
    """Analiza los argumentos de línea de comandos."""
    parser = argparse.ArgumentParser(
        description="Job Hunter - Automatizador de candidaturas y mercado oculto"
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Modo simulación: no envía correos reales, solo muestra en terminal"
    )
    parser.add_argument(
        "--max-emails", type=int, default=None,
        help="Número máximo de correos a procesar en esta ejecución"
    )
    parser.add_argument(
        "--template", type=str, default="default",
        help="Nombre de la plantilla de carta para usar (archivos en /templates/)"
    )
    parser.add_argument(
        "--update-config", action="store_true",
        help="Actualizar solo la configuración y salir"
    )
    parser.add_argument(
        "--version", action="version", version="Job Hunter 2.0"
    )
    return parser.parse_args()


def main():
    print("==================================================")
    print("🤖 JOB HUNTER - Automatizador de Candidaturas")
    print("==================================================")

    # Parsear argumentos
    args = parse_arguments()
    dry_run = args.dry_run
    max_emails = args.max_emails
    template_name = args.template

    # Cargar configuración
    try:
        config = load_config("config.yaml")
    except FileNotFoundError as e:
        logger.error(e)
        logger.error("Copia config.yaml.example y configura tus datos antes de ejecutar.")
        return

    # Validar configuración
    errors = validate_config(config)
    if errors:
        logger.error("Configuración inválida. Corrige los errores antes de continuar.")
        return

    # Modo actualización rápida de config
    if args.update_config:
        logger.info("Modo actualización de configuración activado.")
        return

    history_file = "enviados_log.csv"

    # Cargar correos procesados anteriormente para evitar duplicados
    processed_emails = set()
    if os.path.exists(history_file):
        try:
            with open(history_file, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                processed_emails = {row[0] for row in reader if row}
            logger.info(f"Cargado historial: {len(processed_emails)} correos previos")
        except Exception as e:
            logger.warning(f"No se pudo leer el historial: {e}")

    # 🌐 Soporte para múltiples ubicaciones
    locations = config["search"].get("location", [])
    if isinstance(locations, str):
        locations = [locations]

    all_targets = []
    for kw in config["search"]["keywords"]:
        for location in locations:
            max_res = config["search"].get("max_results_per_query", 10)
            # 1. Búsqueda en ATS (ofertas públicas)
            all_targets.extend(search_ats_offers(kw, location, max_res))
            # 2. Búsqueda en mercado oculto (candidaturas espontáneas)
            all_targets.extend(search_hidden_market_companies(kw, location, max_res))

    logger.info(f"Total de enlaces candidatos recopilados: {len(all_targets)}")

    # Contadores para el resumen final
    stats = {
        "analizados": 0,
        "emails_encontrados": 0,
        "enviados": 0,
        "simulados": 0,
        "fallidos": 0,
        "omitidos": 0,
    }

    # Cabecera del CSV enriquecido (solo si es nuevo)
    csv_is_new = not os.path.exists(history_file) or os.path.getsize(history_file) == 0
    csv_headers = ["email", "dominio", "url", "fecha", "estado", "asunto", "smtp_resultado"]

    # Procesamiento y extracción
    emails_processed_this_run = 0
    for item in all_targets:
        if max_emails and emails_processed_this_run >= max_emails:
            logger.info(f"Límite máximo de {max_emails} correos alcanzado. Deteniendo ejecución.")
            break

        url = item["url"]
        domain = item["domain"]
        stats["analizados"] += 1
        logger.info(f"🌐 Analizando sitio: {url}")

        emails = extract_emails_with_subpages(url)

        if not emails:
            logger.info("   ℹ️ No se detectó email de contacto en esta página.")
            continue

        stats["emails_encontrados"] += len(emails)

        for email in emails:
            if email in processed_emails:
                logger.info(f"   ⏩ Correo ya procesado anteriormente: {email}")
                stats["omitidos"] += 1
                continue

            subject = f"Candidatura: {config['candidate']['role_title']} - {config['candidate']['name']}"
            success, status = send_application(
                smtp_cfg=config["smtp"],
                candidate_cfg=config["candidate"],
                target_email=email,
                company_name=domain,
                cv_path=config["candidate"]["cv_path"],
                dry_run=dry_run,
                template_name=template_name,
            )

            # Actualizar contadores
            if status == "enviado":
                stats["enviados"] += 1
            elif status == "simulado":
                stats["simulados"] += 1
            else:
                stats["fallidos"] += 1

            # 🗂️ MEJORA 2: Log enriquecido en CSV (éxito y fallos)
            with open(history_file, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                if csv_is_new:
                    writer.writerow(csv_headers)
                    csv_is_new = False
                writer.writerow([
                    email,
                    domain,
                    url,
                    time.strftime("%Y-%m-%d %H:%M:%S"),
                    status,
                    subject,
                    "ok" if success else "error",
                ])

            if success:
                processed_emails.add(email)

            # Contar emails procesados en este lote
            emails_processed_this_run += 1

            # Pausa de cortesía entre envíos (evitar baneos de IP o de servidor SMTP)
            jittered_sleep(min_s=2, max_s=5)

    # 📊 MEJORA 5: Resumen final
    print("\n" + "=" * 50)
    print("📊 RESUMEN DE LA EJECUCIÓN")
    print("=" * 50)
    print(f"  🌐 Sitios analizados   : {stats['analizados']}")
    print(f"  📧 Emails encontrados  : {stats['emails_encontrados']}")
    print(f"  ✅ Enviados con éxito  : {stats['enviados']}")
    print(f"  🟡 Simulados (dry_run) : {stats['simulados']}")
    print(f"  ❌ Fallidos            : {stats['fallidos']}")
    print(f"  ⏩ Omitidos (ya vistos): {stats['omitidos']}")
    print("=" * 50 + "\n")

    # Nota final si no se procesaron todos
    if max_emails and len(all_targets) > max_emails:
        logger.warning(f"Se procesaron {emails_processed_this_run} de {len(all_targets)} objetivos (límite activado).")


if __name__ == "__main__":
    main()