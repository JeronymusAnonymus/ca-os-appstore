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

    def run(self):
        self.root.mainloop()


def run_app(app_id):
    CAAStoreApp(app_id).run()
