"""Shared standalone Tkinter runtime for C_A OS App Store packages."""

import ast
import calendar
import json
import math
import operator
import platform
import random
import secrets
import string
import sys
import tkinter as tk
import time
import unicodedata
import webbrowser
from datetime import date
from pathlib import Path
from tkinter import colorchooser, filedialog, messagebox, ttk
from typing import List, Optional


APP_NAMES = {
    "codepode": "CodePode",
    "calculator": "Calculadora científica",
    "games": "Jogos offline",
    "calendar": "Calendário",
    "tasks": "Lista de tarefas",
    "timer": "Temporizador",
    "stopwatch": "Cronómetro",
    "converter": "Conversor de unidades",
    "colors": "Paleta de cores",
    "text_stats": "Estatísticas de texto",
    "random": "Números aleatórios",
    "system": "Informação do sistema",
    "images": "Visualizador de imagens",
    "pomodoro": "Pomodoro",
    "paixel": "PAixel AI",
    "memory": "Jogo da memória",
    "passwords": "Gerador de palavras-passe",
    "morse": "Código Morse",
    "snake": "Cobra",
    "notas_rapidas": "Notas rápidas",
    "lista_compras": "Lista de compras",
    "habitos": "Hábitos",
    "diario": "Diário",
    "despesas": "Despesas",
    "orcamento": "Orçamento mensal",
    "moedas": "Conversor de moedas",
    "bases": "Bases numéricas",
    "binario": "Texto binário",
    "romano": "Números romanos",
    "percentagens": "Percentagens",
    "regra_tres": "Regra de três",
    "imc": "IMC",
    "idade": "Idade exata",
    "datas": "Diferença de datas",
    "fuso": "Fusos horários",
    "uuid": "Gerador UUID",
    "nomes": "Gerador de nomes",
    "dados": "Dados",
    "cara_coroa": "Cara ou coroa",
    "roleta": "Roleta de escolhas",
    "frase_passe": "Frase-passe",
    "json_format": "JSON formatador",
    "regex": "Regex tester",
    "markdown": "Markdown",
    "maiusculas": "Maiúsculas e minúsculas",
    "inverter": "Inverter texto",
    "lorem": "Lorem ipsum",
    "hash_texto": "Hash de texto",
    "base64": "Base64",
    "codigo_barras": "Código de barras",
    "ip_local": "IP local",
    "disco": "Espaço em disco",
    "agua": "Água por dia",
    "tabuada": "Tabuada",
    "flashcards": "Flashcards",
    "quiz_mat": "Quiz de matemática",
    "capitais": "Capitais do mundo",
    "forca": "Jogo da forca",
    "adivinha": "Adivinha o número",
    "reacao": "Teste de reação",
    "campo_minado": "Campo minado",
    "grelha2048": "2048",
    "sudoku": "Sudoku",
    "desenho": "Desenho",
    "piano": "Piano",
    "metronomo": "Metrónomo",
    "nether_coords": "Coordenadas Nether",
    "encantamentos": "Encantamentos Minecraft",
    "receitas_mc": "Receitas Minecraft",
    "gorjeta": "Gorjeta e divisão",
    "desconto": "Desconto",
    "combustivel": "Combustível",
    "velocidade": "Velocidade e ritmo",
    "temperatura": "Temperatura",
    "geometria": "Geometria",
    "pitagoras": "Pitágoras",
    "equacao2": "Equação quadrática",
    "media_notas": "Média de notas",
    "primos": "Números primos",
    "fatorial": "Fatorial",
    "mdc_mmc": "MDC e MMC",
    "fracoes": "Frações",
    "tempo_viagem": "Tempo de viagem",
    "calorias": "Calorias diárias",
    "sono": "Ciclos de sono",
    "bateria": "Tempo de carga",
    "conversor_tempo": "Conversor de tempo",
    "silabas": "Contador de sílabas",
    "quiz_bandeiras": "Quiz de bandeiras",
}
MOJANGLES = "Mojangles v2"


# --- Pure logic for the newer apps (no Tk), so it can be unit-tested
# headless. The builders below only wire these to widgets.


class MemoryGame:
    """Memory-pairs game state: flip two cards, find every pair."""

    SYMBOLS = "ABCDEFGH"

    def __init__(self, pairs=8, rng=None):
        if not 1 <= pairs <= len(self.SYMBOLS):
            raise ValueError("Número de pares inválido.")
        self.pairs = pairs
        deck = list(self.SYMBOLS[:pairs]) * 2
        (rng or random).shuffle(deck)
        self.cards = deck
        self.matched = set()
        self.face_up = []
        self.moves = 0

    @property
    def won(self):
        return len(self.matched) == len(self.cards)

    def flip(self, index):
        """Flip one card; returns first/match/miss/ignored."""
        if (
            self.won
            or not 0 <= index < len(self.cards)
            or index in self.matched
            or index in self.face_up
            or len(self.face_up) >= 2
        ):
            return "ignored"
        self.face_up.append(index)
        if len(self.face_up) == 1:
            return "first"
        self.moves += 1
        first, second = self.face_up
        if self.cards[first] == self.cards[second]:
            self.matched.update((first, second))
            self.face_up = []
            return "match"
        return "miss"

    def hide(self):
        """Turn the two missed cards face down again."""
        self.face_up = []


PASSWORD_CLASSES = {
    "lower": string.ascii_lowercase,
    "upper": string.ascii_uppercase,
    "digits": string.digits,
    "symbols": "!@#$%^&*()-_=+[]{};:,.<>?",
}


def generate_password(length=16, classes=("lower", "upper", "digits", "symbols")):
    """Generate a password locally with the secrets module.

    Guarantees at least one character from each selected class.
    The result is never stored or sent anywhere by the app.
    """
    selected = [PASSWORD_CLASSES[name] for name in classes if name in PASSWORD_CLASSES]
    if not selected:
        raise ValueError("Escolhe pelo menos um tipo de caracteres.")
    if length < len(selected):
        raise ValueError("Comprimento demasiado curto para os tipos escolhidos.")
    if length > 256:
        raise ValueError("Comprimento demasiado longo.")
    chars = [secrets.choice(pool) for pool in selected]
    union = "".join(selected)
    chars += [secrets.choice(union) for _ in range(length - len(chars))]
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)


def password_strength(password):
    """Estimate strength as (score 0-4, Portuguese label).

    The estimate is length times log2 of the character pool the
    password draws from; it is a guide, not a guarantee.
    """
    if not password:
        return (0, "muito fraca")
    pool = 0
    if any(character.islower() for character in password):
        pool += 26
    if any(character.isupper() for character in password):
        pool += 26
    if any(character.isdigit() for character in password):
        pool += 10
    if any(not character.isalnum() for character in password):
        pool += 32
    entropy = len(password) * math.log2(pool) if pool else 0
    if entropy < 28:
        return (0, "muito fraca")
    if entropy < 40:
        return (1, "fraca")
    if entropy < 60:
        return (2, "razoável")
    if entropy < 80:
        return (3, "forte")
    return (4, "muito forte")


MORSE_CODE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".",
    "F": "..-.", "G": "--.", "H": "....", "I": "..", "J": ".---",
    "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---",
    "P": ".--.", "Q": "--.-", "R": ".-.", "S": "...", "T": "-",
    "U": "..-", "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--",
    "Z": "--..",
    "0": "-----", "1": ".----", "2": "..---", "3": "...--",
    "4": "....-", "5": ".....", "6": "-....", "7": "--...",
    "8": "---..", "9": "----.",
    ".": ".-.-.-", ",": "--..--", "?": "..--..", "'": ".----.",
    "!": "-.-.--", "/": "-..-.", "(": "-.--.", ")": "-.--.-",
    "&": ".-...", ":": "---...", ";": "-.-.-.", "=": "-...-",
    "+": ".-.-.", "-": "-....-", "_": "..--.-", '"': ".-..-.",
    "$": "...-..-", "@": ".--.-.",
}
MORSE_DECODE = {code: character for character, code in MORSE_CODE.items()}


def _strip_accents(text):
    return "".join(
        character
        for character in unicodedata.normalize("NFKD", text)
        if not unicodedata.combining(character)
    )


def text_to_morse(text):
    """Text to Morse: letters by spaces, words by ' / '.

    Accents are simplified (Á becomes A, Ç becomes C) and
    characters without a Morse code are ignored.
    """
    words = []
    for word in _strip_accents(text).upper().split():
        codes = [MORSE_CODE[character] for character in word if character in MORSE_CODE]
        if codes:
            words.append(" ".join(codes))
    return " / ".join(words)


def morse_to_text(morse):
    """Morse to text; unknown codes become '?'."""
    words = []
    for word in morse.strip().split("/"):
        letters = [MORSE_DECODE.get(code, "?") for code in word.split()]
        if letters:
            words.append("".join(letters))
    return " ".join(words)


