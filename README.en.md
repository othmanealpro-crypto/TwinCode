<p align="center">
  <img src="docs/logo.png" width="88" alt="Nox logo">
</p>

<h1 align="center">Nox</h1>

<p align="center">
  <b>All your code, connected. And Claude remembers it.</b><br>
  A local hub that links all your projects, and a Claude Code skill that uses it while you code.
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2f6fd6" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/python-3.11%2B-3776ab" alt="Python 3.11+">
  <a href="https://github.com/othmanealpro-crypto/Nox/actions/workflows/tests.yml"><img src="https://github.com/othmanealpro-crypto/Nox/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="skill/project-nexus/SKILL.md"><img src="https://img.shields.io/badge/Claude%20Code-skill-d97757" alt="Claude Code skill"></a>
  <img src="https://img.shields.io/badge/100%25-local-12b886" alt="100% local">
</p>

<p align="center">
  <a href="#quick-start">Install</a> ·
  <a href="#the-claude-code-skill">The skill</a> ·
  <a href="#screenshots">Screenshots</a> ·
  <a href="#faq">FAQ</a> ·
  <a href="README.md">Français</a>
</p>

<p align="center">
  <img src="docs/demo.gif" width="900" alt="Demo: search across projects, architecture report, call circuit and style workshop">
</p>

Nox splits each of your repositories into methods and classes, links them by their real calls and
by meaning ("these two functions do the same thing, in two different projects"), maps each
project's architecture from screen to database table, and gives you one interface to browse it all.

The Claude Code skill plugs this hub into every session: **before writing code, Claude checks
whether you already wrote it somewhere else.**

Everything runs on your machine. No code is sent anywhere.

> The interface and the detailed docs are in French. The command is `nexus` and the skill is
> `project-nexus` (Nox was formerly called Project Nexus).

---

## Quick start

```bash
git clone https://github.com/othmanealpro-crypto/Nox ~/project-nexus
cd ~/project-nexus && ./install.sh        # Python 3.11+, macOS or Linux
cd ~/code/your-project && nexus add . && nexus serve
```

Then open Claude Code in any project and ask: "did I already write a function that sends an email?"

