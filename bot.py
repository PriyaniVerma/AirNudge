"""AirNudge: run this file to switch the bot on."""
from datetime import datetime
from pathlib import Path
import sys
import threading
import time
import telebot
from telebot.types import BotCommand, InlineKeyboardButton, InlineKeyboardMarkup
import air
import store
from messages import BANDS_HI, CITIES_HI, MENU, TEXT

BAD = ("Poor", "Very Poor", "Severe")
TIMED = {"07:00": "air", "18:30": "cooking", "21:30": "night"}  # India time
LATE_MINUTES = 10  # if the bot was off, skip a tip that is later than this


def read_tokens():
    path = Path(__file__).with_name("tokens.txt")
    if not path.exists():
        sys.exit("tokens.txt is missing. Copy tokens_example.txt, rename it tokens.txt, add your tokens.")
    pairs = dict(line.split("=", 1) for line in path.read_text().splitlines() if "=" in line)
    tokens = {k.strip(): v.strip() for k, v in pairs.items()}
    for name in ("TELEGRAM_TOKEN", "AQICN_TOKEN"):
        if not tokens.get(name) or "paste" in tokens[name].lower():
            sys.exit(f"{name} is not filled in inside tokens.txt")
    return tokens


def write_tip(kind, city, lang, style, token):
    """Decides what to say. Returns (message, True if it holds a tip)."""
    t = TEXT[lang]
    if kind == "cooking":
        return t["cooking_" + style], True
    if kind == "night":
        return t["night"], True
    now = air.get_air(city, token)
    if now is None:
        return t["no_data"], False
    band, name = now["category"], now["city"]
    if lang == "hi":
        band, name = BANDS_HI[band], CITIES_HI[name]
    top = t["air"].format(city=name, band=band, aqi=now["aqi"])
    if now["unsure"]:
        # Old or too few readings: never risk telling people to open windows,
        # and don't call the air clean when we can't be sure.
        tip, shut = t["air_unsure"], True
        if now["category"] not in BAD:
            top = ""
    elif kind == "air":
        tip, shut = (t["air_bad"], True) if now["category"] in BAD else (t["air_ok"], False)
    else:
        choice = {"Poor": "win_short", "Very Poor": "win_shut", "Severe": "win_shut"}
        key = choice.get(now["category"], "win_open")
        tip, shut = t[key], key == "win_shut"
    parts = ([top] if top else []) + [tip] + ([t["safety"]] if shut else [])
    age = now["age"]
    if lang == "hi":
        age = age.replace(" min ago", " मिनट पहले").replace(" h ", " घंटे ")
    parts.append(t["source"].format(station=now["station"], age=age))
    return "\n\n".join(parts), True


def keyboard(*pairs):
    board = InlineKeyboardMarkup()
    board.add(*[InlineKeyboardButton(words, callback_data=data) for words, data in pairs])
    return board