class SnakeGame:
    """Pure snake logic on a grid (no Tk), so it can be unit-tested."""

    def __init__(self, width=20, height=15, rng=None):
        self.width = width
        self.height = height
        self.rng = rng or random
        center = (width // 2, height // 2)
        self.snake = [center, (center[0] - 1, center[1]), (center[0] - 2, center[1])]
        self.direction = (1, 0)
        self._pending = self.direction
        self.score = 0
        self.alive = True
        self.food = self._place_food()

    def set_direction(self, dx, dy):
        """Queue a turn; reversing into the neck is ignored."""
        if abs(dx) + abs(dy) != 1:
            return
        if (dx, dy) == (-self.direction[0], -self.direction[1]):
            return
        self._pending = (dx, dy)

    def _place_food(self):
        free = [
            (x, y)
            for x in range(self.width)
            for y in range(self.height)
            if (x, y) not in self.snake
        ]
        return self.rng.choice(free) if free else None

    def step(self):
        """Advance one tick; returns False when the snake dies."""
        if not self.alive:
            return False
        self.direction = self._pending
        head = (
            self.snake[0][0] + self.direction[0],
            self.snake[0][1] + self.direction[1],
        )
        if not (0 <= head[0] < self.width and 0 <= head[1] < self.height):
            self.alive = False
            return False
        eating = head == self.food
        body = self.snake if eating else self.snake[:-1]
        if head in body:
            self.alive = False
            return False
        self.snake.insert(0, head)
        if eating:
            self.score += 1
            self.food = self._place_food()
        else:
            self.snake.pop()
        return True



# --- Pure logic for the 50 apps added 2026-12-15 (no Tk). ---

CURRENCY_RATES_EUR = {  # indicative offline rates, labelled in the UI
    "EUR": 1.0, "USD": 1.08, "GBP": 0.85, "BRL": 5.55, "JPY": 163.0,
    "CHF": 0.94, "CAD": 1.47, "AUD": 1.65, "CNY": 7.80, "INR": 90.0,
}


def convert_currency(amount, source, target):
    if source not in CURRENCY_RATES_EUR or target not in CURRENCY_RATES_EUR:
        raise ValueError("Moeda desconhecida.")
    return amount / CURRENCY_RATES_EUR[source] * CURRENCY_RATES_EUR[target]


def to_roman(number):
    if not 1 <= number <= 3999:
        raise ValueError("Entre 1 e 3999.")
    table = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
             (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
             (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    out = []
    for value, symbol in table:
        while number >= value:
            out.append(symbol)
            number -= value
    return "".join(out)


def from_roman(text):
    values = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    text = text.strip().upper()
    if not text or any(ch not in values for ch in text):
        raise ValueError("Número romano inválido.")
    total = 0
    for i, ch in enumerate(text):
        value = values[ch]
        if i + 1 < len(text) and values[text[i + 1]] > value:
            total -= value
        else:
            total += value
    if to_roman(total) != text:
        raise ValueError("Número romano inválido.")
    return total


def bmi(weight_kg, height_m):
    if weight_kg <= 0 or height_m <= 0:
        raise ValueError("Valores positivos, por favor.")
    value = weight_kg / (height_m * height_m)
    if value < 18.5:
        label = "abaixo do peso"
    elif value < 25:
        label = "peso saudável"
    elif value < 30:
        label = "excesso de peso"
    else:
        label = "obesidade"
    return value, label


def nether_coords(x, z, from_nether=False):
    if from_nether:
        return x * 8, z * 8
    return x / 8, z / 8


CODE39 = {
    "0": "nnnwwnwnn", "1": "wnnwnnnnw", "2": "nnwwnnnnw", "3": "wnwwnnnnn",
    "4": "nnnwwnnnw", "5": "wnnwwnnnn", "6": "nnwwwnnnn", "7": "nnnwnnwnw",
    "8": "wnnwnnwnn", "9": "nnwwnnwnn", "A": "wnnnnwnnw", "B": "nnwnnwnnw",
    "C": "wnwnnwnnn", "D": "nnnnwwnnw", "E": "wnnnwwnnn", "F": "nnwnwwnnn",
    "G": "nnnnnwwnw", "H": "wnnnnwwnn", "I": "nnwnnwwnn", "J": "nnnnwwwnn",
    "K": "wnnnnnnww", "L": "nnwnnnnww", "M": "wnwnnnnwn", "N": "nnnnwnnww",
    "O": "wnnnwnnwn", "P": "nnwnwnnwn", "Q": "nnnnnnwww", "R": "wnnnnnwwn",
    "S": "nnwnnnwwn", "T": "nnnnwnwwn", "U": "wwnnnnnnw", "V": "nwwnnnnnw",
    "W": "wwwnnnnnn", "X": "nwnnwnnnw", "Y": "wwnnwnnnn", "Z": "nwwnwnnnn",
    "-": "nwnnnnwnw", ".": "wwnnnnwnn", " ": "nwwnnnwnn", "*": "nwnnwnwnn",
}


def code39_bars(text):
    """Return list of (is_bar, width_units) for Code 39 with start/stop."""
    text = text.upper()
    if not text or any(ch not in CODE39 or ch == "*" for ch in text):
        raise ValueError("Usa letras, números, hífen, ponto ou espaço.")
    bars = []
    for ch in "*" + text + "*":
        pattern = CODE39[ch]
        for i, kind in enumerate(pattern):
            bars.append((i % 2 == 0, 3 if kind == "w" else 1))
        bars.append((False, 1))
    return bars


class Minesweeper:
    def __init__(self, width=9, height=9, mines=10, rng=None):
        self.width, self.height = width, height
        rng = rng or random
        cells = [(x, y) for x in range(width) for y in range(height)]
        self.mines = set(rng.sample(cells, mines))
        self.revealed = set()
        self.flagged = set()
        self.dead = False

    def neighbours(self, x, y):
        return [(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                if (dx or dy) and 0 <= x + dx < self.width
                and 0 <= y + dy < self.height]

    def count(self, x, y):
        return sum(1 for cell in self.neighbours(x, y) if cell in self.mines)

    @property
    def won(self):
        return len(self.revealed) == self.width * self.height - len(self.mines)

    def reveal(self, x, y):
        if self.dead or (x, y) in self.flagged or (x, y) in self.revealed:
            return "ignored"
        if (x, y) in self.mines:
            self.dead = True
            self.revealed.add((x, y))
            return "mine"
        stack = [(x, y)]
        while stack:
            cell = stack.pop()
            if cell in self.revealed or cell in self.mines:
                continue
            self.revealed.add(cell)
            if self.count(*cell) == 0:
                stack.extend(self.neighbours(*cell))
        return "won" if self.won else "ok"


def merge_2048_line(line):
    """Slide+merge one 2048 line left; returns (new_line, gained)."""
    tiles = [value for value in line if value]
    out, gained, i = [], 0, 0
    while i < len(tiles):
        if i + 1 < len(tiles) and tiles[i] == tiles[i + 1]:
            out.append(tiles[i] * 2)
            gained += tiles[i] * 2
            i += 2
        else:
            out.append(tiles[i])
            i += 1
    return out + [0] * (len(line) - len(out)), gained


class Game2048:
    def __init__(self, rng=None):
        self.rng = rng or random
        self.board = [[0] * 4 for _ in range(4)]
        self.score = 0
        self.spawn()
        self.spawn()

    def spawn(self):
        empty = [(x, y) for y in range(4) for x in range(4)
                 if not self.board[y][x]]
        if empty:
            x, y = self.rng.choice(empty)
            self.board[y][x] = 2 if self.rng.random() < 0.9 else 4

    def move(self, dx, dy):
        before = [row[:] for row in self.board]
        gained = 0
        for i in range(4):
            if dy == 0:
                line = self.board[i][:] if dx < 0 else self.board[i][::-1]
            else:
                column = [self.board[y][i] for y in range(4)]
                line = column if dy < 0 else column[::-1]
            merged, points = merge_2048_line(line)
            gained += points
            if dy == 0:
                self.board[i] = merged if dx < 0 else merged[::-1]
            else:
                values = merged if dy < 0 else merged[::-1]
                for y in range(4):
                    self.board[y][i] = values[y]
        if self.board != before:
            self.score += gained
            self.spawn()
            return True
        return False

    @property
    def over(self):
        if any(0 in row for row in self.board):
            return False
        for y in range(4):
            for x in range(4):
                value = self.board[y][x]
                if x < 3 and self.board[y][x + 1] == value:
                    return False
                if y < 3 and self.board[y + 1][x] == value:
                    return False
        return True


def sudoku_solution(rng=None):
    rng = rng or random
    base = 3
    rows = [g * base + r for g in rng.sample(range(base), base)
            for r in rng.sample(range(base), base)]
    cols = [g * base + c for g in rng.sample(range(base), base)
            for c in rng.sample(range(base), base)]
    nums = rng.sample(range(1, 10), 9)

    def pattern(r, c):
        return (base * (r % base) + r // base + c) % 9

    return [[nums[pattern(r, c)] for c in cols] for r in rows]


def sudoku_puzzle(blanks=40, rng=None):
    rng = rng or random
    solution = sudoku_solution(rng)
    puzzle = [row[:] for row in solution]
    cells = [(x, y) for x in range(9) for y in range(9)]
    for x, y in rng.sample(cells, blanks):
        puzzle[y][x] = 0
    return puzzle, solution


HANGMAN_WORDS = ["computador", "teclado", "janela", "programa", "internet",
                 "Minecraft".lower(), "biblioteca", "violinista", "montanha",
                 "chocolate", "bicicleta", "astronauta", "portugal", "lisboa"]


CAPITALS = [
    ("Portugal", "Lisboa"), ("Espanha", "Madrid"), ("França", "Paris"),
    ("Itália", "Roma"), ("Alemanha", "Berlim"), ("Reino Unido", "Londres"),
    ("Irlanda", "Dublin"), ("Holanda", "Amesterdão"), ("Bélgica", "Bruxelas"),
    ("Suíça", "Berna"), ("Áustria", "Viena"), ("Polónia", "Varsóvia"),
    ("Grécia", "Atenas"), ("Turquia", "Ancara"), ("Brasil", "Brasília"),
    ("Angola", "Luanda"), ("Moçambique", "Maputo"), ("Japão", "Tóquio"),
    ("China", "Pequim"), ("Índia", "Nova Deli"), ("Austrália", "Camberra"),
    ("Canadá", "Otava"), ("México", "Cidade do México"),
    ("Argentina", "Buenos Aires"), ("Egito", "Cairo"), ("Noruega", "Oslo"),
    ("Suécia", "Estocolmo"), ("Finlândia", "Helsínquia"),
    ("Dinamarca", "Copenhaga"), ("Islândia", "Reiquiavique"),
]

ENCHANTMENTS = [
    ("Eficiência (Efficiency) V", "Picareta/machado/pá", "Minerar e cortar mais depressa."),
    ("Fortuna (Fortune) III", "Picareta", "Mais drops de minérios e culturas."),
    ("Toque de Seda (Silk Touch)", "Picareta", "Recolhe o bloco tal como está."),
    ("Inquebrável (Unbreaking) III", "Tudo", "A durabilidade dura muito mais."),
    ("Remendo (Mending)", "Tudo", "Repara com experiência recolhida."),
    ("Afiação (Sharpness) V", "Espada/machado", "Mais dano corpo a corpo."),
    ("Saque (Looting) III", "Espada", "Mais drops de mobs."),
    ("Proteção (Protection) IV", "Armadura", "Reduz dano geral."),
    ("Queda de Pena (Feather Falling) IV", "Botas", "Menos dano de queda."),
    ("Respiração (Respiration) III", "Capacete", "Respirar mais tempo debaixo de água."),
    ("Poder (Power) V", "Arco", "Mais dano das flechas."),
    ("Infinidade (Infinity)", "Arco", "Flechas infinitas com uma no inventário."),
]

CRAFTING = [
    ("Tábuas", "1 tronco → 4 tábuas"),
    ("Mesa de trabalho", "4 tábuas em quadrado"),
    ("Varetas", "2 tábuas verticais → 4 varetas"),
    ("Picareta de madeira", "3 tábuas em cima + 2 varetas"),
    ("Forno", "8 pedregulhos em anel"),
    ("Tocha", "1 carvão + 1 vareta → 4 tochas"),
    ("Cama", "3 lãs + 3 tábuas"),
    ("Baú", "8 tábuas em anel"),
    ("Porta de madeira", "6 tábuas em 2 colunas → 3 portas"),
    ("Barco", "5 tábuas em forma de U"),
    ("Escudo", "6 tábuas + 1 ferro"),
    ("Balde", "3 ferros em V"),
    ("Bússola", "4 ferros + 1 redstone"),
    ("Relógio", "4 ouros + 1 redstone"),
    ("Mesa de encantamentos", "1 livro + 2 diamantes + 4 obsidiana"),
    ("Bigorna", "3 blocos de ferro + 4 ferros"),
]

NAME_PARTS = (
    ["Luna", "Milo", "Nina", "Rui", "Inês", "Tomás", "Marta", "Leo",
     "Sofia", "Hugo", "Alice", "Duarte", "Beatriz", "Simão", "Clara"],
    ["Atrevido", "Valente", "do Vale", "Silva", "Costa", "Ferreira",
     "das Neves", "Pereira", "Rocha", "Mendes", "Cardoso", "Teixeira"],
)

LOREM_PT = (
    "O C_A OS é um ambiente de trabalho feito em Python pela C_A Studios. "
    "Tem terminal, aplicações, amigos, mensagens e um escudo de segurança. "
    "Este texto serve apenas como exemplo para preencher espaços enquanto "
    "o conteúdo verdadeiro não chega. Podes gerar mais frases sempre que "
    "precisares de testar tamanhos, margens e quebras de linha."
)


# --- Pure logic for the 20 apps added 2026-12-18 ---
def _num(v):
    return float(str(v).replace(",", "."))

def _calc_gorjeta(v):
    conta, pct, pessoas = _num(v[0]), _num(v[1]), max(1, int(_num(v[2])))
    total = conta * (1 + pct / 100)
    return f"Gorjeta: {conta*pct/100:.2f} €\nTotal: {total:.2f} €\nPor pessoa ({pessoas}): {total/pessoas:.2f} €"

def _calc_desconto(v):
    preco, pct = _num(v[0]), _num(v[1])
    return f"Desconto: {preco*pct/100:.2f} €\nPreço final: {preco*(1-pct/100):.2f} €"

def _calc_combustivel(v):
    km, consumo, preco = _num(v[0]), _num(v[1]), _num(v[2])
    litros = km * consumo / 100
    return f"Combustível: {litros:.1f} L\nCusto: {litros*preco:.2f} €"

def _calc_velocidade(v):
    kmh = _num(v[0])
    ritmo = 60 / kmh if kmh else 0
    return f"{kmh:g} km/h = {kmh/3.6:.2f} m/s\nRitmo: {int(ritmo)}:{int((ritmo%1)*60):02d} min/km"

def _calc_temperatura(v):
    c = _num(v[0])
    return f"{c:g} °C = {c*9/5+32:.1f} °F = {c+273.15:.1f} K"

def _calc_geometria(v):
    a, b = _num(v[0]), _num(v[1])
    return (f"Retângulo {a:g}×{b:g}: área {a*b:g}, perímetro {2*(a+b):g}\n"
            f"Círculo raio {a:g}: área {math.pi*a*a:.2f}, perímetro {2*math.pi*a:.2f}")

def _calc_pitagoras(v):
    a, b = _num(v[0]), _num(v[1])
    return f"Hipotenusa: {math.hypot(a,b):.3f}"

def _calc_equacao2(v):
    a, b, c = _num(v[0]), _num(v[1]), _num(v[2])
    if a == 0:
        return "a não pode ser 0."
    d = b*b - 4*a*c
    if d < 0:
        return f"Discriminante {d:g} < 0: sem raízes reais."
    r = math.sqrt(d)
    return f"Discriminante: {d:g}\nx1 = {(-b+r)/(2*a):g}\nx2 = {(-b-r)/(2*a):g}"

def _calc_media(v):
    notas = [_num(x) for x in v[0].replace(";", ",").split(",") if x.strip()]
    if not notas:
        return "Escreve pelo menos uma nota."
    return f"Notas: {len(notas)}\nMédia: {sum(notas)/len(notas):.2f}\nMin {min(notas):g} · Max {max(notas):g}"

def _is_prime(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1 if i == 2 else 2
    return True

def _calc_primos(v):
    n = int(_num(v[0]))
    nxt = n + 1
    while not _is_prime(nxt):
        nxt += 1
    return f"{n} {'é primo' if _is_prime(n) else 'não é primo'}.\nPrimo seguinte: {nxt}"

def _calc_fatorial(v):
    n, k = int(_num(v[0])), int(_num(v[1]))
    if not 0 <= n <= 170:
        return "n entre 0 e 170."
    comb = math.comb(n, k) if 0 <= k <= n else 0
    return f"{n}! = {math.factorial(n)}\nCombinações C({n},{k}) = {comb}"

def _calc_mdc(v):
    a, b = abs(int(_num(v[0]))), abs(int(_num(v[1])))
    g = math.gcd(a, b)
    return f"MDC({a},{b}) = {g}\nMMC = {a*b//g if g else 0}"

def _calc_fracoes(v):
    a, b = int(_num(v[0])), int(_num(v[1]))
    if b == 0:
        return "Denominador não pode ser 0."
    g = math.gcd(a, b)
    return f"{a}/{b} = {a//g}/{b//g} = {a/b:.4f}"

def _calc_viagem(v):
    km, kmh = _num(v[0]), _num(v[1])
    horas = km / kmh if kmh else 0
    return f"Tempo: {int(horas)}h {int((horas%1)*60):02d}min (sem paragens)"

def _calc_calorias(v):
    peso, altura, idade = _num(v[0]), _num(v[1]), _num(v[2])
    bmr = 10*peso + 6.25*altura - 5*idade + 5
    return (f"Metabolismo basal ≈ {bmr:.0f} kcal/dia\n"
            f"Manutenção (atividade leve) ≈ {bmr*1.375:.0f} kcal/dia\n"
            "Estimativa indicativa, não é conselho médico.")

def _calc_sono(v):
    h, m = [int(x) for x in v[0].split(":")]
    acordar = h*60 + m
    horas = []
    for ciclos in (6, 5, 4):
        t = (acordar - ciclos*90 - 15) % (24*60)
        horas.append(f"{ciclos} ciclos: deitar às {t//60:02d}:{t%60:02d}")
    return "\n".join(horas) + "\n(+15 min para adormecer)"

def _calc_bateria(v):
    mah, ma = _num(v[0]), _num(v[1])
    horas = mah / ma * 1.2 if ma else 0
    return f"Tempo estimado: {int(horas)}h {int((horas%1)*60):02d}min (com perdas)"

def _calc_tempo(v):
    s = int(_num(v[0]))
    d, s2 = divmod(s, 86400); h, s2 = divmod(s2, 3600); m, seg = divmod(s2, 60)
    return f"{s} s = {d}d {h}h {m}min {seg}s\n= {s/60:.1f} min = {s/3600:.2f} h"

def _calc_silabas(v):
    texto = v[0].lower()
    grupos = 0; dentro = False
    for ch in texto:
        vogal = ch in "aeiouáéíóúàèìòùâêîôûãõ"
        if vogal and not dentro:
            grupos += 1
        dentro = vogal
    return f"Estimativa: {max(grupos,1)} sílaba(s) em '{v[0]}' (contagem por grupos de vogais)."

BANDEIRAS = {
    "portugal": "verde e vermelho, com brasão",
    "espanha": "vermelho, amarelo, vermelho",
    "frança": "azul, branco, vermelho (vertical)",
    "itália": "verde, branco, vermelho (vertical)",
    "alemanha": "preto, vermelho, amarelo",
    "brasil": "verde, amarelo, azul com estrelas",
    "japão": "branco com círculo vermelho",
    "canadá": "vermelho e branco com folha de ácer",
}
def _calc_bandeiras(v):
    pais = v[0].strip().lower()
    if pais in BANDEIRAS:
        return f"Bandeira de {pais.title()}: {BANDEIRAS[pais]}."
    lista = ", ".join(p.title() for p in BANDEIRAS)
    return "Escreve um país para veres as cores: " + lista

class CAAStoreApp:
    def __init__(self, app_id):
        if app_id not in APP_NAMES:
            raise ValueError("ID de app desconhecido: " + app_id)
        self.app_id = app_id
        self.name = APP_NAMES[app_id]
        self.data_dir = Path.cwd()
        self.root = tk.Tk()
        self.root.title(self.name + " — C_A OS")
        self.root.geometry("760x540")
        self.root.minsize(520, 360)
        self.root.configure(bg="#142443")
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)
        self.style = ttk.Style(self.root)
        self.style.configure("TButton", font=(MOJANGLES, 10))
        self.style.configure("TLabel", font=(MOJANGLES, 10))
        self.style.configure("TEntry", font=(MOJANGLES, 10))
        self.style.configure("TCombobox", font=(MOJANGLES, 10))
        self.header = tk.Frame(self.root, bg="#101b31", height=48)
        self.header.pack(fill=tk.X)
        self.header.pack_propagate(False)
        tk.Label(
            self.header,
            text=self.name,
            bg="#101b31",
            fg="#f4f7ff",
            font=(MOJANGLES, 14, "bold"),
        ).pack(side=tk.LEFT, padx=14)
        tk.Button(
            self.header,
            text="Fechar",
            command=self.root.destroy,
            bg="#101b31",
            fg="#f4f7ff",
            activebackground="#9e2938",
            relief=tk.FLAT,
            font=(MOJANGLES, 9),
        ).pack(side=tk.RIGHT, padx=8)
        self.body = tk.Frame(self.root, bg="#142443", padx=16, pady=14)
        self.body.pack(fill=tk.BOTH, expand=True)
        self._build_app()

    def _label(self, text, parent=None):
        return tk.Label(
            parent or self.body,
            text=text,
            bg="#142443",
            fg="#f4f7ff",
            anchor="w",
            justify=tk.LEFT,
            font=(MOJANGLES, 10),
        )

    def _button(self, parent, text, command):
        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg="#3478f6",
            fg="white",
            activebackground="#4a89ff",
            relief=tk.FLAT,
            padx=10,
            pady=6,
            font=(MOJANGLES, 9),
        )
        return button

    def _build_app(self):
        builders = {
            "codepode": self._codepode,
            "calculator": self._calculator,
            "games": self._games,
            "calendar": self._calendar,
            "tasks": self._tasks,
            "timer": lambda: self._timer(300, "Temporizador"),
            "stopwatch": self._stopwatch,
            "converter": self._converter,
            "colors": self._colors,
            "text_stats": self._text_stats,
            "random": self._random_numbers,
            "system": self._system_info,
            "images": self._images,
            "pomodoro": lambda: self._timer(25 * 60, "Pomodoro"),
            "paixel": self._paixel,
            "memory": self._memory,
            "passwords": self._passwords,
            "morse": self._morse,
            "snake": self._snake,
            "notas_rapidas": self._notas_rapidas,
            "lista_compras": self._lista_compras,
            "habitos": self._habitos,
            "diario": self._diario,
            "despesas": self._despesas,
            "orcamento": self._orcamento,
            "moedas": self._moedas,
            "bases": self._bases,
            "binario": self._binario,
            "romano": self._romano,
            "percentagens": self._percentagens,
            "regra_tres": self._regra_tres,
            "imc": self._imc,
            "idade": self._idade,
            "datas": self._datas,
            "fuso": self._fuso,
            "uuid": self._uuid,
            "nomes": self._nomes,
            "dados": self._dados,
            "cara_coroa": self._cara_coroa,
            "roleta": self._roleta,
            "frase_passe": self._frase_passe,
            "json_format": self._json_format,
            "regex": self._regex,
            "markdown": self._markdown,
            "maiusculas": self._maiusculas,
            "inverter": self._inverter,
            "lorem": self._lorem,
            "hash_texto": self._hash_texto,
            "base64": self._base64,
            "codigo_barras": self._codigo_barras,
            "ip_local": self._ip_local,
            "disco": self._disco,
            "agua": self._agua,
            "tabuada": self._tabuada,
            "flashcards": self._flashcards,
            "quiz_mat": self._quiz_mat,
            "capitais": self._capitais,
            "forca": self._forca,
            "adivinha": self._adivinha,
            "reacao": self._reacao,
            "campo_minado": self._campo_minado,
            "grelha2048": self._grelha2048,
            "sudoku": self._sudoku,
            "desenho": self._desenho,
            "piano": self._piano,
            "metronomo": self._metronomo,
            "nether_coords": self._nether_coords,
            "encantamentos": self._encantamentos,
            "receitas_mc": self._receitas_mc,
            "gorjeta": lambda i="gorjeta": self._simple_app(i),
            "desconto": lambda i="desconto": self._simple_app(i),
            "combustivel": lambda i="combustivel": self._simple_app(i),
            "velocidade": lambda i="velocidade": self._simple_app(i),
            "temperatura": lambda i="temperatura": self._simple_app(i),
            "geometria": lambda i="geometria": self._simple_app(i),
            "pitagoras": lambda i="pitagoras": self._simple_app(i),
            "equacao2": lambda i="equacao2": self._simple_app(i),
            "media_notas": lambda i="media_notas": self._simple_app(i),
            "primos": lambda i="primos": self._simple_app(i),
            "fatorial": lambda i="fatorial": self._simple_app(i),
            "mdc_mmc": lambda i="mdc_mmc": self._simple_app(i),
            "fracoes": lambda i="fracoes": self._simple_app(i),
            "tempo_viagem": lambda i="tempo_viagem": self._simple_app(i),
            "calorias": lambda i="calorias": self._simple_app(i),
            "sono": lambda i="sono": self._simple_app(i),
            "bateria": lambda i="bateria": self._simple_app(i),
            "conversor_tempo": lambda i="conversor_tempo": self._simple_app(i),
            "silabas": lambda i="silabas": self._simple_app(i),
            "quiz_bandeiras": lambda i="quiz_bandeiras": self._simple_app(i),
        }
        builders[self.app_id]()

    def _codepode(self):
        toolbar = tk.Frame(self.body, bg="#142443")
        toolbar.pack(fill=tk.X)
        self.editor_path = None
        self._button(toolbar, "Abrir", self._editor_open).pack(side=tk.LEFT, padx=(0, 6))
        self._button(toolbar, "Guardar", self._editor_save).pack(side=tk.LEFT)
        self.editor = tk.Text(
            self.body,
            bg="#0d1930",
            fg="#f4f7ff",
            insertbackground="white",
            wrap=tk.NONE,
            font=(MOJANGLES, 11),
            undo=True,
        )
        self.editor.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

    def _editor_open(self):
        selected = filedialog.askopenfilename(
            initialdir=str(self.data_dir),
            filetypes=(("Ficheiros de texto", "*.txt *.py *.md *.json"), ("Todos", "*")),
        )
        if not selected:
            return
        path = Path(selected).resolve()
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            messagebox.showerror("CodePode", "Não foi possível abrir o ficheiro: " + str(error))
            return
        self.editor.delete("1.0", tk.END)
        self.editor.insert("1.0", text)
        self.editor_path = path

    def _editor_save(self):
        path = self.editor_path
        if path is None:
            selected = filedialog.asksaveasfilename(
                initialdir=str(self.data_dir),
                defaultextension=".txt",
                filetypes=(("Ficheiros de texto", "*.txt"), ("Todos", "*")),
            )
            if not selected:
                return
            path = Path(selected).resolve()
        try:
            path.write_text(self.editor.get("1.0", "end-1c"), encoding="utf-8")
        except OSError as error:
            messagebox.showerror("CodePode", "Não foi possível guardar: " + str(error))
            return
        self.editor_path = path

    def _calculator(self):
        expression = tk.StringVar()
        tk.Entry(
            self.body,
            textvariable=expression,
            justify=tk.RIGHT,
            font=(MOJANGLES, 24),
            bg="#0d1930",
            fg="white",
            insertbackground="white",
        ).pack(fill=tk.X, ipady=12, pady=(20, 10))
        result = self._label("Insere uma expressão aritmética.")
        result.pack(fill=tk.X, pady=8)

        def calculate(_event=None):
            try:
                result.configure(text=str(self._safe_expression(expression.get())))
            except (SyntaxError, ValueError, ArithmeticError, OverflowError) as error:
                result.configure(text="Expressão inválida: " + str(error))

        self._button(self.body, "Calcular", calculate).pack(anchor="e")
        self.root.bind("<Return>", calculate)

    @classmethod
    def _safe_expression(cls, text):
        operators = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.FloorDiv: operator.floordiv,
            ast.Mod: operator.mod,
            ast.Pow: operator.pow,
            ast.UAdd: operator.pos,
            ast.USub: operator.neg,
        }

        def visit(node):
            if isinstance(node, ast.Expression):
                return visit(node.body)
            if isinstance(node, ast.Constant) and type(node.value) in {int, float}:
                return node.value
            if isinstance(node, ast.BinOp) and type(node.op) in operators:
                left, right = visit(node.left), visit(node.right)
                if isinstance(node.op, ast.Pow) and abs(right) > 100:
                    raise ValueError("Expoente demasiado grande.")
                value = operators[type(node.op)](left, right)
                if not math.isfinite(value) or abs(value) > 1e100:
                    raise ValueError("Resultado fora dos limites.")
                return value
            if isinstance(node, ast.UnaryOp) and type(node.op) in operators:
                return operators[type(node.op)](visit(node.operand))
            raise ValueError("Só são permitidas operações aritméticas.")

        if len(text) > 200:
            raise ValueError("Expressão demasiado longa.")
        return visit(ast.parse(text, mode="eval"))

    def _games(self):
        tk.Label(
            self.body,
            text="Adivinha o número entre 1 e 100",
            bg="#142443",
            fg="#f4f7ff",
            font=(MOJANGLES, 14, "bold"),
        ).pack(anchor="w", pady=(5, 10))
        target = random.randint(1, 100)
        answer = tk.StringVar()
        tk.Entry(self.body, textvariable=answer, font=(MOJANGLES, 13)).pack(anchor="w")
        status = self._label("Escolhe um número.")
        status.pack(anchor="w", pady=8)

        def guess():
            try:
                value = int(answer.get())
                if not 1 <= value <= 100:
                    raise ValueError
            except ValueError:
                status.configure(text="Insere um inteiro entre 1 e 100.")
                return
            if value == target:
                status.configure(text="Acertaste! Clica para jogar novamente.")
            elif value < target:
                status.configure(text="Mais alto.")
            else:
                status.configure(text="Mais baixo.")

        self._button(self.body, "Tentar", guess).pack(anchor="w", pady=5)

    def _calendar(self):
        today = date.today()
        year, month = today.year, today.month
        tk.Label(
            self.body,
            text=calendar.month_name[month] + " " + str(year),
            bg="#142443",
            fg="#f4f7ff",
            font=(MOJANGLES, 18, "bold"),
        ).pack(pady=12)
        frame = tk.Frame(self.body, bg="#142443")
        frame.pack()
        for column, day in enumerate(("Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom")):
            self._label(day, frame).grid(row=0, column=column, padx=8, pady=5)
        for row, week in enumerate(calendar.monthcalendar(year, month), start=1):
            for column, value in enumerate(week):
                if value:
                    self._label(str(value), frame).grid(
                        row=row, column=column, padx=8, pady=5
                    )

    def _tasks(self):
        path = self.data_dir / "tasks.json"
        try:
            tasks = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(tasks, list) or not all(isinstance(item, str) for item in tasks):
                messagebox.showerror(
                    "Tarefas",
                    "O ficheiro de tarefas existe, mas tem um formato inválido.",
                )
                return
        except FileNotFoundError:
            tasks = []
        except (OSError, UnicodeError, ValueError) as error:
            messagebox.showerror(
                "Tarefas",
                "Não foi possível ler as tarefas: " + str(error),
            )
            return
        entry = tk.Entry(self.body, font=(MOJANGLES, 10))
        entry.pack(fill=tk.X, pady=(0, 8))
        listing = tk.Listbox(
            self.body,
            bg="#0d1930",
            fg="#f4f7ff",
            selectbackground="#3478f6",
            font=(MOJANGLES, 10),
        )
        listing.pack(fill=tk.BOTH, expand=True)
        for task in tasks:
            listing.insert(tk.END, task)

        def save():
            try:
                path.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")
            except OSError as error:
                messagebox.showerror("Tarefas", "Falha ao guardar: " + str(error))

        def add():
            value = entry.get().strip()
            if not value:
                return
            tasks.append(value)
            listing.insert(tk.END, value)
            entry.delete(0, tk.END)
            save()

        def remove():
            selection = listing.curselection()
            if not selection:
                return
            index = selection[0]
            listing.delete(index)
            tasks.pop(index)
            save()

        controls = tk.Frame(self.body, bg="#142443")
        controls.pack(fill=tk.X, pady=8)
        self._button(controls, "Adicionar", add).pack(side=tk.LEFT, padx=(0, 6))
        self._button(controls, "Remover selecionada", remove).pack(side=tk.LEFT)

    def _timer(self, seconds, title):
        remaining = [seconds]
        running = [False]
        display = tk.StringVar()
        label = tk.Label(
            self.body,
            textvariable=display,
            bg="#142443",
            fg="#f4f7ff",
            font=(MOJANGLES, 40, "bold"),
        )
        label.pack(expand=True)

        def update():
            minutes, secs = divmod(max(remaining[0], 0), 60)
            display.set("%02d:%02d" % (minutes, secs))

        def tick():
            if not running[0]:
                return
            remaining[0] -= 1
            update()
            if remaining[0] <= 0:
                running[0] = False
                messagebox.showinfo(title, title + " terminado.")
            else:
                self.root.after(1000, tick)

        def toggle():
            running[0] = not running[0]
            if running[0]:
                tick()

        controls = tk.Frame(self.body, bg="#142443")
        controls.pack(pady=10)
        self._button(controls, "Iniciar / Pausar", toggle).pack(side=tk.LEFT, padx=4)
        self._button(
            controls,
            "Repor",
            lambda: (running.__setitem__(0, False), remaining.__setitem__(0, seconds), update()),
        ).pack(side=tk.LEFT, padx=4)
        update()

    def _stopwatch(self):
        elapsed: List[float] = [0.0]
        started: List[Optional[float]] = [None]
        label_var = tk.StringVar(value="00:00.0")
        tk.Label(
            self.body,
            textvariable=label_var,
            bg="#142443",
            fg="#f4f7ff",
            font=(MOJANGLES, 42, "bold"),
        ).pack(expand=True)

        def tick():
            if started[0] is not None:
                elapsed_now = elapsed[0] + time.monotonic() - started[0]
                minutes = int(elapsed_now // 60)
                seconds = elapsed_now % 60
                label_var.set("%02d:%04.1f" % (minutes, seconds))
                self.root.after(100, tick)

        def toggle():
            if started[0] is None:
                started[0] = time.monotonic()
                tick()
            else:
                elapsed[0] += time.monotonic() - started[0]
                started[0] = None

        controls = tk.Frame(self.body, bg="#142443")
        controls.pack(pady=12)
        self._button(controls, "Iniciar / Parar", toggle).pack(side=tk.LEFT, padx=4)
        self._button(
            controls,
            "Repor",
            lambda: (elapsed.__setitem__(0, 0), started.__setitem__(0, None), label_var.set("00:00.0")),
        ).pack(side=tk.LEFT, padx=4)

    def _converter(self):
        units = {
            "metros": 1.0,
            "quilómetros": 1000.0,
            "centímetros": 0.01,
            "milhas": 1609.344,
            "pés": 0.3048,
            "quilogramas": 1.0,
            "gramas": 0.001,
            "libras": 0.45359237,
        }
        value = tk.StringVar(value="1")
        source = tk.StringVar(value="metros")
        target = tk.StringVar(value="quilómetros")
        for label, variable in (("Valor", value), ("De", source), ("Para", target)):
            self._label(label).pack(anchor="w", pady=(6, 2))
            if label == "Valor":
                tk.Entry(self.body, textvariable=variable).pack(fill=tk.X)
            else:
                ttk.Combobox(
                    self.body,
                    textvariable=variable,
                    values=list(units),
                    state="readonly",
                ).pack(fill=tk.X)
        result = self._label("")
        result.pack(anchor="w", pady=12)

        def convert():
            try:
                converted = float(value.get()) * units[source.get()] / units[target.get()]
                result.configure(text="Resultado: " + format(converted, ".8g"))
            except (ValueError, ZeroDivisionError) as error:
                result.configure(text="Valor inválido: " + str(error))

        self._button(self.body, "Converter", convert).pack(anchor="w")

    def _colors(self):
        selected = tk.StringVar(value="#3478f6")
        preview = tk.Label(
            self.body,
            text="#3478f6",
            bg="#3478f6",
            fg="white",
            font=(MOJANGLES, 22, "bold"),
            width=24,
            height=8,
        )
        preview.pack(expand=True, pady=15)

        def choose():
            _, color = colorchooser.askcolor(selected.get(), parent=self.root)
            if color:
                selected.set(color)
                preview.configure(text=color, bg=color)

        self._button(self.body, "Escolher cor", choose).pack()

    def _text_stats(self):
        text = tk.Text(
            self.body,
            bg="#0d1930",
            fg="#f4f7ff",
            insertbackground="white",
            font=(MOJANGLES, 10),
            wrap=tk.WORD,
        )
        text.pack(fill=tk.BOTH, expand=True)
        result = self._label("Escreve ou cola texto para analisar.")
        result.pack(fill=tk.X, pady=8)

        def analyze():
            value = text.get("1.0", "end-1c")
            words = value.split()
            result.configure(
                text="Caracteres: %d | Palavras: %d | Linhas: %d"
                % (len(value), len(words), len(value.splitlines()))
            )

        self._button(self.body, "Analisar", analyze).pack(anchor="e")

    def _random_numbers(self):
        start = tk.StringVar(value="1")
        end = tk.StringVar(value="100")
        amount = tk.StringVar(value="1")
        for label, value in (("Mínimo", start), ("Máximo", end), ("Quantidade", amount)):
            self._label(label).pack(anchor="w", pady=(8, 2))
            tk.Entry(self.body, textvariable=value).pack(fill=tk.X)
        result = self._label("")
        result.pack(fill=tk.X, pady=12)

        def generate():
            try:
                low, high, count = int(start.get()), int(end.get()), int(amount.get())
                if low > high or not 1 <= count <= 100:
                    raise ValueError("Intervalo inválido ou quantidade fora de 1-100.")
                result.configure(
                    text=", ".join(str(random.randint(low, high)) for _ in range(count))
                )
            except ValueError as error:
                result.configure(text="Valores inválidos: " + str(error))

        self._button(self.body, "Gerar", generate).pack(anchor="w")

    def _system_info(self):
        details = (
            ("Sistema", platform.platform()),
            ("Python", sys.version.split()[0]),
            ("Arquitetura", platform.machine()),
            ("Diretório de dados", str(self.data_dir)),
        )
        for label, value in details:
            self._label(label + ": " + value).pack(fill=tk.X, pady=7)

    def _images(self):
        preview = self._label("Escolhe uma imagem para a pré-visualizar.")
        preview.pack(fill=tk.BOTH, expand=True, pady=10)
        self.image_preview: Optional[tk.PhotoImage] = None

        def open_image():
            selected = filedialog.askopenfilename(
                initialdir=str(self.data_dir),
                filetypes=(("Imagens", "*.png *.gif *.ppm *.pgm"), ("Todos", "*")),
            )
            if not selected:
                return
            try:
                image = tk.PhotoImage(file=selected)
            except tk.TclError as error:
                messagebox.showerror("Imagens", "Não foi possível abrir: " + str(error))
                return
            preview.configure(image=image, text="")
            self.image_preview = image

        self._button(self.body, "Abrir imagem", open_image).pack(anchor="w")

    def _paixel(self):
        self._label(
            "Abre o chat oficial da PAixel no navegador. Nenhuma pergunta será "
            "enviada automaticamente."
        ).pack(fill=tk.X, pady=(20, 12))
        def open_paixel():
            opened = webbrowser.open_new_tab(
                "https://pixlet.netlify.app/pixelapps/aplica%C3%A7%C3%B5espremium/"
                "paixel/html-ai-project/"
            )
            if not opened:
                messagebox.showerror(
                    "PAixel AI",
                    "Não foi possível abrir o navegador predefinido.",
                )

        self._button(
            self.body,
            "Abrir PAixel",
            open_paixel,
        ).pack(anchor="w")

    def _memory(self):
        status = self._label("")
        status.pack(anchor="w", pady=(0, 10))
        grid = tk.Frame(self.body, bg="#142443")
        grid.pack()
        state = {"game": MemoryGame(), "locked": False}
        buttons = []

        def refresh():
            game = state["game"]
            for index, button in enumerate(buttons):
                if index in game.matched:
                    button.configure(
                        text=game.cards[index], bg="#1f6f43", state=tk.DISABLED
                    )
                elif index in game.face_up:
                    button.configure(text=game.cards[index], bg="#4a89ff")
                else:
                    button.configure(text="?", bg="#3478f6", state=tk.NORMAL)
            if game.won:
                status.configure(
                    text="Ganhaste em %d jogadas!" % game.moves
                )
            else:
                status.configure(
                    text="Jogadas: %d · Pares: %d/%d"
                    % (game.moves, len(game.matched) // 2, game.pairs)
                )

        def flip(index):
            if state["locked"]:
                return
            result = state["game"].flip(index)
            if result == "ignored":
                return
            refresh()
            if result == "miss":
                state["locked"] = True

                def hide():
                    state["game"].hide()
                    state["locked"] = False
                    refresh()

                self.root.after(700, hide)

        for index in range(16):
            button = tk.Button(
                grid,
                text="?",
                command=lambda index=index: flip(index),
                bg="#3478f6",
                fg="white",
                activebackground="#4a89ff",
                disabledforeground="white",
                relief=tk.FLAT,
                width=6,
                height=3,
                font=(MOJANGLES, 16, "bold"),
            )
            button.grid(row=index // 4, column=index % 4, padx=4, pady=4)
            buttons.append(button)

        def new_game():
            state["game"] = MemoryGame()
            state["locked"] = False
            refresh()

        self._button(self.body, "Novo jogo", new_game).pack(pady=12)
        refresh()

    def _passwords(self):
        length = tk.IntVar(value=16)
        options = {
            "lower": ("Minúsculas (a-z)", tk.BooleanVar(value=True)),
            "upper": ("Maiúsculas (A-Z)", tk.BooleanVar(value=True)),
            "digits": ("Dígitos (0-9)", tk.BooleanVar(value=True)),
            "symbols": ("Símbolos (!@#...)", tk.BooleanVar(value=True)),
        }
        self._label("Comprimento").pack(anchor="w", pady=(6, 2))
        tk.Spinbox(
            self.body, from_=8, to=64, textvariable=length, width=6,
            font=(MOJANGLES, 11),
        ).pack(anchor="w")
        for label, variable in options.values():
            tk.Checkbutton(
                self.body,
                text=label,
                variable=variable,
                bg="#142443",
                fg="#f4f7ff",
                selectcolor="#0d1930",
                activebackground="#142443",
                activeforeground="#f4f7ff",
                font=(MOJANGLES, 10),
            ).pack(anchor="w", pady=2)
        result = tk.StringVar()
        tk.Entry(
            self.body,
            textvariable=result,
            font=(MOJANGLES, 13),
            bg="#0d1930",
            fg="white",
            insertbackground="white",
        ).pack(fill=tk.X, ipady=8, pady=(14, 6))
        strength_label = self._label("")
        strength_label.pack(anchor="w")
        bar = tk.Canvas(
            self.body, width=240, height=14, bg="#0d1930", highlightthickness=0
        )
        bar.pack(anchor="w", pady=(4, 12))
        bar_colors = ("#d64545", "#e07b39", "#e3c341", "#57ab5a", "#2ea043")

        def show_strength(password):
            score, label = password_strength(password)
            strength_label.configure(text="Força: " + label)
            bar.delete("all")
            bar.create_rectangle(
                0, 0, 240 * (score + 1) / 5, 14,
                fill=bar_colors[score], outline="",
            )

        def generate():
            classes = tuple(
                name for name, (_label, variable) in options.items() if variable.get()
            )
            try:
                password = generate_password(length.get(), classes)
            except (ValueError, tk.TclError) as error:
                strength_label.configure(text=str(error))
                bar.delete("all")
                return
            result.set(password)
            show_strength(password)

        def copy_password():
            if not result.get():
                return
            self.root.clipboard_clear()
            self.root.clipboard_append(result.get())
            strength_label.configure(text="Palavra-passe copiada.")

        controls = tk.Frame(self.body, bg="#142443")
        controls.pack(anchor="w")
        self._button(controls, "Gerar", generate).pack(side=tk.LEFT, padx=(0, 6))
        self._button(controls, "Copiar", copy_password).pack(side=tk.LEFT)
        self._label(
            "Gerada neste computador com o módulo secrets do Python. "
            "Nunca é guardada nem enviada."
        ).pack(fill=tk.X, pady=(14, 0))
        generate()

    def _morse(self):
        self._label("Texto").pack(anchor="w", pady=(6, 2))
        text_box = tk.Text(
            self.body, height=4, bg="#0d1930", fg="#f4f7ff",
            insertbackground="white", font=(MOJANGLES, 11), wrap=tk.WORD,
        )
        text_box.pack(fill=tk.X)
        controls = tk.Frame(self.body, bg="#142443")
        controls.pack(anchor="w", pady=10)
        self._label("Código Morse").pack(anchor="w", pady=(2, 2))
        morse_box = tk.Text(
            self.body, height=4, bg="#0d1930", fg="#f4f7ff",
            insertbackground="white", font=(MOJANGLES, 11), wrap=tk.WORD,
        )
        morse_box.pack(fill=tk.X)

        def to_morse():
            morse_box.delete("1.0", tk.END)
            morse_box.insert("1.0", text_to_morse(text_box.get("1.0", "end-1c")))

        def to_text():
            text_box.delete("1.0", tk.END)
            text_box.insert("1.0", morse_to_text(morse_box.get("1.0", "end-1c")))

        def clear():
            text_box.delete("1.0", tk.END)
            morse_box.delete("1.0", tk.END)

        self._button(controls, "Texto → Morse", to_morse).pack(side=tk.LEFT, padx=(0, 6))
        self._button(controls, "Morse → Texto", to_text).pack(side=tk.LEFT, padx=(0, 6))
        self._button(controls, "Limpar", clear).pack(side=tk.LEFT)
        self._label(
            "Letras A-Z (acentos simplificados: Á vira A, Ç vira C), "
            "dígitos e pontuação comum. Palavras separadas por « / »."
        ).pack(fill=tk.X, pady=(12, 0))

    def _snake(self):
        cell = 20
        status = self._label("")
        status.pack(anchor="w", pady=(0, 8))
        canvas = tk.Canvas(
            self.body, width=20 * cell, height=15 * cell,
            bg="#0d1930", highlightthickness=0,
        )
        canvas.pack()
        state = {"game": SnakeGame(), "running": False, "job": None}

        def draw():
            game = state["game"]
            canvas.delete("all")
            if game.food is not None:
                x, y = game.food
                canvas.create_rectangle(
                    x * cell + 2, y * cell + 2,
                    (x + 1) * cell - 2, (y + 1) * cell - 2,
                    fill="#ff6b2c", outline="",
                )
            for position, (x, y) in enumerate(game.snake):
                canvas.create_rectangle(
                    x * cell + 1, y * cell + 1,
                    (x + 1) * cell - 1, (y + 1) * cell - 1,
                    fill="#7ee787" if position == 0 else "#2ea043",
                    outline="",
                )
            if not game.alive:
                status.configure(
                    text="Fim do jogo! Pontos: %d. Clica em Novo jogo." % game.score
                )
            elif state["running"]:
                status.configure(text="Pontos: %d" % game.score)
            else:
                status.configure(
                    text="Pontos: %d · Pausa (espaço para continuar)" % game.score
                )

        def tick():
            state["job"] = None
            if not state["running"]:
                return
            if not state["game"].step():
                state["running"] = False
                draw()
                return
            draw()
            state["job"] = self.root.after(130, tick)

        def start():
            if state["job"] is not None:
                self.root.after_cancel(state["job"])
                state["job"] = None
            state["game"] = SnakeGame()
            state["running"] = True
            draw()
            state["job"] = self.root.after(130, tick)
            self.root.focus_set()

        def toggle_pause():
            game = state["game"]
            if not game.alive:
                return
            state["running"] = not state["running"]
            if state["running"]:
                state["job"] = self.root.after(130, tick)
            elif state["job"] is not None:
                self.root.after_cancel(state["job"])
                state["job"] = None
            draw()
            self.root.focus_set()

        controls = tk.Frame(self.body, bg="#142443")
        controls.pack(anchor="w", pady=10)
        self._button(controls, "Novo jogo", start).pack(side=tk.LEFT, padx=(0, 6))
        self._button(controls, "Pausar / Continuar", toggle_pause).pack(side=tk.LEFT)
        self._label("Setas ou WASD para virar. Espaço pausa.").pack(anchor="w")

        def turn(dx, dy):
            state["game"].set_direction(dx, dy)

        for keys, direction in (
            (("<Up>", "<w>", "<W>"), (0, -1)),
            (("<Down>", "<s>", "<S>"), (0, 1)),
            (("<Left>", "<a>", "<A>"), (-1, 0)),
            (("<Right>", "<d>", "<D>"), (1, 0)),
        ):
            for key in keys:
                self.root.bind(
                    key, lambda _event, d=direction: turn(*d)
                )
        self.root.bind("<space>", lambda _event: toggle_pause())

        def cancel_job(event):
            if event.widget is self.root and state["job"] is not None:
                self.root.after_cancel(state["job"])
                state["job"] = None

        self.root.bind("<Destroy>", cancel_job)
        draw()
        state["running"] = True
        state["job"] = self.root.after(130, tick)
        self.root.focus_set()

    # --- helpers for the 50 apps added 2026-12-15 ---

    def _field(self, label, default=""):
        self._label(label).pack(anchor="w", pady=(6, 0))
        entry = ttk.Entry(self.body)
        entry.insert(0, default)
        entry.pack(fill=tk.X)
        return entry

    def _result(self):
        label = self._label("")
        label.configure(wraplength=680)
        label.pack(anchor="w", pady=10)
        return label

    def _action(self, text, command):
        self._button(self.body, text, command).pack(anchor="w", pady=6)

    def _text_box(self, height=10):
        box = tk.Text(self.body, height=height, bg="#0d1830", fg="#f4f7ff",
                      insertbackground="#f4f7ff", font=(MOJANGLES, 10))
        box.pack(fill=tk.BOTH, expand=True, pady=6)
        return box

    def _load_json(self, filename, fallback):
        try:
            return json.loads((self.data_dir / filename).read_text("utf-8"))
        except Exception:
            return fallback

    def _save_json(self, filename, data):
        try:
            (self.data_dir / filename).write_text(
                json.dumps(data, ensure_ascii=False), "utf-8")
        except Exception:
            pass

    def _list_app(self, filename, placeholder, with_value=False):
        items = self._load_json(filename, [])
        listbox = tk.Listbox(self.body, bg="#0d1830", fg="#f4f7ff",
                             font=(MOJANGLES, 10), height=12)
        listbox.pack(fill=tk.BOTH, expand=True)
        entry = self._field(placeholder)
        value_entry = self._field("Valor (€)") if with_value else None
        total = self._result()

        def refresh():
            listbox.delete(0, tk.END)
            for item in items:
                if with_value:
                    listbox.insert(tk.END, f"{item['nome']} — {item['valor']:.2f} €")
                elif isinstance(item, dict):
                    listbox.insert(tk.END, item.get("texto", ""))
                else:
                    listbox.insert(tk.END, str(item))
            if with_value:
                total.configure(
                    text=f"Total: {sum(i['valor'] for i in items):.2f} €")

        def add(_event=None):
            text = entry.get().strip()
            if not text:
                return
            if with_value:
                try:
                    value = float(value_entry.get().replace(",", "."))
                except ValueError:
                    total.configure(text="Valor inválido.")
                    return
                items.append({"nome": text, "valor": value})
                value_entry.delete(0, tk.END)
            else:
                items.append(text)
            entry.delete(0, tk.END)
            self._save_json(filename, items)
            refresh()

        def remove():
            selection = listbox.curselection()
            if selection:
                del items[selection[0]]
                self._save_json(filename, items)
                refresh()

        entry.bind("<Return>", add)
        row = tk.Frame(self.body, bg="#142443")
        row.pack(anchor="w", pady=6)
        self._button(row, "Adicionar", add).pack(side=tk.LEFT, padx=(0, 6))
        self._button(row, "Remover selecionado", remove).pack(side=tk.LEFT)
        refresh()

    def _notas_rapidas(self):
        self._list_app("notas.json", "Nova nota")

    def _lista_compras(self):
        self._list_app("compras.json", "Artigo a comprar")

    def _despesas(self):
        self._list_app("despesas.json", "Despesa", with_value=True)

    def _habitos(self):
        habits = self._load_json("habitos.json", [])
        listbox = tk.Listbox(self.body, bg="#0d1830", fg="#f4f7ff",
                             font=(MOJANGLES, 10), height=10)
        listbox.pack(fill=tk.BOTH, expand=True)
        entry = self._field("Novo hábito")
        today = date.today().isoformat()

        def streak(days):
            count, cursor = 0, date.today()
            day_set = set(days)
            if cursor.isoformat() not in day_set:
                cursor = date.fromordinal(cursor.toordinal() - 1)
            while cursor.isoformat() in day_set:
                count += 1
                cursor = date.fromordinal(cursor.toordinal() - 1)
            return count

        def refresh():
            listbox.delete(0, tk.END)
            for habit in habits:
                done = "✓ hoje" if today in habit["dias"] else "por fazer"
                listbox.insert(
                    tk.END,
                    f"{habit['nome']} — {done} · sequência {streak(habit['dias'])}")

        def add():
            text = entry.get().strip()
            if text:
                habits.append({"nome": text, "dias": []})
                entry.delete(0, tk.END)
                self._save_json("habitos.json", habits)
                refresh()

        def mark():
            selection = listbox.curselection()
            if selection:
                days = habits[selection[0]]["dias"]
                if today not in days:
                    days.append(today)
                self._save_json("habitos.json", habits)
                refresh()

        row = tk.Frame(self.body, bg="#142443")
        row.pack(anchor="w", pady=6)
        self._button(row, "Adicionar", add).pack(side=tk.LEFT, padx=(0, 6))
        self._button(row, "Feito hoje", mark).pack(side=tk.LEFT)
        refresh()

    def _diario(self):
        entries = self._load_json("diario.json", {})
        today = date.today().isoformat()
        self._label(f"Entrada de hoje ({today})").pack(anchor="w")
        box = self._text_box(12)
        box.insert("1.0", entries.get(today, ""))
        status = self._result()

        def save():
            entries[today] = box.get("1.0", tk.END).strip()
            self._save_json("diario.json", entries)
            status.configure(
                text=f"Guardado. Tens {len(entries)} dia(s) no diário.")

        self._action("Guardar entrada", save)

    def _orcamento(self):
        income = self._field("Rendimento mensal (€)", "1000")
        housing = self._field("Casa (€)", "350")
        food = self._field("Comida (€)", "250")
        transport = self._field("Transportes (€)", "80")
        fun = self._field("Lazer (€)", "100")
        result = self._result()

        def calculate():
            try:
                values = [float(e.get().replace(",", "."))
                          for e in (income, housing, food, transport, fun)]
            except ValueError:
                result.configure(text="Números inválidos.")
                return
            spent = sum(values[1:])
            left = values[0] - spent
            result.configure(text=(
                f"Despesas: {spent:.2f} € · Sobram: {left:.2f} € "
                f"({(left / values[0] * 100 if values[0] else 0):.0f}% do "
                "rendimento). Regra 50/30/20: necessidades/lazer/poupança."))

        self._action("Calcular", calculate)
        calculate()

    def _moedas(self):
        amount = self._field("Valor", "10")
        self._label("De / Para").pack(anchor="w", pady=(6, 0))
        row = tk.Frame(self.body, bg="#142443")
        row.pack(fill=tk.X)
        source = ttk.Combobox(row, values=list(CURRENCY_RATES_EUR),
                              state="readonly", width=8)
        source.set("EUR")
        source.pack(side=tk.LEFT, padx=(0, 6))
        target = ttk.Combobox(row, values=list(CURRENCY_RATES_EUR),
                              state="readonly", width=8)
        target.set("USD")
        target.pack(side=tk.LEFT)
        result = self._result()

        def convert():
            try:
                value = float(amount.get().replace(",", "."))
                converted = convert_currency(value, source.get(), target.get())
            except ValueError as error:
                result.configure(text=str(error))
                return
            result.configure(text=(
                f"{value:.2f} {source.get()} ≈ {converted:.2f} {target.get()}\n"
                "Taxas offline indicativas — confirma a taxa real no banco."))

        self._action("Converter", convert)
        convert()

    def _bases(self):
        entry = self._field("Número decimal", "255")
        result = self._result()

        def convert():
            try:
                number = int(entry.get().strip(), 10)
            except ValueError:
                result.configure(text="Número decimal inválido.")
                return
            result.configure(text=(
                f"Binário: {number:b}\nOctal: {number:o}\n"
                f"Decimal: {number}\nHexadecimal: {number:X}"))

        self._action("Converter", convert)
        convert()

    def _binario(self):
        box = self._text_box(6)
        box.insert("1.0", "Olá")
        result = self._result()

        def to_binary():
            text = box.get("1.0", tk.END).strip()
            result.configure(text=" ".join(
                format(byte, "08b") for byte in text.encode("utf-8")))

        def to_text():
            bits = box.get("1.0", tk.END).split()
            try:
                data = bytes(int(chunk, 2) for chunk in bits)
                result.configure(text=data.decode("utf-8"))
            except Exception:
                result.configure(text="Binário inválido (grupos de 8 bits).")

        row = tk.Frame(self.body, bg="#142443")
        row.pack(anchor="w", pady=6)
        self._button(row, "Texto → binário", to_binary).pack(
            side=tk.LEFT, padx=(0, 6))
        self._button(row, "Binário → texto", to_text).pack(side=tk.LEFT)

    def _romano(self):
        entry = self._field("Número (árabe ou romano)", "2026")
        result = self._result()

        def convert():
            text = entry.get().strip()
            try:
                if text.isdigit():
                    result.configure(text=f"{text} = {to_roman(int(text))}")
                else:
                    result.configure(text=f"{text.upper()} = {from_roman(text)}")
            except ValueError as error:
                result.configure(text=str(error))

        self._action("Converter", convert)
        convert()

    def _percentagens(self):
        part = self._field("Valor", "25")
        whole = self._field("Total", "200")
        result = self._result()

        def calculate():
            try:
                p, w = float(part.get()), float(whole.get())
                result.configure(text=(
                    f"{p} é {p / w * 100:.2f}% de {w}.\n"
                    f"{p}% de {w} é {w * p / 100:.2f}."))
            except (ValueError, ZeroDivisionError):
                result.configure(text="Números inválidos.")

        self._action("Calcular", calculate)
        calculate()

    def _regra_tres(self):
        a = self._field("Se A é", "2")
        b = self._field("corresponde a B", "10")
        c = self._field("então C", "5")
        result = self._result()

        def calculate():
            try:
                av, bv, cv = float(a.get()), float(b.get()), float(c.get())
                result.configure(text=f"{cv} corresponde a {bv * cv / av:.4g}.")
            except (ValueError, ZeroDivisionError):
                result.configure(text="Números inválidos (A não pode ser 0).")

        self._action("Calcular", calculate)
        calculate()

    def _imc(self):
        weight = self._field("Peso (kg)", "60")
        height = self._field("Altura (m)", "1.70")
        result = self._result()

        def calculate():
            try:
                value, label = bmi(float(weight.get().replace(",", ".")),
                                   float(height.get().replace(",", ".")))
                result.configure(text=f"IMC: {value:.1f} — {label}.")
            except ValueError as error:
                result.configure(text=str(error))

        self._action("Calcular", calculate)
        calculate()

    def _idade(self):
        entry = self._field("Data de nascimento (AAAA-MM-DD)", "2014-01-01")
        result = self._result()

        def calculate():
            try:
                born = date.fromisoformat(entry.get().strip())
            except ValueError:
                result.configure(text="Data inválida (AAAA-MM-DD).")
                return
            today = date.today()
            years = today.year - born.year - (
                (today.month, today.day) < (born.month, born.day))
            days = (today - born).days
            result.configure(text=(
                f"Tens {years} anos ({days} dias de vida)."))

        self._action("Calcular", calculate)
        calculate()

    def _datas(self):
        start = self._field("Data inicial (AAAA-MM-DD)", date.today().isoformat())
        end = self._field("Data final (AAAA-MM-DD)", "2027-01-05")
        result = self._result()

        def calculate():
            try:
                first = date.fromisoformat(start.get().strip())
                second = date.fromisoformat(end.get().strip())
            except ValueError:
                result.configure(text="Datas inválidas (AAAA-MM-DD).")
                return
            delta = (second - first).days
            result.configure(text=(
                f"{abs(delta)} dia(s) entre as datas"
                + (" (a final é antes da inicial)." if delta < 0 else ".")))

        self._action("Calcular", calculate)
        calculate()

    def _fuso(self):
        cities = [("Lisboa", 0), ("Londres", 0), ("Paris", 1), ("Luanda", 1),
                  ("Maputo", 2), ("Nova Iorque", -5), ("São Paulo", -3),
                  ("Tóquio", 9), ("Sydney", 10)]
        label = self._result()

        def refresh():
            now = time.gmtime()
            lines = []
            for city, offset in cities:
                hour = (now.tm_hour + offset) % 24
                lines.append(f"{city}: {hour:02d}:{now.tm_min:02d}")
            label.configure(text="\n".join(lines) + (
                "\nOffsets fixos (sem horário de verão)."))

        self._action("Atualizar", refresh)
        refresh()

    def _uuid(self):
        import uuid as uuid_module
        result = self._result()

        def generate():
            result.configure(text="\n".join(
                str(uuid_module.uuid4()) for _ in range(5)))

        self._action("Gerar 5 UUIDs", generate)
        generate()

    def _nomes(self):
        result = self._result()

        def generate():
            first, last = NAME_PARTS
            result.configure(text="\n".join(
                f"{random.choice(first)} {random.choice(last)}"
                for _ in range(8)))

        self._action("Gerar nomes", generate)
        generate()

    def _dados(self):
        sides = self._field("Lados do dado", "6")
        count = self._field("Quantos dados", "2")
        result = self._result()

        def roll():
            try:
                s, n = int(sides.get()), int(count.get())
                if not (2 <= s <= 1000 and 1 <= n <= 50):
                    raise ValueError
            except ValueError:
                result.configure(text="Lados 2–1000, dados 1–50.")
                return
            rolls = [random.randint(1, s) for _ in range(n)]
            result.configure(text=(
                "🎲 " + " + ".join(str(r) for r in rolls)
                + f" = {sum(rolls)}"))

        self._action("Lançar", roll)
        roll()

    def _cara_coroa(self):
        result = self._result()
        score = {"cara": 0, "coroa": 0}

        def flip():
            side = random.choice(["cara", "coroa"])
            score[side] += 1
            result.configure(text=(
                f"🪙 {side.capitalize()}!  "
                f"(cara {score['cara']} · coroa {score['coroa']})"))

        self._action("Lançar moeda", flip)
        flip()

    def _roleta(self):
        box = self._text_box(8)
        box.insert("1.0", "Pizza\nSushi\nHambúrguer\nSalada")
        result = self._result()

        def spin():
            options = [line.strip() for line in
                       box.get("1.0", tk.END).splitlines() if line.strip()]
            result.configure(text=(
                f"🎡 {random.choice(options)}" if options
                else "Escreve pelo menos uma opção."))

        self._action("Rodar a roleta", spin)

    def _frase_passe(self):
        words = ("rio", "lua", "casa", "vento", "pedra", "flor", "mar",
                 "sol", "nuvem", "livro", "ponte", "campo", "estrela",
                 "caminho", "jardim", "montanha", "rio", "fogo", "neve")
        result = self._result()

        def generate():
            phrase = "-".join(secrets.choice(words) for _ in range(4))
            phrase += "-" + str(secrets.randbelow(90) + 10)
            result.configure(text=(
                phrase + "\nNão é guardada em lado nenhum."))

        self._action("Gerar frase-passe", generate)
        generate()

    def _json_format(self):
        box = self._text_box(12)
        box.insert("1.0", '{"nome":"C_A OS","versao":0.1}')
        result = self._result()

        def format_json():
            try:
                data = json.loads(box.get("1.0", tk.END))
            except json.JSONDecodeError as error:
                result.configure(text=f"JSON inválido: {error}")
                return
            box.delete("1.0", tk.END)
            box.insert("1.0", json.dumps(data, indent=2, ensure_ascii=False))
            result.configure(text="JSON válido e formatado.")

        self._action("Formatar e validar", format_json)

    def _regex(self):
        pattern = self._field("Expressão regular", r"\d+")
        box = self._text_box(6)
        box.insert("1.0", "Tenho 12 maçãs e 3 peras.")
        result = self._result()

        def test():
            import re as regex_module
            try:
                matches = regex_module.findall(
                    pattern.get(), box.get("1.0", tk.END))
            except regex_module.error as error:
                result.configure(text=f"Regex inválida: {error}")
                return
            result.configure(text=(
                f"{len(matches)} correspondência(s): "
                + ", ".join(str(m) for m in matches[:20])))

        self._action("Testar", test)
        test()

    def _markdown(self):
        box = self._text_box(8)
        box.insert("1.0", "# Título\n\nTexto com **negrito** e *itálico*.\n"
                          "- item um\n- item dois")
        preview = self._text_box(8)

        def render():
            lines = []
            for line in box.get("1.0", tk.END).splitlines():
                if line.startswith("# "):
                    lines.append(line[2:].upper())
                elif line.startswith("## "):
                    lines.append(line[3:])
                elif line.startswith("- "):
                    lines.append("• " + line[2:])
                else:
                    lines.append(line.replace("**", "").replace("*", ""))
            preview.delete("1.0", tk.END)
            preview.insert("1.0", "\n".join(lines))

        self._action("Pré-visualizar", render)
        render()

    def _maiusculas(self):
        box = self._text_box(6)
        box.insert("1.0", "Olá mundo do C_A OS")
        result = self._result()

        def transform(kind):
            text = box.get("1.0", tk.END).strip()
            result.configure(text={
                "upper": text.upper(), "lower": text.lower(),
                "title": text.title(), "sentence": text.capitalize(),
            }[kind])

        row = tk.Frame(self.body, bg="#142443")
        row.pack(anchor="w", pady=6)
        for label, kind in (("MAIÚSCULAS", "upper"), ("minúsculas", "lower"),
                            ("Título", "title"), ("Frase", "sentence")):
            self._button(row, label,
                         lambda k=kind: transform(k)).pack(
                             side=tk.LEFT, padx=(0, 6))

    def _inverter(self):
        box = self._text_box(6)
        box.insert("1.0", "Olá mundo")
        result = self._result()

        def invert():
            text = box.get("1.0", tk.END).strip()
            result.configure(text=(
                text[::-1] + "\n" + " ".join(text.split()[::-1])))

        self._action("Inverter", invert)
        invert()

    def _lorem(self):
        count = self._field("Frases", "3")
        result = self._result()
        result.configure(wraplength=680)

        def generate():
            try:
                n = max(1, min(50, int(count.get())))
            except ValueError:
                result.configure(text="Número inválido.")
                return
            sentences = [s.strip() for s in LOREM_PT.split(".") if s.strip()]
            result.configure(text=". ".join(
                random.choice(sentences) for _ in range(n)) + ".")

        self._action("Gerar texto", generate)
        generate()

    def _hash_texto(self):
        import hashlib
        box = self._text_box(5)
        box.insert("1.0", "C_A OS")
        result = self._result()

        def compute():
            data = box.get("1.0", tk.END).strip().encode("utf-8")
            result.configure(text=(
                f"MD5: {hashlib.md5(data).hexdigest()}\n"
                f"SHA-1: {hashlib.sha1(data).hexdigest()}\n"
                f"SHA-256: {hashlib.sha256(data).hexdigest()}"))

        self._action("Calcular hashes", compute)
        compute()

    def _base64(self):
        import base64 as base64_module
        box = self._text_box(6)
        box.insert("1.0", "Olá C_A OS")
        result = self._result()

        def encode():
            data = box.get("1.0", tk.END).strip().encode("utf-8")
            result.configure(text=base64_module.b64encode(data).decode())

        def decode():
            try:
                data = base64_module.b64decode(
                    box.get("1.0", tk.END).strip(), validate=True)
                result.configure(text=data.decode("utf-8"))
            except Exception:
                result.configure(text="Base64 inválido.")

        row = tk.Frame(self.body, bg="#142443")
        row.pack(anchor="w", pady=6)
        self._button(row, "Codificar", encode).pack(side=tk.LEFT, padx=(0, 6))
        self._button(row, "Descodificar", decode).pack(side=tk.LEFT)

    def _codigo_barras(self):
        entry = self._field("Texto (letras/números)", "CA-OS-2026")
        canvas = tk.Canvas(self.body, height=140, bg="white")
        canvas.pack(fill=tk.X, pady=8)
        result = self._result()

        def draw():
            canvas.delete("all")
            try:
                bars = code39_bars(entry.get().strip())
            except ValueError as error:
                result.configure(text=str(error))
                return
            unit = max(1, 680 // sum(width for _b, width in bars))
            x = 10
            for is_bar, width in bars:
                if is_bar:
                    canvas.create_rectangle(
                        x, 10, x + width * unit, 110, fill="black", outline="")
                x += width * unit
            canvas.create_text(340, 128, text=entry.get().strip().upper(),
                               fill="black", font=(MOJANGLES, 11))
            result.configure(text="Código de barras Code 39 gerado.")

        self._action("Gerar", draw)
        draw()

    def _ip_local(self):
        import socket
        result = self._result()

        def refresh():
            hostname = socket.gethostname()
            try:
                probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                probe.connect(("8.8.8.8", 80))
                address = probe.getsockname()[0]
                probe.close()
            except OSError:
                address = "sem rede"
            result.configure(text=(
                f"Nome da máquina: {hostname}\nIP local: {address}"))

        self._action("Atualizar", refresh)
        refresh()

    def _disco(self):
        import shutil
        result = self._result()

        def refresh():
            usage = shutil.disk_usage(str(self.data_dir))
            gb = 1024 ** 3
            result.configure(text=(
                f"Total: {usage.total / gb:.1f} GB\n"
                f"Usado: {usage.used / gb:.1f} GB\n"
                f"Livre: {usage.free / gb:.1f} GB"))

        self._action("Atualizar", refresh)
        refresh()

    def _agua(self):
        weight = self._field("Peso (kg)", "60")
        result = self._result()

        def calculate():
            try:
                kg = float(weight.get().replace(",", "."))
                if kg <= 0:
                    raise ValueError
            except ValueError:
                result.configure(text="Peso inválido.")
                return
            litres = kg * 0.035
            result.configure(text=(
                f"Cerca de {litres:.1f} litros por dia "
                f"({litres * 4:.0f} copos de 250 ml). Guia geral, "
                "não é conselho médico."))

        self._action("Calcular", calculate)
        calculate()

    def _tabuada(self):
        state = {"score": 0, "total": 0, "answer": 0}
        question = self._result()
        entry = self._field("Resposta")
        feedback = self._result()

        def new_question():
            a, b = random.randint(2, 12), random.randint(2, 12)
            state["answer"] = a * b
            question.configure(text=f"Quanto é {a} × {b}?")
            entry.delete(0, tk.END)

        def check():
            try:
                given = int(entry.get())
            except ValueError:
                feedback.configure(text="Escreve um número.")
                return
            state["total"] += 1
            if given == state["answer"]:
                state["score"] += 1
                feedback.configure(text="Certo! 🎉")
            else:
                feedback.configure(
                    text=f"Era {state['answer']}. Continua!")
            feedback.configure(text=feedback.cget("text") + (
                f"  ({state['score']}/{state['total']})"))
            new_question()

        entry.bind("<Return>", lambda _e: check())
        self._action("Responder", check)
        new_question()

    def _flashcards(self):
        cards = self._load_json("flashcards.json", [
            {"frente": "Capital de Portugal?", "verso": "Lisboa"},
            {"frente": "2 + 2?", "verso": "4"},
        ])
        state = {"index": 0, "flipped": False}
        card = self._result()
        card.configure(font=(MOJANGLES, 16, "bold"))

        def show():
            if not cards:
                card.configure(text="Sem cartões. Adiciona um abaixo.")
                return
            current = cards[state["index"] % len(cards)]
            side = "verso" if state["flipped"] else "frente"
            card.configure(text=current[side] + (
                f"\n({state['index'] % len(cards) + 1}/{len(cards)})"))

        def flip():
            state["flipped"] = not state["flipped"]
            show()

        def next_card():
            state["index"] += 1
            state["flipped"] = False
            show()

        front = self._field("Frente do cartão")
        back = self._field("Verso do cartão")

        def add():
            if front.get().strip() and back.get().strip():
                cards.append({"frente": front.get().strip(),
                              "verso": back.get().strip()})
                front.delete(0, tk.END)
                back.delete(0, tk.END)
                self._save_json("flashcards.json", cards)
                show()

        row = tk.Frame(self.body, bg="#142443")
        row.pack(anchor="w", pady=6)
        self._button(row, "Virar", flip).pack(side=tk.LEFT, padx=(0, 6))
        self._button(row, "Seguinte", next_card).pack(side=tk.LEFT, padx=(0, 6))
        self._button(row, "Adicionar cartão", add).pack(side=tk.LEFT)
        show()

    def _quiz(self, make_question):
        state = {"score": 0, "total": 0, "answer": ""}
        question = self._result()
        question.configure(font=(MOJANGLES, 13, "bold"))
        entry = self._field("Resposta")
        feedback = self._result()

        def new_question():
            text, answer = make_question()
            state["answer"] = str(answer)
            question.configure(text=text)
            entry.delete(0, tk.END)

        def check():
            given = entry.get().strip()
            state["total"] += 1
            if given.lower() == state["answer"].lower():
                state["score"] += 1
                feedback.configure(text="Certo! 🎉")
            else:
                feedback.configure(text=f"Era: {state['answer']}")
            feedback.configure(text=feedback.cget("text") + (
                f"  ({state['score']}/{state['total']})"))
            new_question()

        entry.bind("<Return>", lambda _e: check())
        self._action("Responder", check)
        new_question()

    def _quiz_mat(self):
        def make():
            op = random.choice(["+", "-", "×"])
            a, b = random.randint(3, 99), random.randint(3, 99)
            if op == "×":
                a, b = random.randint(3, 15), random.randint(3, 15)
            answer = {"+" : a + b, "-": a - b, "×": a * b}[op]
            return f"Quanto é {a} {op} {b}?", answer
        self._quiz(make)

    def _capitais(self):
        def make():
            country, capital = random.choice(CAPITALS)
            return f"Qual é a capital de {country}?", capital
        self._quiz(make)

    def _forca(self):
        state = {}

        def new_game():
            state["word"] = random.choice(HANGMAN_WORDS)
            state["guessed"] = set()
            state["lives"] = 6
            refresh()

        display = self._result()
        display.configure(font=(MOJANGLES, 16, "bold"))
        entry = self._field("Letra")

        def refresh(message=""):
            word = state["word"]
            shown = " ".join(
                ch if ch in state["guessed"] else "_" for ch in word)
            display.configure(text=(
                f"{shown}\nVidas: {'❤️' * state['lives']}\n{message}"))

        def guess():
            letter = entry.get().strip().lower()[:1]
            entry.delete(0, tk.END)
            if not letter or letter in state["guessed"] or state["lives"] <= 0:
                return
            state["guessed"].add(letter)
            if letter not in state["word"]:
                state["lives"] -= 1
            if all(ch in state["guessed"] for ch in state["word"]):
                refresh("Ganhaste! 🎉")
            elif state["lives"] <= 0:
                refresh(f"Perdeste. Era: {state['word']}")
            else:
                refresh()

        entry.bind("<Return>", lambda _e: guess())
        row = tk.Frame(self.body, bg="#142443")
        row.pack(anchor="w", pady=6)
        self._button(row, "Adivinhar", guess).pack(side=tk.LEFT, padx=(0, 6))
        self._button(row, "Novo jogo", new_game).pack(side=tk.LEFT)
        new_game()

    def _adivinha(self):
        state = {"secret": random.randint(1, 100), "tries": 0}
        entry = self._field("Número entre 1 e 100")
        result = self._result()

        def guess():
            try:
                value = int(entry.get())
            except ValueError:
                result.configure(text="Escreve um número.")
                return
            state["tries"] += 1
            if value == state["secret"]:
                result.configure(text=(
                    f"🎉 Acertaste em {state['tries']} tentativa(s)!"))
                state["secret"] = random.randint(1, 100)
                state["tries"] = 0
            elif value < state["secret"]:
                result.configure(text="Mais alto ⬆️")
            else:
                result.configure(text="Mais baixo ⬇️")
            entry.delete(0, tk.END)

        entry.bind("<Return>", lambda _e: guess())
        self._action("Adivinhar", guess)

    def _reacao(self):
        state = {"phase": "idle", "start": 0.0, "job": None, "best": None}
        label = self._result()
        label.configure(font=(MOJANGLES, 14, "bold"))
        button = tk.Button(self.body, text="Começar", height=6,
                           bg="#3478f6", fg="white", relief=tk.FLAT,
                           font=(MOJANGLES, 14, "bold"))
        button.pack(fill=tk.X, pady=10)

        def ready():
            state["phase"] = "ready"
            state["start"] = time.time()
            button.configure(text="CLICA!", bg="#2e9e5b")

        def click():
            if state["phase"] == "idle":
                state["phase"] = "waiting"
                button.configure(text="Espera pelo verde…", bg="#b03a3a")
                state["job"] = self.root.after(
                    random.randint(1200, 4000), ready)
            elif state["phase"] == "waiting":
                self.root.after_cancel(state["job"])
                state["phase"] = "idle"
                button.configure(text="Cedo demais! Começar outra vez",
                                 bg="#3478f6")
            elif state["phase"] == "ready":
                elapsed = int((time.time() - state["start"]) * 1000)
                if state["best"] is None or elapsed < state["best"]:
                    state["best"] = elapsed
                state["phase"] = "idle"
                button.configure(text="Começar outra vez", bg="#3478f6")
                label.configure(text=(
                    f"⚡ {elapsed} ms (melhor: {state['best']} ms)"))

        button.configure(command=click)
        label.configure(text="Clica em Começar e depois o mais rápido "
                             "que conseguires quando ficar verde.")

    def _campo_minado(self):
        state = {"game": Minesweeper()}

        def new_game():
            state["game"] = Minesweeper()
            refresh("Clica para revelar. Clique direito = bandeira 🚩")

        status = self._result()
        grid = tk.Frame(self.body, bg="#142443")
        grid.pack()
        buttons = {}

        def refresh(message):
            game = state["game"]
            for (x, y), button in buttons.items():
                if (x, y) in game.revealed:
                    if (x, y) in game.mines:
                        button.configure(text="💣", bg="#b03a3a")
                    else:
                        count = game.count(x, y)
                        button.configure(
                            text=str(count) if count else "·", bg="#0d1830")
                elif (x, y) in game.flagged:
                    button.configure(text="🚩", bg="#3478f6")
                else:
                    button.configure(text="", bg="#3478f6")
            status.configure(text=message)

        def click(x, y):
            outcome = state["game"].reveal(x, y)
            refresh({"mine": "💥 Boom! Novo jogo para tentar outra vez.",
                     "won": "🎉 Ganhaste! Campo limpo.",
                     "ok": "Continua…", "ignored": "Continua…"}[outcome])

        def flag(x, y):
            game = state["game"]
            if (x, y) not in game.revealed:
                game.flagged.symmetric_difference_update({(x, y)})
                refresh("Bandeira alternada.")

        for y in range(9):
            for x in range(9):
                button = tk.Button(grid, text="", width=3, height=1,
                                   bg="#3478f6", fg="white", relief=tk.FLAT,
                                   font=(MOJANGLES, 10, "bold"))
                button.grid(row=y, column=x, padx=1, pady=1)
                button.configure(command=lambda x=x, y=y: click(x, y))
                button.bind("<Button-3>", lambda _e, x=x, y=y: flag(x, y))
                buttons[(x, y)] = button
        self._action("Novo jogo", new_game)
        refresh("Clica para revelar. Clique direito = bandeira 🚩")

    def _grelha2048(self):
        state = {"game": Game2048()}
        status = self._result()
        grid = tk.Frame(self.body, bg="#142443")
        grid.pack()
        cells = {}
        colors = {0: "#0d1830", 2: "#3a4a6b", 4: "#46608f", 8: "#e08a3c",
                   16: "#e06a3c", 32: "#e04a3c", 64: "#d93a2b",
                   128: "#e0c03c", 256: "#e0b03c", 512: "#e0a03c",
                   1024: "#e0903c", 2048: "#ffd23c"}
        for y in range(4):
            for x in range(4):
                cell = tk.Label(grid, text="", width=7, height=3,
                                bg="#0d1830", fg="white",
                                font=(MOJANGLES, 14, "bold"))
                cell.grid(row=y, column=x, padx=3, pady=3)
                cells[(x, y)] = cell

        def refresh():
            game = state["game"]
            for (x, y), cell in cells.items():
                value = game.board[y][x]
                cell.configure(text=str(value) if value else "",
                               bg=colors.get(value, "#ffd23c"))
            status.configure(text=(
                f"Pontos: {game.score}"
                + (" · Fim do jogo!" if game.over else
                   " · Setas ou WASD para mover.")))

        def move(dx, dy):
            state["game"].move(dx, dy)
            refresh()

        def new_game():
            state["game"] = Game2048()
            refresh()
            self.root.focus_set()

        for keys, direction in (
                (("<Up>", "<w>"), (0, -1)), (("<Down>", "<s>"), (0, 1)),
                (("<Left>", "<a>"), (-1, 0)), (("<Right>", "<d>"), (1, 0))):
            for key in keys:
                self.root.bind(key, lambda _e, d=direction: move(*d))
        self._action("Novo jogo", new_game)
        refresh()
        self.root.focus_set()

    def _sudoku(self):
        state = {}
        grid = tk.Frame(self.body, bg="#142443")
        grid.pack()
        entries = {}
        status = self._result()
        for y in range(9):
            for x in range(9):
                entry = tk.Entry(grid, width=3, justify=tk.CENTER,
                                 bg="#0d1830", fg="#f4f7ff",
                                 insertbackground="#f4f7ff",
                                 font=(MOJANGLES, 12, "bold"))
                entry.grid(row=y, column=x,
                           padx=(4 if x % 3 == 0 else 1, 1),
                           pady=(4 if y % 3 == 0 else 1, 1))
                entries[(x, y)] = entry

        def new_game():
            puzzle, solution = sudoku_puzzle()
            state["solution"] = solution
            for (x, y), entry in entries.items():
                entry.configure(state=tk.NORMAL)
                entry.delete(0, tk.END)
                if puzzle[y][x]:
                    entry.insert(0, str(puzzle[y][x]))
                    entry.configure(state=tk.DISABLED,
                                    disabledforeground="#ffd23c")
            status.configure(text="Preenche os espaços (1–9).")

        def check():
            wrong = empty = 0
            for (x, y), entry in entries.items():
                value = entry.get().strip()
                if not value:
                    empty += 1
                elif not value.isdigit() or int(value) != state["solution"][y][x]:
                    wrong += 1
            if wrong == 0 and empty == 0:
                status.configure(text="🎉 Sudoku completo e certo!")
            else:
                status.configure(text=(
                    f"{empty} por preencher, {wrong} errado(s)."))

        row = tk.Frame(self.body, bg="#142443")
        row.pack(anchor="w", pady=6)
        self._button(row, "Verificar", check).pack(side=tk.LEFT, padx=(0, 6))
        self._button(row, "Novo sudoku", new_game).pack(side=tk.LEFT)
        new_game()

    def _desenho(self):
        canvas = tk.Canvas(self.body, bg="white", height=340)
        canvas.pack(fill=tk.BOTH, expand=True)
        state = {"color": "#142443", "last": None}

        def draw(event):
            if state["last"] is not None:
                canvas.create_line(state["last"][0], state["last"][1],
                                   event.x, event.y, fill=state["color"],
                                   width=3, capstyle=tk.ROUND)
            state["last"] = (event.x, event.y)

        canvas.bind("<B1-Motion>", draw)
        canvas.bind("<ButtonRelease-1>",
                    lambda _e: state.update(last=None))
        row = tk.Frame(self.body, bg="#142443")
        row.pack(anchor="w", pady=6)
        for color in ("#142443", "#e04a3c", "#2e9e5b", "#3478f6",
                      "#e0a03c", "#8a3ce0", "#ffffff"):
            tk.Button(row, bg=color, width=3, relief=tk.FLAT,
                      command=lambda c=color: state.update(color=c)).pack(
                          side=tk.LEFT, padx=2)
        self._button(row, "Limpar",
                     lambda: canvas.delete("all")).pack(side=tk.LEFT, padx=6)

    def _play_tone(self, frequency, seconds=0.6):
        """Play a sine tone with whatever player exists; bell fallback."""
        try:
            import math as _math
            import struct
            import subprocess
            import tempfile
            import wave
            rate = 22050
            frames = b"".join(
                struct.pack("<h", int(12000 * _math.sin(
                    2 * _math.pi * frequency * i / rate)
                    * (1 - i / (rate * seconds))))
                for i in range(int(rate * seconds)))
            handle = tempfile.NamedTemporaryFile(
                suffix=".wav", delete=False)
            with wave.open(handle.name, "wb") as wav:
                wav.setnchannels(1)
                wav.setsampwidth(2)
                wav.setframerate(rate)
                wav.writeframes(frames)
            for player in ("paplay", "aplay", "afplay"):
                try:
                    subprocess.Popen([player, handle.name],
                                     stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL)
                    return
                except OSError:
                    continue
            raise OSError("sem leitor de áudio")
        except Exception:
            self.root.bell()

    def _piano(self):
        notes = [("Dó", 261.63), ("Ré", 293.66), ("Mi", 329.63),
                 ("Fá", 349.23), ("Sol", 392.00), ("Lá", 440.00),
                 ("Si", 493.88), ("Dó'", 523.25)]
        self._label("Toca nas teclas (ou usa A S D F G H J K).").pack(
            anchor="w")
        row = tk.Frame(self.body, bg="#142443")
        row.pack(fill=tk.BOTH, expand=True, pady=10)
        for index, (name, frequency) in enumerate(notes):
            key = tk.Button(row, text=name, bg="white", fg="#142443",
                            relief=tk.RAISED, font=(MOJANGLES, 11, "bold"),
                            command=lambda f=frequency: self._play_tone(f))
            key.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=2)
            self.root.bind("asdfghjk"[index],
                           lambda _e, f=frequency: self._play_tone(f))

    def _metronomo(self):
        state = {"running": False, "job": None, "beat": 0}
        bpm = tk.Scale(self.body, from_=40, to=208, orient=tk.HORIZONTAL,
                       label="BPM", bg="#142443", fg="#f4f7ff",
                       highlightthickness=0)
        bpm.set(90)
        bpm.pack(fill=tk.X)
        flash = self._result()
        flash.configure(font=(MOJANGLES, 20, "bold"))

        def tick():
            if not state["running"]:
                return
            state["beat"] += 1
            flash.configure(text="●" if state["beat"] % 2 else "○")
            self._play_tone(880 if state["beat"] % 4 == 1 else 660, 0.08)
            state["job"] = self.root.after(
                int(60000 / max(1, bpm.get())), tick)

        def toggle():
            state["running"] = not state["running"]
            if state["running"]:
                state["beat"] = 0
                tick()
            elif state["job"] is not None:
                self.root.after_cancel(state["job"])

        self._action("Ligar / desligar", toggle)

    def _nether_coords(self):
        x_entry = self._field("X (Overworld)", "800")
        z_entry = self._field("Z (Overworld)", "-400")
        result = self._result()

        def convert():
            try:
                x, z = float(x_entry.get()), float(z_entry.get())
            except ValueError:
                result.configure(text="Coordenadas inválidas.")
                return
            nx, nz = nether_coords(x, z)
            result.configure(text=(
                f"Overworld ({x:.0f}, {z:.0f}) → "
                f"Nether ({nx:.0f}, {nz:.0f})\n"
                "Divide por 8 ao entrar no Nether; multiplica por 8 ao sair."))

        self._action("Converter", convert)
        convert()

    def _guide(self, title, rows):
        self._label(title).pack(anchor="w")
        box = self._text_box(16)
        box.insert("1.0", "\n\n".join(
            f"{name}\n  {detail}" + (f"\n  {extra}" if extra else "")
            for name, detail, *rest in rows
            for extra in [rest[0] if rest else ""]))
        box.configure(state=tk.DISABLED)

    def _encantamentos(self):
        self._guide("Encantamentos úteis (guia offline)", ENCHANTMENTS)

    def _receitas_mc(self):
        self._guide("Receitas de crafting (guia offline)",
                    [(name, recipe) for name, recipe in CRAFTING])

    # --- 20 apps added 2026-12-18 (89 total): data-driven builders ---
    def _simple_app(self, app_id):
        specs = {
            "gorjeta": ([("Conta (€)", "40"), ("Gorjeta (%)", "10"), ("Pessoas", "4")], _calc_gorjeta),
            "desconto": ([("Preço (€)", "80"), ("Desconto (%)", "25")], _calc_desconto),
            "combustivel": ([("Distância (km)", "300"), ("Consumo (L/100km)", "6.5"), ("Preço/L (€)", "1.75")], _calc_combustivel),
            "velocidade": ([("Velocidade (km/h)", "12")], _calc_velocidade),
            "temperatura": ([("Celsius", "25")], _calc_temperatura),
            "geometria": ([("Lado/raio", "5"), ("Outro lado (retângulo)", "3")], _calc_geometria),
            "pitagoras": ([("Cateto a", "3"), ("Cateto b", "4")], _calc_pitagoras),
            "equacao2": ([("a", "1"), ("b", "-5"), ("c", "6")], _calc_equacao2),
            "media_notas": ([("Notas separadas por vírgula", "14,16,18")], _calc_media),
            "primos": ([("Número", "97")], _calc_primos),
            "fatorial": ([("n", "10"), ("k (combinações)", "3")], _calc_fatorial),
            "mdc_mmc": ([("a", "36"), ("b", "48")], _calc_mdc),
            "fracoes": ([("Numerador", "12"), ("Denominador", "18")], _calc_fracoes),
            "tempo_viagem": ([("Distância (km)", "250"), ("Velocidade média (km/h)", "90")], _calc_viagem),
            "calorias": ([("Peso (kg)", "60"), ("Altura (cm)", "165"), ("Idade", "20")], _calc_calorias),
            "sono": ([("Acordar (HH:MM)", "07:00")], _calc_sono),
            "bateria": ([("Capacidade (mAh)", "5000"), ("Carregador (mA)", "2000")], _calc_bateria),
            "conversor_tempo": ([("Segundos", "90061")], _calc_tempo),
            "silabas": ([("Palavra ou frase", "computador")], _calc_silabas),
            "quiz_bandeiras": ([("País (ou 'pista')", "pista")], _calc_bandeiras),
        }
        fields, fn = specs[app_id]
        entries = [self._field(label, default) for label, default in fields]
        result = self._result()
        def go():
            try:
                result.configure(text=fn([e.get().strip() for e in entries]))
            except Exception as error:
                result.configure(text="Verifica os valores: " + str(error))
        self._action("Calcular", go)
        go()

    def run(self):
        self.root.mainloop()


def run_app(app_id):
    CAAStoreApp(app_id).run()
