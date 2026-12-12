# C_A OS App Store packages

This repository is the public C_A OS App Store: it contains the optional
desktop apps for C_A OS (`JeronymusAnonymus/caoatrevido_os`). The C_A OS
installer downloads apps from this repository, so what is published here is
what users can install.

## Repository layout

```text
apps/
  calculator/
    manifest.json
    main.py
  ...
runtime/
  caos_app_runtime.py
```

Keep the `runtime/` directory at repository root. The C_A OS installer downloads
that shared runtime alongside each app and verifies all files against the
selected Git commit's Git blob hashes.

## Package format

Each `apps/<id>/manifest.json` has:

- `id`: one of the catalog IDs below.
- `name`: optional display name shown by the installer (the older
  packages omit it and fall back to the catalog built into C_A OS).
- `description`: optional one-line description, same fallback rule.
- `version`: display version string.
- `entrypoint`: relative Python entrypoint.
- `files`: all app-specific source files required at runtime.
- `dependencies`: optional PyPI package names with optional version constraints.

Every app is a thin `main.py` that calls `run_app("<id>")` from the
shared runtime; the window itself is built by a builder method in
`runtime/caos_app_runtime.py`, which also holds the app's display
name in `APP_NAMES`. Adding an app means adding its folder here, a
builder in the runtime, a row in the catalog below, and the matching
entries in the C_A OS repository (site `STORE_APPS`, OS
`STORE_CATALOG`, and the Firestore rules app-ID lists).

Apps run as separate Python processes, with a per-app virtual environment and
working directory under `data/apps/store/<id>/data`. The shared runtime currently
uses only Python's standard library and Tkinter.

## Catalog

The names and descriptions below match the catalog shown on the C_A OS site
(`STORE_APPS` in `site/app.js` of the C_A OS repository). Keep the two in sync
when adding or renaming an app.

| ID | Name | Description |
| --- | --- | --- |
| `codepode` | CodePode | Editor de texto e código do espaço de trabalho C_A. Edita ficheiros, não executa código. |
| `calculator` | Calculadora | Calculadora com sintaxe aritmética restrita. |
| `games` | Jogos | Jogos offline incluídos no C_A OS. |
| `calendar` | Calendário | Calendário para veres os teus dias. |
| `tasks` | Tarefas | Lista de tarefas guardada localmente. |
| `timer` | Temporizador | Temporizador simples com contagem decrescente. |
| `stopwatch` | Cronómetro | Cronómetro para medires o tempo. |
| `converter` | Conversor | Conversor de unidades. |
| `colors` | Cores | Paleta de cores para explorares e copiares. |
| `text_stats` | Estatísticas de texto | Conta palavras, caracteres e linhas de um texto. |
| `random` | Aleatório | Gera números aleatórios. |
| `system` | Sistema | Informações sobre o sistema onde o C_A OS corre. |
| `images` | Imagens | Visualizador de imagens. |
| `pomodoro` | Pomodoro | Temporizador Pomodoro para sessões de foco. |
| `paixel` | PAixel | Assistente de chat PAixel AI, aberto no navegador. |
| `memory` | Jogo da memória | Encontra os pares de cartas iguais. |
| `passwords` | Palavras-passe | Gera palavras-passe fortes e mede a força delas. |
| `morse` | Código Morse | Traduz texto para código Morse e vice-versa. |
| `snake` | Cobra | O clássico jogo da cobra no ambiente de trabalho. |

The code runs with the signed-in desktop user's operating-system permissions.
A virtual environment separates Python dependencies; it is not a security
sandbox. Review package source before publishing or installing it.