class AirNudge:
    def __init__(self, tokens):
        store.setup()
        self.bot = telebot.TeleBot(tokens["TELEGRAM_TOKEN"])
        self.key = tokens["AQICN_TOKEN"]
        self.guests = {}  # choices of people who said no: forgotten when the bot stops
        self.connect_commands()

    def settings(self, chat):
        """Returns (person or None, city, language)."""
        person = store.get(chat)
        if person:
            return person, person["city"], person["lang"]
        guest = self.guests.get(chat, {})
        return None, guest.get("city", "delhi"), guest.get("lang", "en")

    def set_choice(self, chat, column, value):
        if store.get(chat):
            store.change(chat, column, value)
        else:
            self.guests.setdefault(chat, {})[column] = value

    def send_tip(self, chat, kind, how="asked"):
        person, city, lang = self.settings(chat)
        style = person["style"] if person else "plain"
        text, is_tip = write_tip(kind, city, lang, style, self.key)
        if not is_tip:
            if how == "asked":
                self.bot.send_message(chat, text)
            return
        if not person:  # nothing is saved, so no buttons
            self.bot.send_message(chat, text)
            return
        number = store.add_tip(person, kind, style if kind == "cooking" else "same", how)
        if number is None:
            return
        t = TEXT[lang]
        try:
            self.bot.send_message(chat, text, reply_markup=keyboard(
                (t["done"], f"done:{number}"), (t["later"], f"later:{number}")))
        except Exception:
            store.drop_tip(number)  # it never arrived, so don't count it
            raise

    def send_due_tips(self, now):
        minutes = now.hour * 60 + now.minute
        for clock, kind in TIMED.items():
            hour, minute = map(int, clock.split(":"))
            if not 0 <= minutes - (hour * 60 + minute) < LATE_MINUTES:
                continue
            for person in store.wants_tips():
                try:
                    self.send_tip(person["chat"], kind, "timed")
                except telebot.apihelper.ApiTelegramException as problem:
                    if problem.error_code == 403:  # they blocked the bot
                        store.change(person["chat"], "remind", 0)
                except Exception:
                    print("A timed tip could not be sent. Trying again shortly.")

    def clock_loop(self):
        while True:
            try:
                self.send_due_tips(datetime.now(store.IST))
            except Exception:
                print("The timed tips had a problem. Trying again shortly.")
            time.sleep(30)

    def connect_commands(self):
        bot = self.bot

        def say(chat, name, board=None):
            bot.send_message(chat, TEXT[self.settings(chat)[2]][name], reply_markup=board)

        @bot.message_handler(commands=["start"])
        def start(m):
            if store.get(m.chat.id):
                return say(m.chat.id, "help")
            t = TEXT[self.settings(m.chat.id)[2]]
            say(m.chat.id, "consent", keyboard((t["yes"], "consent:yes"), (t["no"], "consent:no"),
                                               ("English / हिंदी", "switch:lang")))

        @bot.message_handler(commands=["air", "window", "cooking"])
        def tip(m):
            self.send_tip(m.chat.id, m.text[1:].split()[0].split("@")[0].lower())

        @bot.message_handler(commands=["city"])
        def city(m):
            say(m.chat.id, "pick_city", keyboard(("Delhi / दिल्ली", "city:delhi"), ("Mohali / मोहाली", "city:mohali")))

        @bot.message_handler(commands=["language"])
        def language(m):
            bot.send_message(m.chat.id, "Language / भाषा", reply_markup=keyboard(("English", "lang:en"), ("हिंदी", "lang:hi")))

        @bot.message_handler(commands=["remind", "stop"])
        def remind(m):
            on = m.text.lower().startswith("/remind")
            if on and not store.get(m.chat.id):
                return say(m.chat.id, "need_consent")
            store.change(m.chat.id, "remind", int(on))
            say(m.chat.id, "remind_on" if on else "remind_off")

        @bot.message_handler(commands=["delete"])
        def delete(m):
            lang = self.settings(m.chat.id)[2]
            store.delete(m.chat.id)
            self.guests.pop(m.chat.id, None)
            bot.send_message(m.chat.id, TEXT[lang]["deleted"])

        @bot.message_handler(commands=["help"])
        def help_(m):
            say(m.chat.id, "help")

        @bot.message_handler(func=lambda m: True)
        def other(m):
            say(m.chat.id, "other")

        @bot.callback_query_handler(func=lambda tap: True)
        def tapped(tap):
            bot.answer_callback_query(tap.id)
            chat, (what, value) = tap.message.chat.id, tap.data.split(":")
            if what in ("done", "later"):
                if store.answer(int(value), chat, what):
                    say(chat, what + "_reply")
            elif what == "consent":
                if value == "yes":
                    _, _, lang = self.settings(chat)
                    store.join(chat, lang)
                    self.guests.pop(chat, None)
                say(chat, "agreed" if store.get(chat) else "declined")
                say(chat, "help")
            elif what == "switch":
                self.set_choice(chat, "lang", "en" if self.settings(chat)[2] == "hi" else "hi")
                start(tap.message)
            elif (what, value) in (("city", "delhi"), ("city", "mohali"), ("lang", "en"), ("lang", "hi")):
                self.set_choice(chat, what, value)
                say(chat, "saved")

    def run(self):
        try:
            self.bot.set_my_commands([BotCommand(c, d) for c, d in MENU])
        except telebot.apihelper.ApiTelegramException:
            sys.exit("Telegram rejected the token. Copy it again from BotFather into tokens.txt.")
        except Exception:
            sys.exit("Can't reach Telegram. Check your internet and try again.")
        threading.Thread(target=self.clock_loop, daemon=True).start()
        print("AirNudge version 8 is on. Leave this window open. Press Control + C to stop.")
        self.bot.infinity_polling()


if __name__ == "__main__":
    AirNudge(read_tokens()).run()