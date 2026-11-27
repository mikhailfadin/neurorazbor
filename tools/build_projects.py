"""Собирает мини-страницы проектов site/p/<slug>.html из стилей, шапки и подвала site/index.html.
Запуск: python3 tools/build_projects.py (после правок главной — перезапустить)."""
import re, pathlib, html
root = pathlib.Path(__file__).resolve().parent.parent / "site"
src = (root / "index.html").read_text()
style = re.search(r"<style>.*?</style>", src, re.S).group(0)
head_fonts = re.search(r'<link rel="preconnect".*?\n', src).group(0)
header = re.search(r"<header>.*?</header>", src, re.S).group(0)
footer = re.search(r"<footer>.*?</footer>", src, re.S).group(0)
fix = lambda s: s.replace('href="#', 'href="../#').replace("url(assets/", "url(../assets/").replace('src="assets/', 'src="../assets/')
style, header, footer = fix(style), fix(header), fix(footer)
CONTACT = "https://t.me/neurorazbor_bot?start=p_"

TAKT_MOCK = """<div class="tk" aria-label="Пример сводки дня в Такте">
  <div class="tk-h"><b>Сегодня</b><span>среда, 25 ноября</span></div>
  <div class="tk-m"><div><b class="y">8ч 15м</b><span>в работе</span></div><div><b>45м</b><span>паузы</span></div><div><b>6</b><span>записей</span></div></div>
  <div class="tk-l">Хронология</div>
  <ul class="tk-r">
    <li><i>09:00–10:30</i><span>Планирование дня</span><em>1ч 30м</em></li>
    <li><i>10:30–12:45</i><span>Работа над проектом</span><em>2ч 15м</em></li>
    <li class="pz"><i>12:45–13:30</i><span>Обед</span><em>45м</em></li>
    <li><i>13:30–15:10</i><span>Встреча с командой</span><em>1ч 40м</em></li>
    <li><i>15:10–17:40</i><span>Подготовка презентации</span><em>2ч 30м</em></li>
    <li><i>17:40–18:00</i><span>Разбор почты</span><em>20м</em></li>
    <li class="end"><i>18:00</i><span>день закрыт</span><em></em></li>
  </ul>
  <div class="tk-b">Сводка дня</div>
</div>"""

PROJECTS = [
  dict(slug="bystrodel", shot=("bystrodel.jpg", "Хранилище Быстродела: заметки и дела по разделам, внизу идёт таймер Такта"), name="Быстродел", logo="bystrodel.png", title="Второй мозг для задач",
       lead="Личный веб-планировщик для быстрых дел и заметок.",
       points=["Входящие можно присылать в Telegram голосом, текстом или пересылкой", "Дела переносятся в планы дня и недели", "Встроенный таймер — одна из функций"]),
  dict(slug="takt", name="Приложение Такт", logo="takt-icon.png", title="Реестр дня",
       lead="Таймер и хронология рабочего дня внутри Быстродела. Такт ведёт реестр дня и собирает поминутную сводку: чем ты был занят.",
       points=["Запускаешь таймер на дело — запись попадает в хронологию", "Видно, сколько времени ушло на работу, а сколько на паузы", "В конце дня — сводка по минутам"], extra='<figure class="shot tkw"><div class="sh">'+TAKT_MOCK+'<span class="veil" aria-label="Нажми, чтобы посмотреть"></span></div></figure>'),
  dict(slug="topka-ai", shot=("topka.jpg", "Топка AI в Telegram: ментальная карта и хранилище по папкам"), name="Топка AI", logo="topka.png", title="Быстрая обработка информации",
       lead="Telegram-бот, который разбирает и сохраняет материалы.",
       points=["Принимает ссылки на видео и статьи, пересланные посты, текст, голосовые, аудио, фото и документы", "Делает выжимки, таймкоды, карты и квизы", "Всё разобранное сохраняет"]),
  dict(slug="manimatch", name="МаниМэтч", logo="manimatch.svg", title="Быстрая аналитика товаров для маркетплейсов",
       lead="Прототип для селлеров маркетплейсов.",
       points=["По ссылке на товар Ozon ищет совпадения на 1688 по фото и названию", "Показывает спрос и считает экономику товара", "Выгружает результаты в Excel"]),
  dict(slug="like-pult", shot=("likepult.jpg", "Отчёт Like-пульта: анкеты, лайки и мэтчи за день и за неделю"), name="Like-пульт", logo="likepult.png", title="Автоматизация знакомств",
       lead="Telegram-бот, который ставит лайки по фильтрам, собирает взаимные симпатии и предлагает черновики сообщений.",
       points=["Лайки по заданным фильтрам", "Взаимные симпатии собираются в одном месте", "Черновики сообщений уходят только после подтверждения владельцем"]),
  dict(slug="telegram-pult", shot=("tgpult.jpg", "Телеграм-пульт: главное меню бота и выбор аккаунта"), name="Телеграм-пульт", logo="tgpult.png", title="Все Telegram-аккаунты в одном боте",
       lead="Две версии: веб-панель и Telegram-бот.",
       points=["Веб-панель на Mac показывает непрочитанные сообщения, переписки без ответа, сводки и черновики", "Telegram-бот даёт доступ к сводкам и чату с агентом"]),
]

