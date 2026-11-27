"""Бот заявок сайта «Нейроразбор» (@neurorazbor_bot).

Посетитель приходит с сайта (/start <метка>), пишет задачу текстом или голосом.
Бот пересылает заявку Михаилу, благодарит и предлагает канал.
Михаил отвечает на сообщение-заявку (reply) — бот отправляет ответ посетителю.

Михаил становится админом, нажав /start в боте со своего аккаунта (ADMIN_USERNAME).
Только стандартная библиотека Python, long polling.
"""
import json, os, pathlib, time, urllib.request, urllib.parse, logging

HERE = pathlib.Path(__file__).resolve().parent
for line in (HERE / ".env").read_text().splitlines():
    if "=" in line and not line.lstrip().startswith("#"):
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

TOKEN = os.environ["BOT_TOKEN"]
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "mvf100").lower()
CHANNEL_URL = os.environ.get("CHANNEL_URL", "https://t.me/neurorasbor_FM")
STATE = HERE / "state.json"
API = f"https://api.telegram.org/bot{TOKEN}/"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("bot")

SOURCES = {
    "site": "сайт", "hero": "сайт: первый экран", "header": "сайт: шапка", "how": "сайт: как это работает",
    "audit": "сайт: аудит", "footer": "сайт: подвал",
    "p_bystrodel": "сайт: Быстродел", "p_takt": "сайт: Такт", "p_topka_ai": "сайт: Топка AI",
    "p_manimatch": "сайт: МаниМэтч", "p_like_pult": "сайт: Like-пульт", "p_telegram_pult": "сайт: Телеграм-пульт",
}

WELCOME = (
    "Привет! Я Нейроразборщик, помощник Михаила Фадина.\n\n"
    "Напиши в двух словах, какую задачу хочешь закрыть с помощью ИИ, можно голосовым. "
    "Михаил прочитает и ответит лично здесь же."
)
THANKS = (
    "Спасибо, передал Михаилу. Он ответит здесь, обычно в течение дня.\n\n"
    "Пока ждёшь, загляни в канал: там разборы готовых ИИ-решений, которые можно забрать себе."
)
CHANNEL_KB = {"inline_keyboard": [[{"text": "Канал «Нейроразбор FM»", "url": CHANNEL_URL}]]}


def load_state():
    try:
        return json.loads(STATE.read_text())
    except Exception:
        return {"admin_id": None, "offset": 0, "leads": {}, "users": {}}


def save_state(st):
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(st, ensure_ascii=False, indent=1))
    tmp.replace(STATE)


def call(method, **params):
    data = urllib.parse.urlencode({k: json.dumps(v) if isinstance(v, (dict, list)) else v for k, v in params.items()}).encode()
    with urllib.request.urlopen(API + method, data=data, timeout=70) as r:
        res = json.loads(r.read())
    if not res.get("ok"):
        raise RuntimeError(f"{method}: {res}")
    return res["result"]


def who(u):
    name = " ".join(x for x in [u.get("first_name"), u.get("last_name")] if x) or "без имени"
    return f"{name} (@{u['username']})" if u.get("username") else f"{name} (id {u['id']})"


def handle(st, msg):
    chat = msg["chat"]
    if chat.get("type") != "private":
        return
    u = msg.get("from", {})
    uid = str(u.get("id"))
    text = msg.get("text") or ""
    is_admin_user = (u.get("username") or "").lower() == ADMIN_USERNAME

    if text.startswith("/start"):
        if is_admin_user:
            st["admin_id"] = chat["id"]
            save_state(st)
            call("sendMessage", chat_id=chat["id"], text="Готово: заявки с сайта будут приходить сюда. Чтобы ответить человеку, ответь (reply) на его заявку.")
            return
        src = text.split(maxsplit=1)[1] if " " in text else ""
        st["users"][uid] = {"source": SOURCES.get(src, src or "напрямую"), "notified": False}
        save_state(st)
        call("sendMessage", chat_id=chat["id"], text=WELCOME)
        if st.get("admin_id"):
            call("sendMessage", chat_id=st["admin_id"], text=f"👀 Зашёл в бота: {who(u)}\nОткуда: {st['users'][uid]['source']}")
        return

    # ответ Михаила посетителю
    if st.get("admin_id") and chat["id"] == st["admin_id"]:
        rep = msg.get("reply_to_message")
        target = st["leads"].get(str(rep["message_id"])) if rep else None
        if not target:
            # не ответ на заявку — это правка/заметка Михаила для агента
            note = {"ts": msg.get("date"), "message_id": msg["message_id"], "text": text or msg.get("caption") or "",
                    "reply_to_text": (rep or {}).get("text") or (rep or {}).get("caption") or ("[опрос] " + rep["poll"]["question"] if rep and rep.get("poll") else "")}
            with open(HERE / "pravki.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps(note, ensure_ascii=False) + "\n")
            call("sendMessage", chat_id=chat["id"], text="Записал правку ✓ Агент увидит.", reply_to_message_id=msg["message_id"])
            return
        call("copyMessage", chat_id=target, from_chat_id=chat["id"], message_id=msg["message_id"])
        call("sendMessage", chat_id=chat["id"], text="Отправил ✓", reply_to_message_id=msg["message_id"])
        return

    # заявка посетителя
    info = st["users"].setdefault(uid, {"source": "напрямую", "notified": False})
    if st.get("admin_id"):
        head = call("sendMessage", chat_id=st["admin_id"], text=f"📩 Заявка от {who(u)}\nОткуда: {info['source']}\n\nОтветь на это или следующее сообщение, и бот перешлёт ответ.")
        copy = call("copyMessage", chat_id=st["admin_id"], from_chat_id=chat["id"], message_id=msg["message_id"])
        st["leads"][str(head["message_id"])] = chat["id"]
        st["leads"][str(copy["message_id"])] = chat["id"]
    else:
        log.warning("заявка от %s, но админ ещё не нажал /start", who(u))
        st.setdefault("pending", []).append({"from": who(u), "chat_id": chat["id"], "message_id": msg["message_id"], "source": info["source"]})
    if not info.get("notified"):
        call("sendMessage", chat_id=chat["id"], text=THANKS, reply_markup=CHANNEL_KB)
        info["notified"] = True
    save_state(st)


def flush_pending(st):
    if not st.get("admin_id") or not st.get("pending"):
        return
    for p in st.pop("pending"):
        head = call("sendMessage", chat_id=st["admin_id"], text=f"📩 Заявка (пришла до подключения) от {p['from']}\nОткуда: {p['source']}")
        st["leads"][str(head["message_id"])] = p["chat_id"]
        try:
            copy = call("copyMessage", chat_id=st["admin_id"], from_chat_id=p["chat_id"], message_id=p["message_id"])
            st["leads"][str(copy["message_id"])] = p["chat_id"]
        except Exception as e:
            log.warning("pending copy failed: %s", e)
    save_state(st)


def main():
    st = load_state()
    log.info("start, admin=%s", bool(st.get("admin_id")))
    while True:
        try:
            ups = call("getUpdates", offset=st.get("offset", 0), timeout=50, allowed_updates=["message"])
            for up in ups:
                st["offset"] = up["update_id"] + 1
                if "message" in up:
                    try:
                        handle(st, up["message"])
                        flush_pending(st)
                    except Exception as e:
                        log.exception("handle failed: %s", e)
                save_state(st)
        except Exception as e:
            log.warning("poll error: %s", e)
            time.sleep(5)


if __name__ == "__main__":
    main()