`install.sh` creates a `.venv`, installs Nox, fastembed and
[graphify](https://github.com/Graphify-Labs/graphify), puts `nexus` and `graphify` in
`~/.local/bin`, creates `nexus.toml` from `nexus.example.toml`, links the skill into
`~/.claude/skills/project-nexus`, and adds `NEXUS_HOME` to your shell rc file.

---

## Why Nox

With many projects, you keep rewriting the same things: JWT auth, a Supabase client, a PDF parser,
pagination. The code exists somewhere, but you no longer know where. And Claude only sees the
project that is open.

| | What Nox gives you |
|---|---|
| **Find** | Natural-language search across every method of every project. |
| **Connect** | Twin methods across projects, to reuse instead of rewrite, or fix both sides. |
| **Understand** | Each project's architecture as one diagram: which screens call which routes, which routes write to which tables. |
| **Improve** | Duplicates, long functions, undocumented hot spots, with a prompt ready for Claude. |
| **Style** | A directory of frontend styles and a workshop to compose your own, brick by brick. |
| **Get inspired** | Public GitHub repositories that use the same stack as your project. |

Languages: Python, Java, Kotlin, Dart, JavaScript, TypeScript (and JS inside HTML).

---

## The Claude Code skill

[`skill/project-nexus`](skill/project-nexus/SKILL.md) is a
[Claude Code skill](https://code.claude.com/docs/en/skills). Once linked into `~/.claude/skills/`,
Claude loads it in **any project**.

| Without Nox | With Nox |
|---|---|
| Claude only sees the open project. | Claude knows all your projects. |
| It writes JWT auth for the fifth time. | It says "you already have this in `my-api/auth/jwt.py:42`" and offers to reuse it. |
| A change across the app means digging file by file. | It reads the architecture first: screen → route → service → table. |
| The UI gets the default look. | It applies a style you picked together, with its CSS variables, fonts and "avoid" list. |

What it does:

- **At the start of a session**, it runs `nexus status`. If the project is not in the hub, it
  **asks you** before adding it.
- **Before writing a function**, it searches all your projects (`nexus search`, `nexus similar`)
  and shows you close matches with file and line.
- **Before a change across layers**, it reads `nexus archi <project>`.
- **For frontend work**, it suggests a style from the directory and applies it.
- **When you ask for an improvement pass**, it takes **one** line of the report, creates a branch,
  makes the smallest change, runs the tests and opens a PR. It never merges by itself.

Its rules: never change a project or the hub without your consent; treat semantic links as leads,
not proof; never commit your index, reports or project list.

---

## Screenshots

`nexus serve` opens one interface at `http://127.0.0.1:8765`. These screenshots come from a demo
hub built from three public repositories:
[full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template),
[spring-petclinic](https://github.com/spring-projects/spring-petclinic) and
[node-express-realworld-example-app](https://github.com/gothinkster/node-express-realworld-example-app).

<p align="center">
  <img src="docs/screenshots/rapport-architecture.jpg" alt="Architecture report of spring-petclinic">
  <br><sub><b>Architecture report.</b> Click an element to highlight its whole path, from screen to table.</sub>
</p>

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/recherche.jpg" alt="Search"><br><sub><b>Search</b> in natural language, across all projects.</sub></td>
    <td width="50%"><img src="docs/screenshots/rapport-base.jpg" alt="Tables"><br><sub><b>Database:</b> tables, columns, keys and relations.</sub></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/circuit.jpg" alt="Circuit"><br><sub><b>Circuits:</b> a project's methods, linked by calls and similarity.</sub></td>
    <td><img src="docs/screenshots/ameliorations.jpg" alt="Improvements"><br><sub><b>Improvements:</b> nothing runs by itself, "Lancer" opens Claude Code.</sub></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/atelier-etapes.jpg" alt="Workshop steps"><br><sub><b>Style workshop:</b> part, mood, then one of 43 starting styles.</sub></td>
    <td><img src="docs/screenshots/atelier-studio.jpg" alt="Workshop studio"><br><sub><b>Studio:</b> live preview, bricks on the right, "Copy for Claude".</sub></td>
  </tr>
</table>

---

## Commands

| Command | What it does |
|---|---|
| `nexus add <folder\|owner/repo>` | Add a project and index it (`--local` keeps the local path) |
| `nexus index` | Sync and index all projects (`--project <name>`) |
| `nexus search "<text>"` | Natural-language search (`-k`, `--project`, `--lang`, `--json`) |
| `nexus similar <method>` | Methods close to a given one (`--other-projects`) |
| `nexus show <method>` | Code, calls, callers and links of a method |
| `nexus links --cross` | Strongest links between projects |
| `nexus archi [project]` | Architecture as Markdown: screens, routes, services, tables, links |
| `nexus report` | Improvement report in `reports/latest.md` |
| `nexus explore` | Public GitHub repos with the same stack (`--add 3` indexes them) |
| `nexus graph --all` | Graph, per-project circuits and dashboard |
| `nexus serve` | The interface, with neural search (`--port`, `--refresh`) |
| `nexus styles [slug]` | Frontend style directory |

---

## Privacy

- **Everything stays local.** Your index (`data/`), reports (`reports/`), project list
  (`nexus.toml`) and clones (`workspace/`) are git-ignored.
- **No code is sent anywhere.** Embeddings are computed on your machine (Ollama, fastembed or
  LSA). Only `nexus explore` calls the public GitHub search API, with technology keywords.
- **Secrets are not read.** `.env*`, `*.pem`, `*.key` and other key files are skipped. For a
  database, only its type is kept.
- **The server listens on `127.0.0.1`** only.

---

## FAQ

<details>
<summary><b>Does it work without Ollama?</b></summary>

Yes: Ollama if running, else fastembed, else LSA, fully offline.
</details>

<details>
<summary><b>Private repositories?</b></summary>

Add them as local folders (`nexus add . --local`): read in place, never
copied. As `repo`, `nexus sync` clones them with your usual git credentials.
</details>

<details>
<summary><b>Does it use tokens?</b></summary>

Nox itself calls no language model: graphify runs without an LLM and
embeddings are local. The skill has Claude run a few `nexus` commands and read their output.
</details>

<details>
<summary><b>Windows?</b></summary>

Use WSL. Not tested natively on Windows.
</details>

<details>
<summary><b>Without Claude Code?</b></summary>

Yes, the CLI and the interface work on their own.
</details>

---

## Known limits

- The architecture analysis is **static**: it reads code without running it. A link marked
  "déduit" (inferred) comes from matching URL paths and should be checked in the code.
- Fully dynamic routes (computed URLs, generated routers) may be missed.
- With LSA only, cross-project links rely mostly on shared vocabulary.

---

## Contributing and license

Contributions are welcome: a new framework for the architecture analysis, a language for the
extractor, a style for the directory. One topic per PR, with a test, and never private code in a
fixture. See [CONTRIBUTING.md](CONTRIBUTING.md) (in French).

Nox is [MIT licensed](LICENSE). Third-party components are listed in [NOTICE](NOTICE).
