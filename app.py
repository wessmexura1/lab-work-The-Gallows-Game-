from flask import Flask, render_template, request, redirect, url_for, session, flash
import random
import re

app = Flask(__name__)
app.secret_key = "lab4_hangman_secret_key"

WORDS = [
    "подорож",
    "туризм",
    "готель",
    "квиток",
    "багаж",
    "країна",
    "курорт",
    "паспорт",
    "екскурсія",
    "аеропорт"
]

MAX_ERRORS = 6

LETTER_PATTERN = re.compile(r"^[A-Za-zА-Яа-яІіЇїЄєҐґ]$")

HANGMAN_STAGES = [
    """
     +---+
     |   |
         |
         |
         |
         |
    =========
    """,
    """
     +---+
     |   |
     O   |
         |
         |
         |
    =========
    """,
    """
     +---+
     |   |
     O   |
     |   |
         |
         |
    =========
    """,
    """
     +---+
     |   |
     O   |
    /|   |
         |
         |
    =========
    """,
    """
     +---+
     |   |
     O   |
    /|\\  |
         |
         |
    =========
    """,
    """
     +---+
     |   |
     O   |
    /|\\  |
    /    |
         |
    =========
    """,
    """
     +---+
     |   |
     O   |
    /|\\  |
    / \\  |
         |
    =========
    """
]


def start_new_game():
    session["word"] = random.choice(WORDS)
    session["correct_letters"] = []
    session["wrong_letters"] = []
    session["errors"] = 0
    session["game_status"] = "playing"


def get_game_data():
    if "word" not in session:
        start_new_game()

    word = session["word"]
    correct_letters = session.get("correct_letters", [])
    wrong_letters = session.get("wrong_letters", [])
    errors = session.get("errors", 0)
    game_status = session.get("game_status", "playing")

    displayed_word = " ".join(
        letter if letter in correct_letters else "_"
        for letter in word
    )

    hangman_picture = HANGMAN_STAGES[min(errors, MAX_ERRORS)]

    return {
        "word": word,
        "displayed_word": displayed_word,
        "correct_letters": correct_letters,
        "wrong_letters": wrong_letters,
        "errors": errors,
        "max_errors": MAX_ERRORS,
        "game_status": game_status,
        "hangman_picture": hangman_picture
    }


@app.route("/")
def index():
    game_data = get_game_data()
    return render_template(
        "index.html",
        title="Гра Шибениця",
        game=game_data
    )


@app.route("/guess", methods=["POST"])
def guess():
    if "word" not in session:
        start_new_game()

    if session.get("game_status") != "playing":
        return redirect(url_for("index"))

    letter = request.form.get("letter", "").strip().lower()

    if not LETTER_PATTERN.match(letter):
        flash("Введіть одну літеру.", "danger")
        return redirect(url_for("index"))

    word = session["word"]
    correct_letters = session.get("correct_letters", [])
    wrong_letters = session.get("wrong_letters", [])

    if letter in correct_letters or letter in wrong_letters:
        flash("Цю літеру вже вводили.", "warning")
        return redirect(url_for("index"))

    if letter in word:
        correct_letters.append(letter)
        session["correct_letters"] = correct_letters

        if all(symbol in correct_letters for symbol in word):
            session["game_status"] = "won"
            flash("Перемога! Усі літери слова відгадано.", "success")
        else:
            flash("Літера є у слові.", "success")
    else:
        wrong_letters.append(letter)
        session["wrong_letters"] = wrong_letters
        session["errors"] = session.get("errors", 0) + 1

        if session["errors"] >= MAX_ERRORS:
            session["game_status"] = "lost"
            flash(f"Поразка. Загадане слово: {word}", "danger")
        else:
            flash("Такої літери немає у слові.", "warning")

    return redirect(url_for("index"))


@app.route("/new-game", methods=["POST"])
def new_game():
    session.clear()
    start_new_game()
    flash("Розпочато нову гру.", "success")
    return redirect(url_for("index"))


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html", title="Помилка 404"), 404


if __name__ == "__main__":
    app.run(debug=True)