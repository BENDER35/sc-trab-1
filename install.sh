#!/usr/bin/env bash
# ============================================================================
#  Job Hunter — Instalador del entorno Python (Linux / macOS)
# ============================================================================
#
#  Crea un entorno virtual (venv), instala las dependencias del proyecto
#  (requirements.txt) y genera el lanzador run.sh.
#
#  Ubicación del entorno virtual — puedes elegir:
#    1) Esta carpeta (proyecto)   →  ./venv
#    2) Carpeta por defecto       →  ~/.job_hunter/venv
#    3) Cualquier otra ruta
#
#  USO:
#    bash install.sh               Modo interactivo con menú
#    bash install.sh --here        Crea el venv en la carpeta del proyecto
#    bash install.sh --default    Crea el venv en ~/.job_hunter/venv
#    bash install.sh --path RUTA  Crea el venv en RUTA (admite ~)
#    bash install.sh --update     Actualiza las dependencias del entorno
#    bash install.sh --uninstall  Elimina el entorno virtual y el lanzador
#    bash install.sh -y           No pregunta (asume "sí" en todo)
#
#  Requisitos: Python 3.8 o superior. Si falta el módulo venv
#  (habitual en Debian/Ubuntu), el instalador ofrece instalarlo con apt.
# ============================================================================

set -euo pipefail

# --- Constantes -------------------------------------------------------------
VENV_NAME="venv"
DEFAULT_BASE="$HOME/.job_hunter"
LAUNCHER_NAME="job_hunter"     # nombre del comando global opcional
LOCAL_BIN="$HOME/.local/bin"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" >/dev/null 2>&1 && pwd)"
INFO_FILE="$SCRIPT_DIR/.install_info"

# --- Colores y registro -----------------------------------------------------
if [ -t 1 ]; then
    BOLD=$'\e[1m'; DIM=$'\e[2m'
    GREEN=$'\e[32m'; YELLOW=$'\e[33m'; RED=$'\e[31m'; CYAN=$'\e[36m'
    RESET=$'\e[0m'
else
    BOLD=""; DIM=""
    GREEN=""; YELLOW=""; RED=""; CYAN=""; RESET=""
fi

info()    { printf '%s\n' "${GREEN}✔${RESET} $*"; }
warn()    { printf '%s\n' "${YELLOW}⚠${RESET} $*"; }
error()   { printf '%s\n' "${RED}✖${RESET} $*" >&2; }
section() { printf '\n%s\n' "${BOLD}──── $* ────────────────────────────────────${RESET}"; }
die()     { error "$*"; exit 1; }

# ask "¿Pregunta? [S/n]" → devuelve 0 si el usuario responde que sí
ask() {
    local prompt="$1" reply
    if [ "$ASSUME_YES" = "true" ]; then
        printf '%s %s\n' "$prompt" "${DIM}(modo automático: sí)${RESET}"
        return 0
    fi
    read -r -p "$prompt " reply || die "No hay entrada disponible (usa -y para el modo automático)."
    reply="${reply:-y}"   # Intro = sí
    case "$reply" in
        [Yy]|[Yy]es|[Ss]|[Ss][Ii]) return 0 ;;
        *) return 1 ;;
    esac
}

usage() {
    cat <<'EOF'
Job Hunter — Instalador del entorno Python

USO:
    bash install.sh [OPCIONES]

OPCIONES:
    (sin opciones)   Menú interactivo para elegir la ubicación del entorno
    --here           Crear el entorno virtual en la carpeta del proyecto (./venv)
    --default        Crear el entorno virtual en la carpeta por defecto (~/.job_hunter/venv)
    --path RUTA      Crear el entorno virtual en RUTA (admite ~)
    --update         Actualizar las dependencias del entorno ya instalado
    --uninstall      Eliminar el entorno virtual, el lanzador y el comando global
    -y, --yes        Modo no interactivo: asume "sí" en todas las preguntas
    -h, --help        Mostrar esta ayuda

EJEMPLOS:
    bash install.sh                      # menú interactivo
    bash install.sh --here -y            # instalación automática en ./venv
    bash install.sh --default            # instalación en ~/.job_hunter/venv
    bash install.sh --path ~/entornos/jh # instalación en ~/entornos/jh
EOF
}