EXTRA = """<style>
  .pp{padding:72px 0 96px;border-top:0}
  .pp .back{display:inline-block;font:500 13px "JetBrains Mono",monospace;color:var(--mut);margin-bottom:40px}
  .pp .back:hover{color:var(--fg)}
  .pp-head{display:flex;align-items:center;gap:20px;margin-bottom:28px}
  .plogo{width:88px;height:88px;border-radius:22px;border:1px solid var(--line);object-fit:cover;flex:none;background:#0d0d0d}
  .plogo.mm{display:grid;place-items:center;font:800 30px "JetBrains Mono",monospace;color:#fff;letter-spacing:-.04em}
  .pp .pj{margin:0}
  .pp h1{font-size:clamp(32px,5vw,56px);margin-bottom:20px;max-width:900px}
  .pp ul.pts{list-style:none;display:grid;gap:12px;margin:40px 0 44px;max-width:720px}
  .pp ul.pts li{border:1px solid var(--line);background:var(--card);border-radius:14px;padding:18px 22px 18px 52px;position:relative}
  .pp ul.pts li::before{content:">";position:absolute;left:22px;top:18px;font-family:"JetBrains Mono",monospace;color:var(--mut)}
  .tk{max-width:420px;background:#171a19;border:1px solid #2a2e2c;border-radius:28px;padding:26px 22px 22px;margin:0 0 44px;color:#f2f2f2;font-family:system-ui,-apple-system,sans-serif}
  .tk-h{text-align:center;margin-bottom:20px}.tk-h b{display:block;font-size:28px;font-weight:700}.tk-h span{color:#9a9a9a;font-size:14px}
  .tk-m{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:22px}.tk-m div{background:#0e100f;border-radius:14px;padding:14px 12px}
  .tk-m b{display:block;font:700 clamp(16px,4.4vw,20px) "JetBrains Mono",monospace;white-space:nowrap}.tk-m b.y{color:#e9c25b}.tk-m span{color:#9a9a9a;font-size:13px}
  .tk-l{font:600 12px "JetBrains Mono",monospace;letter-spacing:.14em;text-transform:uppercase;color:#8a8a8a;margin:0 0 8px}
  .tk-r{list-style:none}.tk-r li{display:grid;grid-template-columns:104px 1fr auto;gap:10px;align-items:baseline;padding:12px 4px;border-top:1px solid #262a28;font-size:15px}
  .tk-r li:first-child{border-top:0}.tk-r i{font:400 12.5px "JetBrains Mono",monospace;color:#8a8a8a;font-style:normal}.tk-r em{font:500 13px "JetBrains Mono",monospace;font-style:normal;color:#cfcfcf;white-space:nowrap}
  .tk-r li.pz span{color:#9a9a9a}.tk-r li.end span{color:#8a8a8a;font-style:italic}
  .tk-b{margin-top:14px;border:1px solid #3a3e3c;border-radius:999px;text-align:center;padding:13px;color:#d0d0d0}
  html[data-theme=light] .tk{box-shadow:0 20px 50px rgba(0,0,0,.12)}
  .shot{margin:0 0 44px;max-width:1000px}
  .shot .sh{display:block;position:relative;overflow:hidden;border-radius:18px;border:1px solid var(--line)}
  .shot img{display:block;width:100%;height:auto;filter:blur(22px) brightness(.65);transform:scale(1.08);transition:filter .5s ease,transform .5s ease}
  .shot .veil{position:absolute;inset:-20px;transition:opacity .45s;opacity:.9;
    background-image:radial-gradient(circle,rgba(255,255,255,.85) .9px,transparent 1.4px),radial-gradient(circle,rgba(255,255,255,.55) .8px,transparent 1.3px),radial-gradient(circle,rgba(255,255,255,.7) .7px,transparent 1.2px);
    background-size:23px 19px,37px 29px,13px 31px;background-position:0 0,11px 7px,5px 13px;animation:spark 3.2s linear infinite}
  @keyframes spark{0%{background-position:0 0,11px 7px,5px 13px;opacity:.75}50%{opacity:1}100%{background-position:23px -19px,-20px 34px,22px -16px;opacity:.75}}
  @media (prefers-reduced-motion:reduce){.shot .veil{animation:none}}
  .shot.tkw{max-width:420px}.shot.tkw .sh{border-radius:28px;cursor:pointer}.shot.tkw .tk{margin:0;border:0;filter:blur(14px) brightness(.7);transition:filter .5s ease}.shot.tkw.open .tk{filter:none}
  .shot.open img{filter:none;transform:none}
  .shot.open .veil{animation:none;opacity:0;pointer-events:none}
  .shot figcaption{margin-top:12px;font:500 13px "JetBrains Mono",monospace;color:var(--mut)}
  .pp .wide{display:block;height:64px;width:auto;border-radius:12px;margin:0 0 28px}
</style>"""

