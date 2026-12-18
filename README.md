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
| `notas_rapidas` | Notas rápidas | Notas curtas guardadas localmente. |
| `lista_compras` | Lista de compras | Lista de compras guardada localmente. |
| `habitos` | Hábitos | Regista hábitos diários e sequências. |
| `diario` | Diário | Diário pessoal guardado localmente. |
| `despesas` | Despesas | Regista despesas e vê o total. |
| `orcamento` | Orçamento mensal | Planeia o orçamento do mês. |
| `moedas` | Conversor de moedas | Converte moedas com taxas offline indicativas. |
| `bases` | Bases numéricas | Converte entre binário, octal, decimal e hexadecimal. |
| `binario` | Texto binário | Texto para binário e vice-versa. |
| `romano` | Números romanos | Converte números romanos e árabes. |
| `percentagens` | Percentagens | Cálculos rápidos de percentagens. |
| `regra_tres` | Regra de três | Resolve regras de três simples. |
| `imc` | IMC | Calcula o índice de massa corporal. |
| `idade` | Idade exata | Idade exata em anos, meses e dias. |
| `datas` | Diferença de datas | Dias entre duas datas. |
| `fuso` | Fusos horários | Hora em várias cidades (offsets fixos). |
| `uuid` | Gerador UUID | Gera identificadores UUID v4. |
| `nomes` | Gerador de nomes | Nomes aleatórios para personagens e projetos. |
| `dados` | Dados | Lança dados de vários tamanhos. |
| `cara_coroa` | Cara ou coroa | Lança uma moeda. |
| `roleta` | Roleta de escolhas | Escolhe uma opção da tua lista. |
| `frase_passe` | Frase-passe | Gera frases-passe fáceis de memorizar. |
| `json_format` | JSON formatador | Formata e valida JSON. |
| `regex` | Regex tester | Testa expressões regulares em texto. |
| `markdown` | Markdown | Pré-visualização simples de Markdown. |
| `maiusculas` | Maiúsculas e minúsculas | Transforma o caso do texto. |
| `inverter` | Inverter texto | Inverte texto e palavras. |
| `lorem` | Lorem ipsum | Texto de exemplo em português. |
| `hash_texto` | Hash de texto | MD5, SHA-1 e SHA-256 de um texto. |
| `base64` | Base64 | Codifica e descodifica Base64. |
| `codigo_barras` | Código de barras | Gera códigos de barras Code 39. |
| `ip_local` | IP local | Endereço IP e nome da máquina na rede local. |
| `disco` | Espaço em disco | Espaço livre e usado no disco. |
| `agua` | Água por dia | Quantidade de água recomendada por dia. |
| `tabuada` | Tabuada | Pratica a tabuada. |
| `flashcards` | Flashcards | Cartões de estudo guardados localmente. |
| `quiz_mat` | Quiz de matemática | Perguntas rápidas de matemática. |
| `capitais` | Capitais do mundo | Quiz de capitais de países. |
| `forca` | Jogo da forca | Adivinha a palavra letra a letra. |
| `adivinha` | Adivinha o número | Adivinha o número secreto. |
| `reacao` | Teste de reação | Mede o teu tempo de reação. |
| `campo_minado` | Campo minado | Evita as minas e limpa o campo. |
| `grelha2048` | 2048 | Junta números iguais até ao 2048. |
| `sudoku` | Sudoku | Sudoku gerado com verificação. |
| `desenho` | Desenho | Tela de desenho livre. |
| `piano` | Piano | Piano de uma oitava com som. |
| `metronomo` | Metrónomo | Metrónomo com BPM ajustável. |
| `nether_coords` | Coordenadas Nether | Converte coordenadas Overworld e Nether. |
| `encantamentos` | Encantamentos Minecraft | Guia offline de encantamentos. |
| `receitas_mc` | Receitas Minecraft | Guia offline de receitas de crafting. |
| `gorjeta` | Gorjeta e divisão | Calcula gorjeta e divide a conta por pessoas. |
| `desconto` | Desconto | Preço final depois de um desconto. |
| `combustivel` | Combustível | Custo e consumo de uma viagem de carro. |
| `velocidade` | Velocidade e ritmo | Converte km/h, m/s e ritmo por km. |
| `temperatura` | Temperatura | Converte Celsius, Fahrenheit e Kelvin. |
| `geometria` | Geometria | Área e perímetro de retângulo e círculo. |
| `pitagoras` | Pitágoras | Hipotenusa e catetos de um triângulo retângulo. |
| `equacao2` | Equação quadrática | Raízes de ax²+bx+c=0. |
| `media_notas` | Média de notas | Média simples e ponderada de notas. |
| `primos` | Números primos | Testa primalidade e encontra o primo seguinte. |
| `fatorial` | Fatorial | Fatorial e combinações de um número. |
| `mdc_mmc` | MDC e MMC | Máximo divisor comum e mínimo múltiplo comum. |
| `fracoes` | Frações | Simplifica frações e mostra o decimal. |
| `tempo_viagem` | Tempo de viagem | Tempo estimado por distância e velocidade. |
| `calorias` | Calorias diárias | Estimativa de calorias diárias (indicativa). |
| `sono` | Ciclos de sono | Horas de deitar para acordar em ciclos de 90 min. |
| `bateria` | Tempo de carga | Estimativa do tempo para carregar uma bateria. |
| `conversor_tempo` | Conversor de tempo | Segundos, minutos, horas e dias. |
| `silabas` | Contador de sílabas | Estimativa de sílabas de uma palavra ou frase. |
| `quiz_bandeiras` | Quiz de bandeiras | Adivinha o país pelas cores da bandeira. |

The code runs with the signed-in desktop user's operating-system permissions.
A virtual environment separates Python dependencies; it is not a security
sandbox. Review package source before publishing or installing it.