# ----------------------------------------------------------------------------
#  Requisitos previos
# ----------------------------------------------------------------------------
check_python() {
    section "Comprobando requisitos"

    if ! command -v python3 >/dev/null 2>&1; then
        die "python3 no está instalado.
  Instálalo con:  sudo apt install python3 python3-venv python3-pip
  (o el equivalente de tu distribución / macOS: xcode-select --install)"
    fi

    if ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' 2>/dev/null; then
        die "Se necesita Python 3.8 o superior. Versión detectada: $(python3 --version 2>&1)"
    fi
    info "Python detectado: $(python3 --version 2>&1)"

    # En Debian/Ubuntu el módulo venv/ensurepip viene en el paquete python3-venv
    if ! python3 -m venv --help >/dev/null 2>&1 || ! python3 -c 'import ensurepip' >/dev/null 2>&1; then
        warn "Falta el módulo 'venv' / 'ensurepip' de Python."
        if command -v apt-get >/dev/null 2>&1; then
            if ask "¿Instalar 'python3-venv' y 'python3-pip' con apt ahora? (pedirá tu contraseña) [S/n]"; then
                sudo apt-get update || die "No se pudo ejecutar 'apt-get update'."
                sudo apt-get install -y python3-venv python3-pip \
                    || die "No se pudieron instalar los paquetes de Python."
            else
                die "Instálalos manualmente y vuelve a ejecutar el instalador:
  sudo apt install python3-venv python3-pip"
            fi
        else
            die "Tu sistema no usa apt. Instala el módulo 'venv' de Python con el
  gestor de paquetes de tu distribución (p. ej. python3-venv)."
        fi
    fi
}

# ----------------------------------------------------------------------------
#  Elección de la ubicación del entorno virtual
# ----------------------------------------------------------------------------
choose_target() {
    section "Ubicación del entorno virtual"
    echo
    echo "  ${BOLD}1)${RESET} Esta carpeta (proyecto)"
    echo "     ${CYAN}$SCRIPT_DIR/$VENV_NAME${RESET}"
    echo "     ${DIM}Todo queda dentro del proyecto: fácil de copiar, mover o borrar.${RESET}"
    echo
    echo "  ${BOLD}2)${RESET} Carpeta por defecto"
    echo "     ${CYAN}$DEFAULT_BASE/$VENV_NAME${RESET}"
    echo "     ${DIM}Fuera del proyecto: útil si mueves o compartes la carpeta del script.${RESET}"
    echo
    echo "  ${BOLD}3)${RESET} Otra ruta personalizada (el entorno se creará ahí)"
    echo
    local choice custom
    read -r -p "Selecciona una opción [1-3] (Intro = 1): " choice || choice=""
    case "${choice:-1}" in
        1) VENV_PATH="$SCRIPT_DIR/$VENV_NAME" ;;
        2) VENV_PATH="$DEFAULT_BASE/$VENV_NAME" ;;
        3)
            read -r -p "Ruta del entorno virtual (p. ej. ~/entornos/job_hunter): " custom || custom=""
            [ -n "$custom" ] || die "No se introdujo ninguna ruta."
            VENV_PATH="${custom/#\~/$HOME}"
            ;;
        *) warn "Opción no válida; se usará esta carpeta."
           VENV_PATH="$SCRIPT_DIR/$VENV_NAME" ;;
    esac
}

validate_venv_path() {
    if [ -e "$VENV_PATH" ] && [ ! -d "$VENV_PATH" ]; then
        die "La ruta '$VENV_PATH' existe y no es una carpeta."
    fi
    if [ -d "$VENV_PATH" ] && [ -f "$VENV_PATH/pyvenv.cfg" ]; then
        EXISTING_VENV="true"
    elif [ -d "$VENV_PATH" ] && [ -n "$(ls -A "$VENV_PATH" 2>/dev/null)" ]; then
        die "La carpeta '$VENV_PATH' existe, no está vacía y no parece un entorno
  virtual. Elige otra ubicación para no perder datos."
    fi

    local parent
    parent="$(dirname "$VENV_PATH")"
    if [ ! -d "$parent" ]; then
        ask "La carpeta '$parent' no existe. ¿Crearla? [S/n]" || die "Cancelado por el usuario."
        mkdir -p "$parent"
    fi
    [ -w "$parent" ] || die "No tienes permisos de escritura en: $parent"
}

# ----------------------------------------------------------------------------
#  Instalación
# ----------------------------------------------------------------------------
install_dependencies() {
    section "Instalando dependencias (requirements.txt)"
    local pip_bin="$VENV_PATH/bin/pip"
    [ -x "$pip_bin" ] || die "No se encontró pip dentro del entorno ($pip_bin)."
    info "Actualizando pip…"
    "$pip_bin" install --upgrade pip \
        || die "No se pudo actualizar pip. Comprueba tu conexión a internet."
    info "Instalando dependencias…"
    "$pip_bin" install -r "$SCRIPT_DIR/requirements.txt" \
        || die "No se pudieron instalar las dependencias. Comprueba tu conexión a internet."
    info "Dependencias instaladas correctamente."
}