def logo_html(p, cls="plogo"):
    if p["logo"]:
        return f'<img class="{cls}" src="../assets/p/{p["logo"]}" alt="{html.escape(p["name"])}">'
    return f'<span class="{cls} mm" aria-hidden="true">MM</span>'

def shot_html(p):
    if not p.get("shot"):
        return ""
    f, cap = p["shot"]
    return f'<figure class="shot"><a class="sh" href="../assets/p/shots/{f}" target="_blank" rel="noopener"><img src="../assets/p/shots/{f}" alt="{html.escape(cap)}" loading="lazy"><span class="veil" aria-label="Нажми, чтобы посмотреть"></span></a><figcaption>{html.escape(cap)}</figcaption></figure>'

out = root / "p"; out.mkdir(exist_ok=True)
for p in PROJECTS:
    pts = "".join(f"<li>{html.escape(t)}</li>" for t in p["points"])
    page = f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(p["name"])} — Нейроразбор</title>
<meta name="description" content="{html.escape(p["lead"])}">
<meta property="og:title" content="{html.escape(p["name"])} — {html.escape(p["title"])}">
<meta property="og:description" content="{html.escape(p["lead"])}">
<meta property="og:type" content="article">
<meta property="og:url" content="https://neurorazbor.vercel.app/p/{p["slug"]}.html">
<meta property="og:image" content="https://neurorazbor.vercel.app/assets/og.png">
<meta property="og:site_name" content="Нейроразбор">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="https://neurorazbor.vercel.app/p/{p["slug"]}.html">
<meta name="theme-color" content="#0a0a0a">
{head_fonts}<script>try{{var t=localStorage.getItem("nr-theme");if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
{style}
{EXTRA}
</head>
<body>
{header}
<main><section class="pp"><div class="wrap">
  <a class="back" href="../#cases">← Все примеры</a>
  <div class="pp-head">{logo_html(p)}<span class="pj">{html.escape(p["name"])}</span></div>
  <h1>{html.escape(p["title"])}</h1>
  <p class="lead">{html.escape(p["lead"])}</p>
  <ul class="pts">{pts}</ul>
  {p.get("extra","")}{shot_html(p)}
  <div class="btns"><a class="btn p" href="{CONTACT}{p['slug'].replace('-', '_')}" target="_blank" rel="noopener">Хочу такое же</a><a class="btn g" href="../#cases">Другие примеры</a></div>
</div></section></main>
{footer}
<script>document.querySelectorAll('.shot .sh').forEach(a=>a.addEventListener('click',e=>{{const f=a.closest('.shot');if(!f.classList.contains('open')){{e.preventDefault();f.classList.add('open')}}}}));
document.querySelector('.theme')?.addEventListener('click',()=>{{const r=document.documentElement,n=r.dataset.theme==='light'?'dark':'light';r.dataset.theme=n;try{{localStorage.setItem('nr-theme',n)}}catch(e){{}}}});</script>
</body>
</html>
"""
    (out / f"{p['slug']}.html").write_text(page)
    print("ok", p["slug"])
