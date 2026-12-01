# 🤖 Job Hunter — Job Application & Hidden Market Automation Bot

A Python script designed to scrape public job postings from ATS portals (Lever, Greenhouse, Workable, etc.) and opportunities in the **hidden job market** (spontaneous applications to companies in your sector), extracting contact emails and sending your résumé in a personalized way.

---

## 🌍 Languages / Idiomas

| Document | Language |
|---|---|
| [README_EN.md](README_EN.md) | English (this file) |
| [README.md](README.md) | Español |
| [GUIA_DIDACTICA_EN.md](GUIA_DIDACTICA_EN.md) | 📚 Didactic guide (English) |
| [GUIA_DIDACTICA.md](GUIA_DIDACTICA.md) | 📚 Guía didáctica (Español) |

---

## 📁 Project Files

| File | Description |
|---|---|
| [job_hunter.py](job_hunter.py) | Main script: search, extraction and application sending. |
| [config.yaml](config.yaml) | Configuration (personal data, SMTP, keywords). |
| [requirements.txt](requirements.txt) | Required libraries. |
| [install.sh](install.sh) | ⭐ Python environment installer (interactive or via flags). |
| `run.sh` | Launcher, generated automatically by the installer. |
| `enviados_log.csv` | Automatically generated history to avoid duplicate sends. |

---

## ⚙️ 1. Installation

### Requirements

* **Python 3.8** or higher.
* Linux or macOS. On Windows, use WSL, Git Bash or the [manual installation](#option-b--manual-installation).

### Option A — Automatic installer (recommended)

```bash
bash install.sh
```

The installer checks Python, creates the **virtual environment**, installs the dependencies and generates the `run.sh` launcher. It lets you choose where to create the environment:

| Option | Path | When to choose it? |
|---|---|---|
| **1) This folder** | `./venv` | Everything stays inside the project: easy to copy, move or delete. Ideal for development. |
| **2) Default folder** | `~/.job_hunter/venv` | The environment lives outside the project: useful if you move or share the script folder. |
| **3) Custom path** | Anywhere you choose | If you already have a folder for your virtual environments. |

It can also be used non-interactively:

```bash
bash install.sh --here      # environment in ./venv
bash install.sh --default   # environment in ~/.job_hunter/venv
bash install.sh --path ~/envs/job_hunter    # environment in the given path
bash install.sh -y          # assume "yes" to every question
```

> 💡 The installer also offers to create the **global command** `job_hunter` in `~/.local/bin` so you can launch the program from any folder.

Other installer utilities:

```bash
bash install.sh --update      # update the environment dependencies
bash install.sh --uninstall   # remove the virtual environment (keeps config and logs)
```

### Option B — Manual installation

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

> On Debian/Ubuntu, if `venv` fails: `sudo apt install python3-venv python3-pip`.
> On Windows: `py -m venv venv` and activate with `venv\Scripts\activate`.

---

## 🛠️ 2. Configuration (`config.yaml`)

Edit the [config.yaml](config.yaml) file:

1. **Place your résumé (PDF)** in this folder (e.g. `cv.pdf`) and check its path in `cv_path`.
2. **Set up your SMTP email**:
   * For **Gmail**: enable two-step verification and create an **"App Password"** from [your Google account](https://myaccount.google.com/apppasswords).
3. **Adjust your keywords and location**:
   * Keywords (`keywords`): desired positions or technologies.
   * Location (`location`): a single string or a list of countries/cities.
4. **Simulation mode (`dry_run`)**:
   * Keep it as `true` to test **without sending real emails**.
   * Change it to `false` when you are ready for real sending.

> ⚠️ **Security**: `config.yaml` contains SMTP credentials in plain text. Do not upload it to public repositories and, if you share it, delete the app password first.

---

## 🚀 3. Execution

With the installer (no activation needed):

```bash
./run.sh          # from the project folder
job_hunter        # if you created the global command
```

Manually:

```bash
source venv/bin/activate
python3 job_hunter.py
```

The program:

1. Searches for offers in public ATS boards and corporate websites in your sector (hidden market).
2. Extracts contact emails from each page (and from subpages like `/contact`, `/careers`).
3. Sends (or simulates) the application with your CV attached.
4. Logs every send in `enviados_log.csv` to **avoid duplicates** in future runs.

At the end it prints a **summary**: sites analyzed, emails found, sent, simulated, failed and skipped.

---

## 📚 More documentation

* [Didactic guide (English)](GUIA_DIDACTICA_EN.md) — concepts, code walkthrough, exercises and FAQ.
* [README en español](README.md) · [Guía didáctica (Español)](GUIA_DIDACTICA.md)

## ⚠️ Responsible use

This tool automates email sending. Use it wisely: run first tests with `dry_run: true`, respect the pauses the script applies between requests and sends, and avoid mass spam (it can damage your reputation as a candidate and may violate anti-spam laws in your country).

## Windows usage

- **WSL2 (recommended):** run `wsl --install`, open Ubuntu and use the `.sh` scripts as on Linux.
- **Native PowerShell:** the mirror scripts have `.ps1` versions in `scripts/`:

```powershell
$env:GITLAB_TOKEN = "your-gitlab-token"
.\scripts\mirror-to-gitlab.ps1
$env:GH_TOKEN = "your-github-token"
.\scripts\mirror-to-github.ps1
```

- If the main script is Bash-only, run it from WSL or Git Bash.


## Android usage

- **Termux (recommended):** install Termux from F-Droid, run `pkg update && pkg install git openssh`, then clone the repository with `git clone <url>`.
- **Termux mirror scripts:** available in `scripts/` with the `.termux.sh` suffix:

```bash
export GITLAB_TOKEN="your-gitlab-token"
./scripts/mirror-to-gitlab.termux.sh
export GH_TOKEN="your-github-token"
./scripts/mirror-to-github.termux.sh
```

- The original `.sh` scripts also work in Termux. If a tool needs a desktop environment, use `proot-distro install ubuntu`.


## Windows (.NET) version

The mirror is also implemented in C#/.NET 10 under `dotnet/MirrorNet`:

```powershell
cd dotnet\MirrorNet
dotnet publish -c Release -r win-x64 --self-contained false
$env:GITLAB_TOKEN = "your-gitlab-token"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=gitlab
$env:GH_TOKEN = "your-github-token"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=github
```

Target repositories are preconfigured in `mirror.json`; you can also pass `--repo=owner/name.git`.