install_environment() {
    section "Creando el entorno virtual"

    if [ "${EXISTING_VENV:-false}" = "true" ]; then
        echo "Ya existe un entorno virtual en: ${CYAN}$VENV_PATH${RESET}"
        local action
        if [ "$ASSUME_YES" = "true" ]; then
            action="1"
        else
            echo
            echo "  ${BOLD}1)${RESET} Actualizar dependencias (conserva el entorno)"
            echo "  ${BOLD}2)${RESET} Eliminar el entorno y crearlo de nuevo"
            echo "  ${BOLD}3)${RESET} Cancelar"
            read -r -p "¿Qué quieres hacer? [1-3] (Intro = 1): " action || action=""
            action="${action:-1}"
        fi
        case "$action" in
            1) install_dependencies; return ;;
            2) ask "¿Seguro que quieres borrar '$VENV_PATH'? [S/n]" || die "Cancelado por el usuario."
               rm -rf "$VENV_PATH"
               info "Entorno anterior eliminado." ;;
            *) die "Cancelado por el usuario." ;;
        esac
    fi

    python3 -m venv "$VENV_PATH" || die "No se pudo crear el entorno virtual en '$VENV_PATH'."
    info "Entorno virtual creado: $VENV_PATH"
    install_dependencies
}

create_launcher() {
    section "Creando el lanzador run.sh"
    cat > "$SCRIPT_DIR/run.sh" <<EOF
#!/usr/bin/env bash
# ============================================================================
#  Lanzador de Job Hunter — generado automáticamente por install.sh
#  Entorno virtual usado: $VENV_PATH
#
#  Uso:  ./run.sh
# ============================================================================
cd "$SCRIPT_DIR" || exit 1
exec "$VENV_PATH/bin/python3" "$SCRIPT_DIR/job_hunter.py" "\$@"
EOF
    chmod +x "$SCRIPT_DIR/run.sh"
    info "Lanzador creado: $SCRIPT_DIR/run.sh"
}

maybe_install_global_command() {
    section "Comando global (opcional)"
    if ask "¿Crear el comando '${LAUNCHER_NAME}' en $LOCAL_BIN para lanzarlo desde cualquier carpeta? [S/n]"; then
        mkdir -p "$LOCAL_BIN"
        ln -sf "$SCRIPT_DIR/run.sh" "$LOCAL_BIN/$LAUNCHER_NAME"
        if case ":$PATH:" in *":$LOCAL_BIN:"*) true ;; *) false ;; esac; then
            info "Comando global disponible: ${LAUNCHER_NAME}"
        else
            warn "$LOCAL_BIN no está en tu PATH. Actívalo ejecutando:"
            echo "    echo 'export PATH=\"$LOCAL_BIN:\$PATH\"' >> ~/.bashrc && source ~/.bashrc"
        fi
    else
        info "Puedes lanzar el programa siempre con: $SCRIPT_DIR/run.sh"
    fi
}

save_info() {
    cat > "$INFO_FILE" <<EOF
# Registro generado automáticamente por install.sh (puedes borrarlo sin problema).
VENV_PATH=$VENV_PATH
CREATED=$(date '+%Y-%m-%d %H:%M:%S')
PYTHON=$("$VENV_PATH/bin/python3" --version 2>&1)
EOF
}

print_final_instructions() {
    cat <<EOF

${GREEN}${BOLD}🎉 ¡Instalación completada!${RESET}

   Entorno virtual : ${CYAN}$VENV_PATH${RESET}
   Lanzador        : ${CYAN}$SCRIPT_DIR/run.sh${RESET}

${BOLD}Siguientes pasos${RESET}
   1. Revisa y edita ${BOLD}config.yaml${RESET} (CV, SMTP, palabras clave).
   2. Para una primera prueba, deja ${BOLD}dry_run: true${RESET} (no envía correos reales).
   3. Ejecuta el programa:

        ${GREEN}cd "$SCRIPT_DIR" && ./run.sh${RESET}

${DIM}Otras utilidades del instalador:
   bash install.sh --update      → actualizar dependencias
   bash install.sh --uninstall   → eliminar el entorno virtual${RESET}
EOF
}

