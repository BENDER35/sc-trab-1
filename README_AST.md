# 🤖 Job Hunter — Automatizador de Candidaturas y Mercado Oculto

[Español](README.md) · [English](README_EN.md) · [Bable/Asturianu](README_AST.md) · [Guía ES](GUIA_DIDACTICA.md) · [Guía EN](GUIA_DIDACTICA_EN.md) · [Guía AST](GUIA_DIDACTICA_AST.md)

> Documentación en castellán, inglés y bable/asturianu.

## Descripción

script en Python diseñado pa rastrear ofertas públicas en portales ATS (Lever, Greenhouse, Workable, etc.) y oportunidades en l’ mercado oculto (candidaturas espontáneas a empresas del sector), extrayendo correos de contacto y enviando tu currículum de forma personalizada.

## Ficheros principales

- `install.sh`
- `job_hunter.py`


## Requisitos

- Git y un terminal con Bash (Linux, macOS o WSL).
- Python 3 o PowerShell, según el script.
- Permisos d’execución: `chmod +x *.sh`.

## Instalación

```bash
git clone https://github.com/BENDER35/sc-trab-1.git
cd sc-trab-1
chmod +x *.sh scripts/*.sh 2>/dev/null || true
```

## Usu

```bash
bash install.sh
bash install.sh --here      # entorno en ./venv
bash install.sh --default   # entorno en ~/.job_hunter/venv
bash install.sh --path ~/entornos/job_hunter   # entorno en la ruta indicada
bash install.sh -y          # asume "sí" en todas las preguntas
```

Usa siempres `--help` pa ver les opciones reales.

## Espeyu automáticu

Sincronización bidireccional GitHub ↔ GitLab con GitHub Actions y GitLab CI. Los tokens guárden(se) como secretos (`GITLAB_TOKEN` en GitHub, `GH_TOKEN` en GitLab).

- GitHub: `BENDER35/sc-trab-1`
- GitLab: `BENDER35/sc-trab-1`

Pa forzar una sincronización manual, executa `scripts/mirror-to-gitlab.sh` o `scripts/mirror-to-github.sh`.

## Llicencia

Mira el ficheru `LICENSE` del repositoriu.
