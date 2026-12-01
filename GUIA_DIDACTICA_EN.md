# 📚 Didactic Guide — Job Hunter

> Supporting material to **understand, install, use and modify** the *Job Hunter* project.
> Designed for students or people who want to learn Python applied to a real case: automated job search.

---

## Table of Contents

1. [Learning Objectives](#1-learning-objectives)
2. [Prior Concepts](#2-prior-concepts)
3. [Project Structure](#3-project-structure)
4. [Step-by-Step Installation](#4-step-by-step-installation)
5. [Step-by-Step Configuration](#5-step-by-step-configuration)
6. [First Run (Simulation Mode)](#6-first-run-simulation-mode)
7. [Code Anatomy](#7-code-anatomy)
8. [Full Execution Flow](#8-full-execution-flow)
9. [Responsible Use Best Practices](#9-responsible-use-best-practices)
10. [Proposed Exercises](#10-proposed-exercises)
11. [Troubleshooting (FAQ)](#11-troubleshooting-faq)
12. [Glossary](#12-glossary)
13. [Further Learning Resources](#13-further-learning-resources)

---

## 1. Learning Objectives

By the end of this guide you will be able to:

- **Create and use Python virtual environments** (`venv`) and understand why they are needed.
- Read and write **YAML configuration files**.
- Understand **web scraping** and apply it with `requests` + `BeautifulSoup`.
- Search the web programmatically using **search dorks**.
- Extract data from text using **regular expressions** (email addresses).
- Send email with Python: **SMTP, STARTTLS and MIME messages** with attachments.
- Understand real-world engineering patterns: **retry with backoff, rate limiting, simulation mode (dry run) and idempotency**.
- Modify and extend the project with the proposed exercises.

---

## 2. Prior Concepts

### 2.1 Virtual Environment (venv)

A **virtual environment** is an isolated copy of the Python interpreter with its own libraries. Imagine each project has its own toolbox: project A can use `requests 2.31` while project B uses `requests 3.0` without conflict.

- Created with `python3 -m venv <folder>`.
- Activated with `source <folder>/bin/activate` (Linux/macOS).
- Inside the environment, `pip install` installs libraries **only for that project**.
- The `requirements.txt` file is the "shopping list": what libraries are needed and their minimum version (`>=` means "this version or newer").

That's why the installer (`install.sh`) creates a venv before installing anything: it keeps your system clean and makes the project reproducible.

### 2.2 What is an ATS?

**ATS** stands for *Applicant Tracking System*: the software companies use to publish vacancies and manage candidates. Many use public platforms with their own URLs:

- Lever → `jobs.lever.co/company`
- Greenhouse → `boards.greenhouse.io/company`
- Workable → `applicants.workable.com/company`

Key insight: since these pages are public and indexed by Google, they can be found with searches like `site:lever.co "Python Developer"`. That's exactly what this script does.

### 2.3 The Hidden Job Market (hidden job market)

Much of hiring never gets published on job boards: positions are filled by referrals, networking, or spontaneous applications. The script's strategy: search sector corporate websites for *"trabaja con nosotros"* or *"careers"* sections, extract a contact email, and send a spontaneous application there.

### 2.4 Web Scraping

Consists of **downloading web pages and extracting information**. In this project:

- `requests` downloads the HTML (HTTP GET request).
- `BeautifulSoup` parses it (converts it into a navigable tree).
- A **regular expression** finds emails in the text.

> 🤝 **Scraping ethics**: the script's random pauses (`_random_sleep`) and retry waits exist to avoid overloading servers. Respect them.

### 2.5 Email with Python: SMTP and MIME

- **SMTP** is the protocol for sending email (`smtplib`).
- **STARTTLS** encrypts the connection on port 587 (`server.starttls()`).
- **MIME** is the message format with attachments: a `MIMEMultipart` message with text + the PDF résumé.
- Gmail no longer accepts your normal password: you need an **app password** (16 characters) generated after enabling two-step verification.

### 2.6 Idempotency and Logging (Logging)

A program is **idempotent** if running it multiple times produces the same result as running it once. Here it's achieved with `enviados_log.csv`: every sent email is recorded, and on the next run, already-processed emails are **skipped** (skipped counter).

### 2.7 Exponential Backoff and HTTP 429

- HTTP **429** = *"Too Many Requests"*: the server is limiting you (rate limit).
- **Exponential backoff**: when something fails, wait increasingly longer before retrying (2s, 4s, 8s…). This is a standard pattern in distributed systems and the script uses it in both Google searches and page downloads.

### 2.8 Dry Run (Simulation Mode)

A **dry run** executes the whole program **without real effects** (no emails sent) but showing what it *would do*. It's an essential technique for testing dangerous automations before releasing them to the real world. Here controlled by the `dry_run` flag in `config.yaml`.

---

## 3. Project Structure

```
sc_trab_1/
├── job_hunter.py      # The complete program (search → extraction → sending)
├── config.yaml        # YOUR configuration: data, SMTP, keywords, dry_run
├── requirements.txt   # Dependencies (requests, beautifulsoup4, pyyaml, googlesearch-python)
├── install.sh         # Python environment installer (interactive or via flags)
├── run.sh             # Launcher generated by install.sh (appears after installing)
├── README.md          # General documentation (Spanish)
├── README_EN.md       # General documentation (English)
├── GUIA_DIDACTICA.md      # This guide (Spanish)
├── GUIA_DIDACTICA_EN.md   # English guide
├── enviados_log.csv   # Automatically generated history to avoid duplicate sends
```

Plus, after installing you'll see:

- `venv/` (if you chose "this folder") or `~/.job_hunter/venv` (if you chose the default folder): the virtual environment.
- `.install_info`: internal installer record (where the venv is). Not necessary to touch.

---

## 4. Step-by-Step Installation

### 4.1 With the installer (recommended)

1. Open a terminal in the project folder and run:

   ```bash
   bash install.sh
   ```

2. The installer checks you have **Python ≥ 3.8** and the `venv` module. If missing, it offers to install it with `sudo apt install python3-venv python3-pip`.

3. It will ask **where to create the virtual environment**:

   | Option | Path | When to choose it? |
   |---|---|---|
   | **1) This folder** | `./venv` | Everything stays with the project: easy to copy, move or delete. Ideal for learning. |
   | **2) Default folder** | `~/.job_hunter/venv` | The environment lives outside the project: useful if you move or share the script folder. |
   | **3) Custom path** | Anywhere you choose | If you already have a folder for your virtual environments. |

   > 💡 **Which to pick?** To learn and experiment: **option 1**. If you plan to move/respaldar the project folder: **option 2**.

4. Installs updated `pip` and the libraries from `requirements.txt`.

5. Generates **`run.sh`** (the launcher) and, if you accept, the global command `job_hunter` in `~/.local/bin`.

Also usable non-interactively:

```bash
bash install.sh --here      # venv in ./venv
bash install.sh --default   # venv in ~/.job_hunter/venv
bash install.sh --path ~/envs/job_hunter   # venv in the given path
bash install.sh -y          # assume "yes" to every question
```

Other useful operations:

```bash
bash install.sh --update      # update/reinstall dependencies
bash install.sh --uninstall   # remove the virtual environment (keeps config and logs)
```

### 4.2 Manual (to understand what the installer does)

```bash
python3 -m venv venv          # 1. create the environment
source venv/bin/activate      # 2. activate it (you'll see "(venv)" in the prompt)
pip install --upgrade pip     # 3. update pip
pip install -r requirements.txt   # 4. install dependencies
python3 job_hunter.py        # 5. run the program
deactivate                    # 6. exit the environment when done
```

The installer doesn't do magic: it automates exactly these steps and remembers where the venv is so you can launch the program without activating anything (`./run.sh`).

### 4.3 Verification

```bash
./run.sh
```

If you see the `🚀 JOB HUNTER - Automatizador de Candidaturas` banner and the config validation, the installation is correct.

---

## 5. Step-by-Step Configuration

Edit `config.yaml` with your favorite editor (nano, VS Code…). Sections:

### 5.1 `smtp` — Your outgoing mail account

```yaml
smtp:
  server: "smtp.gmail.com"
  port: 587
  user: "tu_correo@gmail.com"
  password: "xxxx xxxx xxxx xxxx"
```

For Gmail:

1. Enable **two-step verification** in your Google account.
2. Go to <https://myaccount.google.com/apppasswords> and create an app password (16 characters).
3. Paste it in `password` (spaces don't matter).

For Outlook: `server: smtp-mail.outlook.com`, port 587, and normal password if you don't have 2FA active.

### 5.2 `candidate` — Your data

```yaml
candidate:
  name: "Your Name"
  role_title: "Target role"   # appears in the subject and the letter
  cv_path: "cv.pdf"                  # path to your CV (absolute or relative to the project folder)
```

> Check that the path exists. If `dry_run: false` and the CV is not found, the send is marked as **failed**.

### 5.3 `search` — Search criteria

```yaml
search:
  keywords:
    - "Python Developer"
    - "Backend Engineer"
  location:            # single value or list
    - "Spain"
    - "Madrid"
  max_results_per_query: 10
```

- `keywords`: each generates **2 searches** (ATS + hidden market). More keywords = more time and more 429 risk.
- `location`: accepts a single value or a list; the script iterates all keyword × location combinations.

### 5.4 `dry_run` — The safety switch

```yaml
dry_run: true    # SIMULATE everything: no real emails sent
dry_run: false   # send for real
```

> 🧪 **Golden rule**: first runs, always in `true`. Review the simulation and the log, and only when you're comfortable change to `false`.

---

## 6. First Run (Simulation Mode)

```bash
./run.sh
```

What you'll see and what it means:

```
🚀 JOB HUNTER - Automatizador de Candidaturas
✅ Configuración validada correctamente.     ← validate_config() checked config.yaml

🔍 [Búsqueda ATS] Consultando: "Python Developer" "Madrid" (site:lever.co OR ...) 
🕵️ [Mercado Oculto] Buscando: "Python Developer" "Madrid" ("trabaja con nosotros" OR ...)
📊 Total de enlaces candidatos recopilados: 24

🌐 Analizando sitio: https://jobs.lever.co/ejemplo
   ℹ️ No se detectó email de contacto en esta página.

🟡 [MODO SIMULACIÓN - DRY RUN]
📬 Para: jobs@empresa.com
🏢 Empresa / Dominio: empresa.com
📝 Asunto: Candidatura: Técnico de soporte - Your Name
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

Key points:

- **Pauses are normal**: between searches there are 10–25 s waits; between sends, 3 s. They prevent you from being blocked.
- **Skipped**: emails already in `enviados_log.csv` from a previous run.
- The `enviados_log.csv` columns: `email, dominio, url, fecha, estado, asunto, smtp_resultado`, with states `enviado`, `fallido` or `simulado`.

If the final summary convinces you, change `dry_run: false` and run again. Already-simulated emails **won't be re-sent** (they're logged with state `simulated`). Note: in the current implementation only successfully sent ones are added to the processed set, so a `simulated` may count as skipped in the next run only if its delivery resulted "success". You can observe that detail in the code (`if success: processed_emails.add(email)`).

> ⚠️ Security note: don't delete `enviados_log.csv` lightly: it's your **anti-duplication base**. If you delete it, the script may re-send to the same emails.

---

## 7. Code Anatomy

`job_hunter.py` is organized in blocks. Function map:

| Function | What it does | Concepts it practices |
|---|---|---|
| `load_config()` | Reads `config.yaml` with `yaml.safe_load`. | YAML, files |
| `validate_config()` | Checks required fields and placeholder values (`PLACEHOLDER_VALUES`). | Input validation |
| `_google_search_safe()` | Wraps `googlesearch` with retries if Google returns 429 (60·n second waits). | Error handling, backoff |
| `search_ats_offers()` | Builds the query with `site:lever.co OR site:greenhouse.io …` | Search dorks |
| `search_hidden_market_companies()` | Hidden market query with exclusions `-site:linkedin.com …` | Boolean searches |
| `_random_sleep()` | Random pause between requests. | "Human" rate limiting |
| `fetch_url()` | GET with browser User-Agent, timeout, 3 retries and exponential backoff (2, 4, 8 s); 429 waits 30·n. | `requests`, HTTP robustness |
| `extract_emails_from_html()` | Regex for emails in text + `mailto:` links, filtering images (.png, .jpg…). | Regex, BeautifulSoup |
| `extract_emails_with_subpages()` | If the main page has no email, tries `/contacto`, `/contact`, `/careers`, `/trabaja-con-nosotros`, `/join-us`. | Fallback strategies |
| `generate_email_body()` | Writes the personalized cover letter. | f-strings |
| `send_application()` | Puts together the MIME message, attaches the PDF and sends via SMTP (or simulates if `dry_run`). | `smtplib`, `email.mime` |
| `main()` | Orchestrates everything: loads config, avoids duplicates, runs searches, processes, records and summarizes. | Program flow, CSV |

### Design details worth studying

**1) Validation at startup.** `validate_config()` cuts execution if something's missing, with concrete messages. Much better to fail fast than fail halfway through 200 sends.

**2) Email priority filter.** Not just any email qualifies: those containing `jobs`, `careers`, `talent`, `rrhh`, `hr`, `empleo`, `info`, `contacto` or `hola` are prioritized:

```python
priority_keywords = ['jobs', 'careers', 'talent', 'rrhh', 'hr', ...]
target_emails = [e for e in emails if any(k in e for k in priority_keywords)]
if not target_emails and emails:
    target_emails = emails[:1]        # if not, the first found
```

**3) One request = one retry strategy.** `fetch_url()` distinguishes temporary errors (timeout, connection, 429 → retry) from permanent ones (other 4xx → abandon). This distinction is fundamental in any HTTP client.

**4) CSV as minimal database.** Written with `csv.writer` in *append* mode and read at the start as a `set` of emails. Simple, transparent and auditable with any spreadsheet.

**5) Simulation ≠ sending.** The same code serves both modes: `send_application()` bifurcates at the beginning. This is the **dry-run pattern**, used in tools like Terraform or Ansible.

---

## 8. Full Execution Flow

```
                 config.yaml
                     │ (validates: smtp, candidate, keywords…)
                     ▼
        ┌──────────────────────────┐
        │  Searches in Google      │  keywords × locations
        │  1) ATS portals          │──▶ public job board URLs
        │  2) Hidden market        │──▶ sector company websites
        └──────────────────────────┘
                     │ list of candidate URLs
                     ▼
        fetch_url() + BeautifulSoup
        │  (with retries and pauses)
        ▼
  extract_emails_from_html()   ──▶ regex + mailto: (± subpages /contact…)
                     │
                     ▼
  priority filter (jobs, careers, rrhh, hr…)
                     │
                     ▼
  Already in sent_log.csv?  ──yes──▶ skip (⏩)
                     │no
                     ▼
  send_application(): dry_run=true ──▶ simulates and shows the email
                       dry_run=false ─▶ SMTP + CV attachment
                     │
                     ▼
  Register in sent_log.csv  +  FINAL SUMMARY (stats)
```

---

## 9. Responsible Use Best Practices

- 🧪 **Always first `dry_run: true`**, especially the first times. Review the subject, letter and recipients.
- ⏱️ **Respect the pauses**: if you reduce `_random_sleep` or the backoffs, Google will block you (429) and your IP may get flagged.
- 📉 **Don't spam**: 20–40 well-chosen emails are worth more than 400 identical ones. Personalize `role_title` and keywords per sector.
- 🔐 **Protect your credentials**: the app password is in plain text in `config.yaml`. Don't upload that file to public repos; if you did, revoke the app password from your Google account and generate a new one.
- 📛 Sending massive unsolicited commercial messages may violate law (LSSI in Spain, RGPD…). Individual and personalized spontaneous applications are the legitimate use of this tool.

---

## 10. Proposed Exercises

Difficulty: 🟢 easy · 🟡 medium · 🔴 hard

1. 🟢 **New ATS.** Add `site:smartrecruiters.com` to `ats_domains` in `search_ats_offers()` and check if more offers appear.
2. 🟢 **Your letter.** Modify `generate_email_body()` to write in your own style (or make it read from a `carta.txt` file).
3. 🟢 **Check the log.** Open `enviados_log.csv` in a spreadsheet and calculate: what % of webpages publish an email? Which ATS domain appears most?
4. 🟡 **Per-execution limit.** Add `max_emails_per_run: 5` to `config.yaml` and make `main()` respect that maximum (counter + `break`).
5. 🟡 **Configurable pauses.** Turn the fixed pauses (3 s between sends) into a `config.yaml` value.
6. 🟡 **HTML report.** Generate a small HTML summary of `enviados_log.csv` (with `pandas` or manually) with counts by state.
7. 🔴 **Automated tests.** Write `pytest` tests for `extract_emails_from_html()` (pass sample HTML as a string) and for `validate_config()`.
8. 🔴 **API-based search.** Replace `googlesearch` with an official API (SerpAPI, Bing) with a key in `config.yaml`, eliminating the 429 problem.

---

## 11. Troubleshooting (FAQ)

| Problem | Likely cause | Solution |
|---|---|---|
| `Google returned 429` repeatedly | Too many searches in a row | Wait a few minutes; reduce `max_results_per_query` or the number of keywords; don't touch the pauses |
| `❌ SMTP login failure` | Wrong app password or 2FA not enabled | Regenerate the app password at myaccount.google.com |
| Nothing sends and everything is `⏩ Skipped` | Already sent in previous runs | Correct behavior; the log avoids duplicates |
| `No se encontró el archivo del currículum` | `cv_path` wrong | Fix the path in `config.yaml` (can be absolute or relative to the project) |
| `ModuleNotFoundError: yaml` | Ran without activating the venv | Use `./run.sh`, or `source venv/bin/activate` before `python3 job_hunter.py` |
| Few emails found | Normal: many webs don't publish email | Add keywords from other sectors; review the subpages the script tries |
| `run.sh: No such file or directory` | Didn't run the installer | `bash install.sh` and try again |
| Want to retry "failed" emails | The log blocks them only if they ended in success | Filter the CSV for `fallido`/`simulado` rows and delete them… or better: do exercise 7 with a `--retry-failed` mode |

---

## 12. Glossary

| Term | Brief definition |
|---|---|
| **ATS** | *Applicant Tracking System*, job candidate management software (Lever, Greenhouse, Workable…). |
| **Backoff exponencial** | Retry strategy that doubles the wait after each failure (2, 4, 8 s…). |
| **Dork** | Advanced search operators (`site:`, `-site:`, `OR`, exact quotes). |
| **Dry run** | Simulation execution without real effects. |
| **HTTP 429** | Server response: too many requests (*rate limit*). |
| **Idempotencia** | Property of an operation that gives the same result if repeated. |
| **MIME** | Email format standard that allows text and attachments. |
| **Hidden market** | Vacancies not published in public boards. |
| **Rate limiting** | Limit of requests a service accepts from a client. |
| **SMTP / STARTTLS** | Email sending protocol / mechanism to encrypt the connection. |
| **venv** | Isolated Python virtual environment. |
| **Web scraping** | Automated data extraction from web pages. |

---

## 13. Further Learning Resources

- **Python official (Spanish)**: <https://docs.python.org/es/3/>
- **requests**: <https://requests.readthedocs.io/>
- **BeautifulSoup**: <https://www.crummy.com/software/BeautifulSoup/bs4/doc/>
- **PyYAML**: <https://pyyaml.org/wiki/PyYAMLDocumentation>
- **smtplib and email** (sending email in Python): <https://docs.python.org/es/3/library/email.html>
- **Bash scripting** (to understand `install.sh`): <https://www.gnu.org/software/bash/manual/>
- Google app passwords: <https://support.google.com/accounts/answer/185833>

---

*Didactic Guide — Job Hunter · version 1.0 · November 2026*

## Appendix: Windows

1. Install WSL2 with `wsl --install` and work from the Ubuntu distribution.
2. To sync mirrors from PowerShell, set `GITLAB_TOKEN` or `GH_TOKEN` and run the corresponding `.ps1` in `scripts/`.
3. Verify with `git status` and `git ls-remote` on both platforms.


## Appendix: Android

1. Install Termux from F-Droid (not Google Play) and run `pkg update && pkg install git openssh`.
2. Clone the repository: `git clone <url> && cd <repo>`.
3. To sync mirrors from your phone, set `GITLAB_TOKEN` or `GH_TOKEN` and run `scripts/mirror-to-gitlab.termux.sh` or `scripts/mirror-to-github.termux.sh`.
4. Verify with `git status`, `git ls-remote` and by checking the changes on the other platform.


## Appendix: Windows (.NET) version

1. Install the .NET 10 SDK and open PowerShell in `dotnet/MirrorNet`.
2. Publish with `dotnet publish -c Release -r win-x64 --self-contained false`.
3. Set `GITLAB_TOKEN` or `GH_TOKEN` and run `MirrorNet.exe --to=gitlab` or `--to=github`.
4. The program checks every `git` exit code and reports failures.