# ----------------------------------------------------------------------------
#  Actualizar / desinstalar
# ----------------------------------------------------------------------------
find_existing_venv() {
    if [ -f "$INFO_FILE" ]; then
        VENV_PATH="$(sed -n 's/^VENV_PATH=//p' "$INFO_FILE" | tail -n 1)"
        if [ -n "${VENV_PATH:-}" ] && [ -f "$VENV_PATH/pyvenv.cfg" ]; then
            return 0
        fi
        warn "El registro apunta a un entorno que ya no existe; buscando en ubicaciones habituales…"
    fi
    if [ -f "$SCRIPT_DIR/$VENV_NAME/pyvenv.cfg" ]; then
        VENV_PATH="$SCRIPT_DIR/$VENV_NAME"
    elif [ -f "$DEFAULT_BASE/$VENV_NAME/pyvenv.cfg" ]; then
        VENV_PATH="$DEFAULT_BASE/$VENV_NAME"
    else
        return 1
    fi
}

update_mode() {
    if ! find_existing_venv; then
        die "No se encontró ningún entorno instalado. Ejecuta antes: bash install.sh"
    fi
    section "Actualizando entorno: $VENV_PATH"
    install_dependencies
    create_launcher
    info "Entorno actualizado."
}

uninstall_mode() {
    if ! find_existing_venv; then
        die "No hay nada que desinstalar (no se encontró ningún entorno virtual)."
    fi
    section "Desinstalación"
    echo
    echo "  Se eliminará el entorno virtual : ${CYAN}$VENV_PATH${RESET}"
    echo "  Se eliminará el lanzador         : ${CYAN}$SCRIPT_DIR/run.sh${RESET}"
    if [ -L "$LOCAL_BIN/$LAUNCHER_NAME" ]; then
        echo "  Se eliminará el comando global   : ${CYAN}$LOCAL_BIN/$LAUNCHER_NAME${RESET}"
    fi
    echo
    echo "  ${DIM}config.yaml, el código y los logs (enviados_log.csv) NO se tocan.${RESET}"
    echo
    if ask "¿Continuar con la desinstalación? [S/n]"; then
        rm -rf "$VENV_PATH"
        rm -f "$SCRIPT_DIR/run.sh"
        if [ -L "$LOCAL_BIN/$LAUNCHER_NAME" ]; then
            rm -f "$LOCAL_BIN/$LAUNCHER_NAME"
        fi
        rm -f "$INFO_FILE"
        # Si la carpeta contenedora quedó vacía (y no es la del proyecto), se elimina
        local parent
        parent="$(dirname "$VENV_PATH")"
        if [ "$parent" != "$SCRIPT_DIR" ] && [ -d "$parent" ] && [ -z "$(ls -A "$parent" 2>/dev/null)" ]; then
            rmdir "$parent"
        fi
        info "Entorno desinstalado. Tu configuración y tu historial siguen intactos."
    else
        die "Cancelado por el usuario."
    fi
}

# ----------------------------------------------------------------------------
#  Programa principal
# ----------------------------------------------------------------------------
main() {
    echo
    echo "${BOLD}${CYAN}======================================================${RESET}"
    echo "${BOLD}${CYAN}   🤖  Job Hunter — Instalador del entorno Python${RESET}"
    echo "${BOLD}${CYAN}======================================================${RESET}"

    case "$MODE" in
        uninstall) uninstall_mode; exit 0 ;;
        update)    update_mode;    exit 0 ;;
    esac

    if [ "$MODE" = "interactive" ] && [ ! -t 0 ]; then
        die "No hay terminal interactiva. Indica la ubicación con --here, --default o
  --path RUTA (o añade -y para el modo automático). Ejecuta --help para ver la ayuda."
    fi

    check_python

    case "$MODE" in
        interactive) choose_target ;;
        here)        VENV_PATH="$SCRIPT_DIR/$VENV_NAME" ;;
        default)     VENV_PATH="$DEFAULT_BASE/$VENV_NAME" ;;
        custom)      VENV_PATH="${CUSTOM_PATH/#\~/$HOME}" ;;
    esac

    validate_venv_path
    install_environment
    create_launcher
    maybe_install_global_command
    save_info
    print_final_instructions
}

# --- Parseo de argumentos ----------------------------------------------------
MODE="interactive"
CUSTOM_PATH=""
ASSUME_YES="false"

while [ $# -gt 0 ]; do
    case "$1" in
        --here)      MODE="here" ;;
        --default)   MODE="default" ;;
        --path)
            MODE="custom"
            [ $# -ge 2 ] || die "La opción --path necesita una ruta: --path /ruta/entorno"
            CUSTOM_PATH="$2"
            shift
            ;;
        --update)    MODE="update" ;;
        --uninstall) MODE="uninstall" ;;
        -y|--yes)    ASSUME_YES="true" ;;
        -h|--help)   usage; exit 0 ;;
        *)           error "Opción desconocida: $1"; echo; usage; exit 1 ;;
    esac
    shift
done

main
