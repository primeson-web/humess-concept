#!/usr/bin/env python3
"""Збирає сторінки HUMESS у корінь репозиторію.

Спільні частини (head, шапка, меню, форма консультації, підвал, липка панель)
живуть тут один раз; тіла сторінок — у src/pages/*.html, сторінки продуктів
генеруються з даних PRODUCTS нижче.

Запуск:  python3 tools/build.py
"""
from pathlib import Path
import html
import re

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"

PHONE = "+380 (98) 404 55 33"
TEL = "+380984045533"
HOURS = "Пн–Пт з 10:00 до 18:30"
TG = "https://t.me/humess_dna"
SITE = "https://www.humess.com"
CUR = ' aria-current="page"'

# ---------- іконки (24×24, stroke 2, round) ----------
def ic(path, sw="2", fill="none"):
    return (f'<svg viewBox="0 0 24 24" fill="{fill}" stroke="currentColor" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{path}</svg>')

I = {
    "phone": ic('<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>'),
    "burger": ic('<path d="M4 7h16M4 12h16M4 17h16"/>', "2.2"),
    "close": ic('<path d="M6 6l12 12M18 6L6 18"/>', "2.2"),
    "chev": ic('<path d="M9 6l6 6-6 6"/>', "2.4"),
    "arrow": ic('<path d="M5 12h14M13 6l6 6-6 6"/>', "2.6"),
    "check": ic('<path d="M5 12l5 5 9-10"/>', "2.4"),
    "flask": ic('<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.7 3h10.6a2 2 0 0 0 1.7-3l-5-9V3"/>'),
    "shield": ic('<path d="M12 3l8 3v6c0 4.5-3.4 8.2-8 9-4.6-.8-8-4.5-8-9V6z"/><path d="M9 12l2 2 4-4"/>'),
    "home": ic('<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/>'),
    "chat": ic('<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>'),
    "target": ic('<circle cx="12" cy="12" r="9"/><path d="M8 12l3 3 5-6"/>'),
    "layers": ic('<path d="M4 6h16M4 12h16M4 18h10"/>'),
    "lock": ic('<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>'),
    "doc": ic('<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>'),
    "box": ic('<path d="M21 8l-9-5-9 5 9 5 9-5z"/><path d="M3 8v8l9 5 9-5V8"/><path d="M12 13v8"/>'),
    "truck": ic('<path d="M3 6h11v10H3zM14 9h4l3 3v4h-7"/><circle cx="7" cy="18" r="2"/><circle cx="17" cy="18" r="2"/>'),
    "card": ic('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 10h18M7 15h3"/>'),
    "clock": ic('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'),
    "mail": ic('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>'),
    "pin": ic('<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>'),
    "heart": ic('<path d="M20.8 5.6a5.5 5.5 0 0 0-7.8 0L12 6.7l-1-1.1a5.5 5.5 0 1 0-7.8 7.8L12 22l8.8-8.6a5.5 5.5 0 0 0 0-7.8z"/>'),
    "user": ic('<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>'),
    "globe": ic('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>'),
    "cpu": ic('<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>'),
    "tg": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21.5 4.3 2.9 11.5c-1.3.5-1.3 1.2-.2 1.5l4.8 1.5 1.8 5.6c.2.6.1.9.8.9.5 0 .7-.2 1-.5l2.3-2.3 4.9 3.6c.9.5 1.5.2 1.8-.8l3.2-15.1c.3-1.3-.5-1.9-1.8-1.6zM8.3 14.1l9.6-6.1c.5-.3.9-.1.5.2l-8 7.3-.3 3.3-1.8-4.7z"/></svg>',
}

NAV = [("home", "index.html#packs", "Продукти"), ("pricing", "pricing.html", "Ціни"), ("about", "about.html", "Про нас"),
       ("labs", "laboratories.html", "Лабораторії"), ("blog", "blog.html", "Блог"), ("contacts", "contacts.html", "Контакти")]

def thumb(img):
    """Маленька копія коробки (112 px) для меню і врізок."""
    return img.replace('.webp', '-s.webp')

# ---------- дані продуктів ----------
PRODUCTS = {
    "wellness": dict(
        name="Wellness", n="238 показників", img="assets/b/wellness.webp", price="16 900", old=None, inst="5 634",
        h1='Харчування, вітаміни і спорт <em>під вашу ДНК</em>',
        lead="ДНК-тест для тих, хто хоче персоналізувати харчування, підібрати вітаміни та налаштувати тренування.",
        short="Харчування, вітаміни та тренування під ваш генотип.",
        areas=[("Дієта і харчування", "Яка дієта підходить вам, як ви засвоюєте білки, жири й вуглеводи."),
               ("Фітнес і вправи", "Тип навантажень, витривалість, максимальне поглинання кисню (VO₂ max)."),
               ("Вітаміни та мінерали", "Схильність до дефіциту вітамінів і мінералів."),
               ("Здоров’я та самопочуття", "Сон, стресостійкість, пам’ять, шкіра, імунітет.")],
        examples=["Ризик дефіциту вітаміну D", "Вітамін B12 і B9", "Реакція на кетогенну дієту", "Ризик цукрового діабету 2 типу",
                  "Максимальне поглинання кисню", "Тестостерон", "Мігрень", "Хронотип", "Алергія на молоко"],
        groups=[("Усі категорії Wellness", [("Амінокислоти", 24), ("Вітаміни та мінерали", 16), ("Дієти та харчування", 13),
            ("Здоров’я травної системи", 12), ("Алергії", 11), ("Вуглеводний обмін", 10), ("Залежності", 10), ("Сон", 10),
            ("Ліпідний обмін", 9), ("Спорт", 9), ("Запалення та імунітет", 9), ("Емоційний темперамент", 9), ("Стресостійкість", 9),
            ("Детоксикація та метилювання", 8), ("Когнітивні здібності", 8), ("Здоров’я серця та судин", 7), ("Здоров’я очей", 7),
            ("Баланс Омега 3, 6, 9", 6), ("Довголіття", 6), ("Здоров’я кісток та суглобів", 5), ("Здоров’я шкіри", 5),
            ("Здоров’я м’язів", 5), ("Здоров’я статевої системи", 4), ("Чутливість до природних сполук", 4), ("Електроліти", 3),
            ("Важкі метали та токсини", 3), ("Головний біль", 3), ("Пам’ять", 3), ("Щастя та мотивація", 3), ("Інше", 3),
            ("Маса тіла та метаболізм", 2), ("Здоров’я щитоподібної залози", 2)])],
        faq=[],
    ),
    "disease": dict(
        name="Disease", n="124–128 показників", img="assets/b/disease.webp", price="16 900", old=None, inst="5 634",
        h1='Генетична схильність <em>до&nbsp;захворювань</em>',
        lead="Один тест, щоб оцінити ризики заздалегідь і разом із лікарем скласти план обстежень і профілактики.",
        short="Генетична схильність до розвитку захворювань.",
        areas=[("Онкологічні ризики", "Окремі панелі для жінок і для чоловіків."),
               ("Серце і судини", "Гіпертензія, атеросклероз, інфаркт, ішемічний інсульт."),
               ("Нервова система", "Нейродегенеративні захворювання: Альцгеймера, Паркінсона, розсіяний склероз."),
               ("Шкіра та ендокринна система", "Дерматологічні та ендокринні захворювання.")],
        examples=["Рак молочної залози", "Рак простати", "Гіпертензія", "Атеросклероз", "Інфаркт", "Ішемічний інсульт",
                  "Хвороба Альцгеймера", "Хвороба Паркінсона", "Псоріаз", "Остеопороз", "Ожиріння", "Гестаційний діабет"],
        groups=[("Категорії Disease", [("Серцево-судинна система", 33), ("Дерматологічні захворювання", 32),
            ("Онко (для жінок)", 26), ("Онко (для чоловіків)", 24), ("Ендокринні захворювання (для жінок)", 20),
            ("Ендокринні захворювання (для чоловіків)", 18), ("Нейродегенеративні захворювання", 17)])],
        faq=[("Висока схильність означає, що я захворію?", "Ні. Схильність — це підвищений ризик, а не діагноз. Звіт допомагає лікарю вирішити, які обстеження пройти і коли."),
             ("У родині був рак. З чого почати?", "Спершу варто звернутися до онколога або генетика: при сімейній історії можуть знадобитися окремі тести (наприклад, BRCA1 і BRCA2)."),
             ("Чи замінює тест скринінги?", "Ні. Мамографія, колоноскопія та інші скринінги залишаються потрібними — тест підказує, на що звернути увагу."),
             ("Чи треба повторювати тест?", "Ні, ДНК не змінюється — тест робиться один раз на все життя.")],
    ),
    "complex": dict(
        name="Complex", n="361–365 показників", img="assets/b/complex.webp", price="23 600", old="33 800", inst="7 867",
        h1='Повна картина <em>вашої ДНК</em>',
        lead="Wellness і Disease в одному пакеті: харчування, спорт, довголіття та генетичні ризики захворювань.",
        short="Wellness + Disease — усі генетичні дані в одному пакеті.",
        areas=[("Дієта і харчування", "Раціон, засвоєння поживних речовин, непереносимості."),
               ("Фітнес і вправи", "Тип навантажень і відновлення під ваш генотип."),
               ("Вітаміни та мінерали", "Схильність до дефіцитів і що з цим робити."),
               ("Ризики захворювань", "Онкологічні, серцево-судинні та інші полігенні ризики.")],
        examples=["Вітамін D", "Кетогенна дієта", "VO₂ max", "Хронотип", "Рак молочної залози", "Рак простати",
                  "Гіпертензія", "Хвороба Альцгеймера", "Остеопороз"],
        groups=None,  # = Wellness + Disease
        faq=[],
    ),
}
PRODUCTS["complex"]["groups"] = [("Частина Wellness", PRODUCTS["wellness"]["groups"][0][1]),
                                 ("Частина Disease", PRODUCTS["disease"]["groups"][0][1])]
ORDER = ["wellness", "disease", "complex"]

# ---------- спільні частини ----------
# Montserrat лежить у assets/fonts (одна змінна гарнітура 400–800 на алфавіт, без запитів до Google)
FONTS = (ROOT / "assets" / "fonts.css").read_text(encoding="utf-8")
FONTS = '<link rel="preload" href="assets/fonts/montserrat-cyrillic.woff2" as="font" type="font/woff2" crossorigin>\n<style>' + re.sub(r"\s+", " ", re.sub(r"/\*.*?\*/", "", FONTS)).replace("url(fonts/", "url(assets/fonts/").strip() + "</style>"

def head(title, desc, extra_css="", extra_head=""):
    return f"""<!doctype html>
<html lang="uk">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex,nofollow">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#ffffff">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{FONTS}
<link rel="stylesheet" href="assets/site.css">
{f'<style>{extra_css}</style>' if extra_css else ''}
{extra_head}
</head>
<body>
"""

def header(active):
    nav = "".join(f'<a href="{h}"{CUR if k == active else ""}>{t}</a>' for k, h, t in NAV)
    return f"""<div class="frame">
  <header class="top">
    <a href="index.html" aria-label="HUMESS — на головну"><img class="logo" src="assets/humess-logo-brand.webp" alt="HUMESS" width="120" height="30"></a>
    <nav aria-label="Основна навігація">{nav}</nav>
    <div class="tel"><a href="tel:{TEL}">{PHONE}</a><small>{HOURS}</small></div>
    <a class="btn primary head-cta" href="#consult">Безкоштовна консультація</a>
    <a class="icon-btn call" href="tel:{TEL}" aria-label="Зателефонувати">{I['phone']}</a>
    <button class="icon-btn burger" id="menuOpen" aria-label="Відкрити меню" aria-controls="menu" aria-expanded="false">{I['burger']}</button>
  </header>
"""

def menu(active):
    prods = "".join(
        f'<a class="prod p-{k}" href="{k}.html"><img src="{thumb(PRODUCTS[k]["img"])}" alt="" width="48" height="48" loading="lazy"><span><b>{PRODUCTS[k]["name"]}</b>'
        f'<small>{PRODUCTS[k]["n"].upper()}</small></span>{I["chev"]}</a>' for k in ORDER)
    prods += f'<a class="prod p-care" href="care.html"><span class="sw"></span><span><b>Ведення з лікарем</b><small>ПРОГРАМА ~2 МІСЯЦІ</small></span>{I["chev"]}</a>'
    links = [("pricing", "pricing.html", "Ціни"), ("about", "about.html", "Про нас"), ("labs", "laboratories.html", "Лабораторії"),
             ("blog", "blog.html", "Блог"), ("faq", "index.html#faq", "Питання та відповіді"), ("contacts", "contacts.html", "Контакти")]
    lk = "".join(f'<a href="{h}"{CUR if k == active else ""}>{t}{I["chev"]}</a>' for k, h, t in links)
    return f"""
<div class="menu" id="menu" role="dialog" aria-modal="true" aria-label="Меню" aria-hidden="true">
  <div class="bar">
    <img class="logo" src="assets/humess-logo-brand.webp" alt="HUMESS" width="96" height="24">
    <button class="icon-btn" id="menuClose" aria-label="Закрити меню">{I['close']}</button>
  </div>
  <p class="label">Продукти</p>
  <div class="prods">{prods}</div>
  <nav class="links" aria-label="Меню">{lk}</nav>
  <div class="foot">
    <a class="btn primary" href="#consult">Безкоштовна консультація</a>
    <div class="row">
      <a class="btn soft" href="tel:{TEL}">Зателефонувати</a>
      <a class="btn soft" href="{TG}" target="_blank" rel="noopener">Telegram</a>
    </div>
    <p class="hours">{PHONE} · {HOURS}</p>
  </div>
</div>
"""

def consult(title="Безкоштовна консультація", text="Розкажемо, який тест підходить саме вам, і відповімо на запитання."):
    return f"""
  <section class="consult" id="consult">
    <div class="consult-in">
      <div class="copyc">
        <h2>{title}</h2>
        <p>{text}</p>
        <ul>
          <li>{I['check']}Передзвонимо в робочий час</li>
          <li>{I['check']}Працюємо по всій Україні</li>
        </ul>
      </div>
      <form class="form" novalidate>
        <label class="field">Ім’я<input name="name" autocomplete="given-name" placeholder="Ваше ім’я" required></label>
        <label class="field">Телефон<input name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="+380" required></label>
        <button class="btn primary" type="submit">Залишити заявку</button>
        <div class="or">або</div>
        <a class="btn tg" href="{TG}" target="_blank" rel="noopener">{I['tg']}Написати в Telegram</a>
        <p class="legal">Натискаючи кнопку, ви погоджуєтесь з <a href="{SITE}/privacy-policy/" target="_blank" rel="noopener">політикою конфіденційності</a>.</p>
        <div class="done" role="status"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M7.5 12.5l3 3 6-7"/></svg><b>Дякуємо!</b>Ми зателефонуємо вам найближчим часом.</div>
      </form>
    </div>
  </section>
"""

FOOTER = f"""
<footer class="footer" id="contacts">
  <div class="frame">
    <div class="contacts">
      <img class="logo" src="assets/humess-logo-white.webp" alt="HUMESS" width="104" height="26">
      <a class="ph" href="tel:{TEL}">{PHONE}</a>
      <span>{HOURS}</span>
      <a href="mailto:health@humess.com">health@humess.com</a>
      <span>м. Львів, вул. Залізнична, 7</span>
      <div class="soc">
        <a href="{TG}" target="_blank" rel="noopener">Telegram</a>
        <a href="https://instagram.com/humess_ukraine/" target="_blank" rel="noopener">Instagram</a>
        <a href="https://facebook.com/humess.ukraine" target="_blank" rel="noopener">Facebook</a>
        <a href="https://youtube.com/@HumessTeam" target="_blank" rel="noopener">YouTube</a>
      </div>
    </div>
    <div class="cols">
      <div><h4>ДНК-тести</h4><a href="wellness.html">Wellness</a><a href="disease.html">Disease</a><a href="complex.html">Complex</a><a href="care.html">Ведення з лікарем</a><a href="pricing.html">Ціни</a></div>
      <div><h4>Компанія</h4><a href="about.html">Про нас</a><a href="laboratories.html">Лабораторії</a><a href="blog.html">Блог</a><a href="contacts.html">Контакти</a></div>
      <div><h4>Клієнтам</h4><a href="pricing.html#pay">Оплата та доставка</a><a href="{SITE}/public-contract/" target="_blank" rel="noopener">Публічна оферта</a><a href="{SITE}/pdf/liczenziya-tov-humess.pdf" target="_blank" rel="noopener">Ліцензія</a><a href="{SITE}/privacy-policy/" target="_blank" rel="noopener">Політика конфіденційності</a><a href="design-system.html">Дизайн-стратегія</a></div>
    </div>
    <div class="legal">
      <span>Результати ДНК-тестування мають інформаційний характер і не є медичним діагнозом.</span>
      <span>ТОВ «ХЮМЕСС» · HUMESS © 2022–2026</span>
    </div>
  </div>
</footer>
"""

def dock(kind, product=None):
    if kind == "product":
        p = PRODUCTS[product]
        left = f'<div class="dprice"><b>{p["price"]} грн</b><small>або 3 × {p["inst"]} грн</small></div>'
        right = '<a class="btn primary" href="#consult" tabindex="-1">Замовити тест</a>'
    else:
        left = f'<a class="btn soft" href="dna-finder.html" tabindex="-1"><span class="spark"></span>Підібрати</a>'
        right = '<a class="btn primary" href="#consult" tabindex="-1">Консультація</a>'
    return f'\n<div class="dock" id="dock" aria-hidden="true">{left}{right}</div>\n'

def page(out, title, desc, active, body, extra_css="", extra_js="", dock_kind="default", product=None, with_consult=True, chrome=True, extra_head=""):
    """chrome=False — сторінка без шапки, меню, підвалу й липкої панелі (дизайн-система)."""
    doc = head(title, desc, extra_css, extra_head) + (header(active) if chrome else '<div class="frame">\n') + body
    if with_consult:
        doc += consult()
    doc += "</div>\n"
    if chrome:
        doc += FOOTER + dock(dock_kind, product) + menu(active)
    doc += '<script src="assets/site.js"></script>\n'
    if extra_js:
        doc += f"<script>\n{extra_js}\n</script>\n"
    doc += "</body>\n</html>\n"
    (ROOT / out).write_text(doc, encoding="utf-8")
    print("built", out)

def fill(text):
    """Підставляє {{icon:name}} і {{PHONE}} тощо у тілах сторінок."""
    for k, v in I.items():
        text = text.replace("{{icon:%s}}" % k, v)
    return (text.replace("{{PHONE}}", PHONE).replace("{{TEL}}", TEL).replace("{{HOURS}}", HOURS)
                .replace("{{TG}}", TG).replace("{{SITE}}", SITE))

# ---------- спільні блоки для сторінок ----------
STEPS = """
  <section class="sec" id="how">
    <span class="kicker">Як це працює</span>
    <h2>Чотири кроки — і ви знаєте свою ДНК</h2>
    <p class="sub">Не виходячи з дому. Без крові та болю.</p>
    <ol class="steps">
      <li><div><h3>Залишаєте заявку</h3><p>Оберіть пакет на сайті або отримайте безкоштовну консультацію.</p></div></li>
      <li><div><h3>Отримуєте набір поштою</h3><p>Пробірка GeneFix для слини, інструкція і пакет для відправки.</p></div></li>
      <li><div><h3>Здаєте слину вдома</h3><p>Збираєте зразок за інструкцією і відправляєте назад. Далі працює лабораторія.</p><span class="tagline">5–8 ТИЖНІВ</span></div></li>
      <li><div><h3>Звіт і розмова з лікарем</h3><p>Онлайн-звіт і безкоштовна консультація лікаря — 60 хвилин, телефоном або відео.</p></div></li>
    </ol>
  </section>
"""

def pack_row(k):
    p = PRODUCTS[k]
    return (f'<a class="pack p-{k}" href="{k}.html"><div class="shot"><img src="{p["img"]}" alt="Упаковка HUMESS {p["name"]}" loading="lazy" width="320" height="320"></div>'
            f'<div class="txt"><h3>{p["name"]}</h3><span class="n">{p["n"].upper()}</span><p>{p["short"]}</p><span class="price">{p["price"]} грн</span></div>'
            f'<span class="arr" aria-hidden="true">{I["arrow"]}</span><span class="btn primary cta">Детальніше</span></a>')

def product_page(k):
    p = PRODUCTS[k]
    old = f'<s>{p["old"]} грн</s><span class="chip tone">−30%</span>' if p["old"] else ""
    areas = "".join(f'<div class="tile"><span class="ic">{I["target"]}</span><span><h3>{t}</h3><p>{d}</p></span></div>' for t, d in p["areas"])
    ex = "".join(f'<span class="tag">{e}</span>' for e in p["examples"])
    cats_html = ""
    for gtitle, items in p["groups"]:
        first, rest = (items[:6], items[6:]) if len(items) > 9 else (items, [])
        row = lambda it: f'<div class="cat">{it[0]}<b>{it[1]}</b></div>'
        more = ""
        if rest:
            more = (f'<details class="cats-more"><summary><span class="when-closed">Показати всі {len(items)} категорій</span>'
                    f'<span class="when-open">Згорнути</span></summary><div class="cats">{"".join(map(row, rest))}</div></details>')
        cats_html += f'<h3 class="cats-title">{gtitle}</h3><div class="cats">{"".join(map(row, first))}</div>{more}'
    faq_items = p["faq"] + [
        ("Скільки чекати результати?", "Від 5 до 8 тижнів з моменту, коли зразок надійшов до лабораторії."),
        ("У якому вигляді я отримаю звіт?", "Онлайн-звіт із поясненнями по кожному показнику. Після нього — безкоштовна консультація лікаря на 60 хвилин."),
        ("Як правильно здати слину?", "Зранку натще; за 12 годин — без алкоголю і кофеїну, за годину — без їжі, напоїв, куріння й зубної пасти. Детальна інструкція є в наборі."),
    ]
    faq = "".join(f'<details><summary>{q}<i></i></summary><div class="ans">{a}</div></details>' for q, a in faq_items)
    others = "".join(pack_row(o) for o in ORDER if o != k)
    body = f"""
  <section class="page-hero colored p-{k}" aria-label="{p['name']}" data-dock-after>
    <svg class="strands" aria-hidden="true"></svg>
    <div class="ph-in">
      <div class="info">
        <nav class="crumbs" aria-label="Навігація"><a href="index.html">Головна</a><span aria-hidden="true">/</span><a href="index.html#packs">ДНК-тести</a><span aria-hidden="true">/</span><span>{p['name']}</span></nav>
        <span class="chip tone">HUMESS {p['name'].upper()} · {p['n'].upper()}</span>
        <h1 style="margin-top:12px">{p['h1']}</h1>
        <p class="lead">{p['lead']}</p>
        <div style="margin-top:18px"><div class="price-line"><b>{p['price']} грн</b>{old}</div>
        <p class="price-note">або <b>3 × {p['inst']} грн</b> частинами</p></div>
      </div>
      <div class="visual"><img src="{p['img']}" alt="Упаковка HUMESS {p['name']}" width="320" height="320"></div>
      <div class="acts info">
        <a class="btn primary" href="#consult">Замовити тест</a>
        <a class="btn ghost" href="#consult">Отримати консультацію</a>
      </div>
    </div>
    <div class="facts">
      <div><b>{p['n'].split()[0]}</b><span>показників</span></div>
      <div><b>5–8 тиж.</b><span>до результату</span></div>
      <div><b>60 хв</b><span>консультація лікаря</span></div>
    </div>
  </section>

  <section class="sec p-{k}">
    <span class="kicker" style="color:var(--tone)">Що ви дізнаєтесь</span>
    <h2>{p['short'].rstrip('.')}</h2>
    <p class="sub">Приклади показників зі звіту:</p>
    <div class="tags">{ex}</div>
    <div class="tiles" style="margin-top:22px">{areas}</div>
  </section>

  <section class="sec p-{k}" id="cats">
    <span class="kicker" style="color:var(--tone)">Усі показники</span>
    <h2>Що саме досліджуємо</h2>
    <p class="sub">Кількість показників у кожній категорії.</p>
    {cats_html}
  </section>

  <section class="sec" id="kit">
    <div class="split">
      <div>
        <span class="kicker">Набір</span>
        <h2>Що прийде вам поштою</h2>
        <p class="sub">Доставка Новою поштою по всій Україні.</p>
      </div>
      <ul class="checks">
        <li><span><b>Детальна інструкція</b> — як зібрати зразок крок за кроком</span></li>
        <li><span><b>Пробірка GeneFix GFX-01</b> для слини (Cell Projects Limited, Велика Британія)</span></li>
        <li><span><b>Захисний пакет</b> для транспортування</span></li>
        <li><span><b>Пакунок для зворотної доставки</b> зразка</span></li>
      </ul>
    </div>
  </section>
{STEPS}
  <section class="sec" id="faq">
    <div class="split">
      <div><span class="kicker">Питання та відповіді</span><h2>Часті запитання про {p['name']}</h2></div>
      <div class="faq">{faq}</div>
    </div>
  </section>

  <section class="sec">
    <h2>Інші пакети</h2>
    <p class="sub">Кожен продукт впізнається за кольором упаковки.</p>
    <div class="packs two">{others}</div>
  </section>
"""
    css = """
.cats-title{font-size:15px;font-weight:800;color:var(--ink);margin:22px 0 10px}
.cats-title:first-of-type{margin-top:0}
.packs.two{grid-template-columns:1fr}
@media (min-width:700px){.packs.two{grid-template-columns:1fr 1fr}}
"""
    page(f"{k}.html", f"HUMESS {p['name']} · {p['n']} — ДНК-тест", p["lead"], "product", body,
         extra_css=css, dock_kind="product", product=k)

# ---------- блог ----------
import re, json, math

BLOG_CATS = {  # ключ: (назва, колір пакета)
    "dna": ("Про ДНК-тест", "complex"),
    "food": ("Харчування і травлення", "wellness"),
    "body": ("Тіло і самопочуття", "wellness"),
    "risk": ("Ризики та схильності", "disease"),
    "mind": ("Розум і характер", "care"),
}
UA_MONTHS = ["січня", "лютого", "березня", "квітня", "травня", "червня", "липня", "серпня", "вересня", "жовтня", "листопада", "грудня"]
def ua_date(iso):
    y, m, d = map(int, iso.split("-"))
    return f"{d} {UA_MONTHS[m-1]} {y}"

# Демо-статті (тексти написані для прототипу; у бойовій версії — статті з блогу клієнта)
ARTICLES = [
    dict(slug="blog-histamin", cat="food", product="wellness", date="2026-12-02", updated="2026-12-04",
         title="Гістамін і харчування: чому ті самі продукти переносяться по-різному",
         lead="Сир, вино чи квашена капуста одним не шкодять, а в інших викликають головний біль і почервоніння. Розбираємося, до чого тут гістамін і ферменти, що його розщеплюють.",
         cover="Ферментовані продукти на кухонному столі: квашена капуста, соління, соуси",
         img="assets/blog/histamin-i-kharchuvannya-vid-choho-zalezhyt-indyvidualna-perenosymist-produktiv.webp"),
    dict(slug="blog-temniye-v-ochakh", cat="body", product="complex", date="2026-12-01", updated="2026-12-04",
         title="Чому темніє в очах, коли різко встаєш",
         lead="Кілька секунд «мушок» і запаморочення після підйому з ліжка — знайоме багатьом. Пояснюємо, що відбувається з тиском і коли це привід піти до лікаря.",
         cover="Жінка сидить на ліжку і тримається за голову після різкого підйому",
         img="assets/blog/chomu-pislya-rizkoho-pidyomu-z-lizhka-temniye-v-ochakh.webp"),
    dict(slug="blog-povtoryty-dnk-test", cat="dna", product="complex", date="2026-11-28", updated="2026-12-04",
         title="Чи потрібно повторювати ДНК-тест?",
         lead="Аналіз крові здають регулярно, а ДНК-тест — один раз. Чому так і що робити з результатами, коли змінюються ваші цілі.",
         cover="Пробірка зі зразком слини в руці, поруч набір HUMESS",
         img="assets/b/tube.webp"),
]
# Інші статті зі списку блогу клієнта (лише заголовки — ведуть на оригінал)
ORIGINAL_POSTS = [  # (заголовок, категорія, дата, slug на humess.com, фото, alt)
    ("Чому деякі люди частіше прокидаються від власного хропіння?", "risk", "2026-12-03", "chomu-deyaki-lyudy-chastishe-prokydayutsya-vid-vlasnoho-khropinnya", "image4-47c5e29e11de82d8.png", "Чоловік спить на спині з відкритим ротом і хропе"),
    ("Чому запах парфумів для одних приємний, а для інших нестерпний?", "body", "2026-11-24", "chomu-zapakh-parfumiv-dlya-odnykh-pryyemnyy-a-dlya-inshykh-nesterpnyy", "image3-cec3446f15a62781.png", "Вітрина магазину парфумів з флаконами на полицях"),
    ("Чому деякі люди частіше стискають щелепи, навіть не помічаючи цього?", "risk", "2026-11-23", "chomu-deyaki-lyudy-chastishe-styskayut-shchelepy-navit-ne-pomichayuchy-tsoho", "image3-bac4fc9f730fd6c4.png", "Жінка тримається руками за щелепу від болю"),
    ("Гостра їжа: чому в одних людей виникає відчуття жару, а в інших — ні?", "food", "2026-11-19", "hostra-yizha-chomu-v-odnykh-lyudey-vynykaye-vidchuttya-zharu-a-v-inshykh-ni", "image2-326a8d4c94cf5403.webp", "Руки нарізають гострий перець чилі на дошці"),
    ("Чому після однакових фізичних навантажень одні люди більше пітніють?", "body", "2026-11-18", "chomu-pislya-odnakovykh-fizychnykh-navantazhen-odni-lyudy-bilshe-pitniyut", "image1-828687f31f850b6d.webp", "Чоловік після пробіжки витирає піт рушником на стадіоні"),
    ("Чому одні люди краще розрізняють відтінки кольорів?", "risk", "2026-11-12", "chomu-odni-lyudy-krashche-rozriznyayut-vidtinky-koloriv", "image1-986f0782193f4c7d.png", "Жінка розглядає палітру зелених відтінків"),
]
def original_item(t):
    title, cat, date, slug, img, alt = t
    return dict(title=title, cat=cat, date=date, href=f"{SITE}/blog/{slug}/", img=f"assets/blog/{slug}.webp", cover=alt)

def read_minutes(html_text):
    words = len(re.sub(r"<[^>]+>", " ", html_text).split())
    return max(1, math.ceil(words / 180))

def cover(pack, label, cls="cover", img=None, eager=False):
    if img:
        load = 'fetchpriority="high"' if eager else 'loading="lazy"'
        return f'<div class="{cls} photo p-{pack}"><img src="{img}" alt="{html.escape(label)}" {load} decoding="async"></div>'
    return f'<div class="{cls} p-{pack}" role="img" aria-label="{html.escape(label)}"><svg class="strands" aria-hidden="true"></svg></div>'

def post_card(a, big=False):
    name, pack = BLOG_CATS[a["cat"]]
    mins = a.get("mins")
    meta = ua_date(a["date"]) + (f" · {mins} хв читання" if mins else "")
    ext = a.get("href", "").startswith("http")
    badge = '<span class="chip ext">humess.com</span>' if ext else ""
    tgt = ' target="_blank" rel="noopener"' if ext else ""
    return (f'<a class="post-card{" feat" if big else ""}" href="{a.get("href", a.get("slug", "") + ".html")}"{tgt} data-cat="{a["cat"]}" data-title="{html.escape(a["title"].lower())}">'
            f'{cover(pack, a.get("cover", a["title"]), img=a.get("img"), eager=big)}'
            f'<div class="pc-body"><span class="chip tone p-{pack}">{name}</span>{badge}<h3>{a["title"]}</h3>'
            f'{"<p>" + a["lead"] + "</p>" if a.get("lead") else ""}<span class="pc-meta">{meta}</span></div></a>')

def product_callout(k, topic):
    p = PRODUCTS[k]
    return (f'<aside class="post-product p-{k}"><img src="{thumb(p["img"])}" alt="Упаковка HUMESS {p["name"]}" width="80" height="80" loading="lazy">'
            f'<div><span class="kicker" style="color:var(--tone)">Що покаже ДНК-тест</span><b>{p["name"]} · {p["n"]}</b>'
            f'<p>{topic}</p><a class="btn primary sm" href="{k}.html">Детальніше про {p["name"]}</a></div></aside>')

PRODUCT_TOPICS = {
    "blog-histamin": "У звіті Wellness — алергії, чутливість до природних сполук і здоров’я травної системи. З лікарем ви розберете, на що звернути увагу саме вам.",
    "blog-temniye-v-ochakh": "Серце і судини є і в Wellness, і в Disease. Complex поєднує обидва звіти — один зразок слини.",
    "blog-povtoryty-dnk-test": "Complex — 361–365 показників одним тестом: харчування, спорт, довголіття і генетичні ризики.",
}

def article_page(a):
    raw = (SRC / "articles" / f"{a['slug']}.html").read_text(encoding="utf-8")
    name, pack = BLOG_CATS[a["cat"]]
    mins = read_minutes(raw)
    a["mins"] = mins
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', raw)
    toc = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in heads)
    body = raw.replace("{{product}}", product_callout(a["product"], PRODUCT_TOPICS[a["slug"]]))
    others = [o for o in ARTICLES if o["slug"] != a["slug"]]
    for o in others:
        o.setdefault("mins", read_minutes((SRC / "articles" / f"{o['slug']}.html").read_text(encoding="utf-8")))
    rel = [dict(o) for o in others] + [original_item(ORIGINAL_POSTS[0])]
    url = f"https://primeson-web.github.io/humess-concept/{a['slug']}.html"
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["lead"],
          "datePublished": a["date"], "dateModified": a["updated"], "inLanguage": "uk", "articleSection": name,
          "author": {"@type": "Organization", "name": "HUMESS"},
          "publisher": {"@type": "Organization", "name": "HUMESS", "url": SITE}, "mainEntityOfPage": url}
    extra_head = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
    page_body = f"""
  <article class="post p-{pack}">
    <header class="post-head" data-dock-after>
      <nav class="crumbs" aria-label="Навігація"><a href="index.html">Головна</a><span aria-hidden="true">/</span><a href="blog.html">Блог</a><span aria-hidden="true">/</span><a href="blog.html?cat={a['cat']}">{name}</a></nav>
      <span class="chip tone">{name}</span>
      <h1>{a['title']}</h1>
      <p class="lead">{a['lead']}</p>
      <div class="post-meta">
        <span class="author"><span class="av" aria-hidden="true">H</span><span><b>Редакція HUMESS</b><small>Демо-текст для прототипу</small></span></span>
        <span class="dates"><span>Опубліковано: <time datetime="{a['date']}">{ua_date(a['date'])}</time></span><span>Оновлено: <time datetime="{a['updated']}">{ua_date(a['updated'])}</time></span><span>{mins} хв читання</span></span>
      </div>
    </header>
    <figure class="post-cover">{cover(pack, a['cover'], 'cover wide', img=a.get('img'), eager=True)}<figcaption>{a['cover']}</figcaption></figure>
    <div class="post-grid">
      <aside class="post-toc">
        <details open><summary>Зміст статті<i></i></summary><ol>{toc}</ol></details>
      </aside>
      <div class="post-body">
{body}
        <section class="post-sources" aria-label="Джерела">
          <h2 id="dzherela">Джерела</h2>
          <p>У бойовій версії тут — нумерований список наукових джерел з посиланнями на DOI або PubMed, <b>без службових хвостів</b> на кшталт <code>?utm_source=…</code>. У прототипі джерел немає, бо це демо-текст.</p>
        </section>
        <div class="share">
          <b>Поділитися</b>
          <a class="tag" href="https://t.me/share/url?url={url}" target="_blank" rel="noopener">Telegram</a>
          <a class="tag" href="viber://forward?text={url}">Viber</a>
          <button class="tag" type="button" data-copy-url>Скопіювати посилання</button>
        </div>
      </div>
    </div>
  </article>

  <section class="sec">
    <h2>Читайте також</h2>
    <div class="rail posts" style="--cols:3;margin-top:20px">{''.join(post_card(r) for r in rel[:3])}</div>
    <div class="pager" aria-hidden="true"></div>
  </section>
"""
    toc_js = "if (innerWidth < 1000) document.querySelectorAll('.post-toc details').forEach(d => d.open = false);"
    page(f"{a['slug']}.html", f"{a['title']} · Блог HUMESS", a["lead"], "blog", page_body,
         extra_css=(SRC / "pages" / "blog.css").read_text(encoding="utf-8"), extra_head=extra_head, extra_js=toc_js)

def blog_index():
    for a in ARTICLES:
        a["mins"] = read_minutes((SRC / "articles" / f"{a['slug']}.html").read_text(encoding="utf-8"))
    items = [dict(a) for a in ARTICLES] + [original_item(t) for t in ORIGINAL_POSTS]
    items.sort(key=lambda x: x["date"], reverse=True)
    counts = {k: sum(1 for i in items if i["cat"] == k) for k in BLOG_CATS}
    chips = f'<button class="fchip" data-f="all" aria-pressed="true">Усі статті <b>{len(items)}</b></button>' + "".join(
        f'<button class="fchip p-{pack}" data-f="{k}" aria-pressed="false"><i></i>{name} <b>{counts[k]}</b></button>'
        for k, (name, pack) in BLOG_CATS.items() if counts[k])
    featured = next(i for i in items if "slug" in i)  # головна картка — завжди наша стаття
    rest = [i for i in items if i is not featured]
    body = f"""
  <section class="page-hero" aria-label="Блог" data-dock-after>
    <div class="ph-in" style="min-height:0">
      <div class="info">
        <nav class="crumbs" aria-label="Навігація"><a href="index.html">Головна</a><span aria-hidden="true">/</span><span>Блог</span></nav>
        <span class="kicker">Блог HUMESS</span>
        <h1>Чому ми різні — і що з цим робити</h1>
        <p class="lead">Пояснюємо простою мовою, як гени впливають на харчування, тіло і самопочуття. Статті пише генетик.</p>
        <label class="search"><span class="sr-only">Пошук статей</span>{I['target']}<input id="q" type="search" placeholder="Пошук: гістамін, сон, тиск…" autocomplete="off"></label>
      </div>
    </div>
  </section>

  <section class="sec" style="padding-top:20px">
    <div class="fchips" role="group" aria-label="Категорії">{chips}</div>
    <div class="posts-grid" id="posts">
      {post_card(featured, big=True)}
      {''.join(post_card(r) for r in rest)}
    </div>
    <p class="empty" id="empty" hidden>Нічого не знайшли. Спробуйте інше слово або <button type="button" id="reset">покажіть усі статті</button>.</p>
    <p class="demo-note">Прототип: 3 статті зроблено в новому шаблоні (з часом читання). Решта — статті з поточного блогу з їхніми фото, ведуть на humess.com.</p>
  </section>
"""
    js = """
(() => {
  const q = document.getElementById('q'), cards = [...document.querySelectorAll('#posts .post-card')];
  const chips = [...document.querySelectorAll('.fchip')], empty = document.getElementById('empty');
  let cat = new URLSearchParams(location.search).get('cat') || 'all';
  function apply(){
    const t = q.value.trim().toLowerCase(); let n = 0;
    cards.forEach(c => { const ok = (cat === 'all' || c.dataset.cat === cat) && (!t || c.dataset.title.includes(t)); c.hidden = !ok; if (ok) n++; });
    chips.forEach(ch => ch.setAttribute('aria-pressed', ch.dataset.f === cat));
    empty.hidden = n > 0;
    requestAnimationFrame(() => window.HUMESS && window.HUMESS.drawStrands());
  }
  chips.forEach(ch => ch.addEventListener('click', () => { cat = ch.dataset.f; history.replaceState(null, '', cat === 'all' ? 'blog.html' : 'blog.html?cat=' + cat); apply(); }));
  q.addEventListener('input', apply);
  document.getElementById('reset').addEventListener('click', () => { q.value = ''; cat = 'all'; apply(); });
  apply();
})();
"""
    page("blog.html", "Блог HUMESS — гени, харчування, самопочуття", "Статті генетика про те, як ДНК впливає на харчування, тіло і самопочуття.", "blog", body,
         extra_css=(SRC / "pages" / "blog.css").read_text(encoding="utf-8"), extra_js=js)


def build():
    for k in ORDER:
        product_page(k)
    for a in ARTICLES:
        article_page(a)
    blog_index()
    pages = [
        ("index.html", "HUMESS · ДНК-тести", "ДНК-тести HUMESS: Wellness, Disease, Complex. Зразок слини вдома, звіт і консультація лікаря.", "home", "home"),
        ("pricing.html", "Ціни на ДНК-тести · HUMESS", "Ціни на ДНК-тести HUMESS, оплата частинами, доставка.", "pricing", "pricing"),
        ("about.html", "Про нас · HUMESS", "Команда HUMESS: науковці й лікарі з Данії та України.", "about", "about"),
        ("laboratories.html", "Лабораторії · HUMESS", "Лабораторія-партнер Eurofins Genomics Denmark, ISO 15189:2022.", "labs", "laboratories"),
        ("contacts.html", "Контакти · HUMESS", "Телефон, Telegram, email і адреса HUMESS.", "contacts", "contacts"),
        ("care.html", "Ведення з лікарем · HUMESS", "Індивідуальна програма оздоровлення на основі аналізів крові та УЗД.", "product", "care"),
        ("design-system.html", "Дизайн-стратегія · HUMESS", "Дизайн-стратегія сайту HUMESS: задача, аудиторія, тон, візуальна мова, карта сайту і дизайн-система.", "ds", "design-system"),
    ]
    for out, title, desc, active, name in pages:
        body = fill((SRC / "pages" / f"{name}.html").read_text(encoding="utf-8"))
        css_f, js_f = SRC / "pages" / f"{name}.css", SRC / "pages" / f"{name}.js"
        css = css_f.read_text(encoding="utf-8") if css_f.exists() else ""
        js = js_f.read_text(encoding="utf-8") if js_f.exists() else ""
        body = body.replace("{{packs}}", "".join(pack_row(k) for k in ORDER)).replace("{{steps}}", STEPS)
        page(out, title, desc, active, body, extra_css=css, extra_js=js,
             with_consult=(name != "design-system"), chrome=(name != "design-system"))

# ---------- офлайн ----------
OFFLINE_BODY = f"""
  <main class="offline">
    <section class="wrap" style="padding:48px 0 64px;max-width:560px">
      <h1>Немає з’єднання</h1>
      <p class="lead">Схоже, інтернет зник або дуже повільний. Сторінки, які ви вже відкривали, працюють і без мережі.</p>
      <div class="offline-actions" style="display:grid;gap:10px;margin:24px 0">
        <button class="btn primary" type="button" onclick="location.reload()">Спробувати ще раз</button>
        <a class="btn soft" href="tel:{TEL}">{I['phone']}Зателефонувати {PHONE}</a>
      </div>
      <h2 style="font-size:20px;margin-top:32px">Доступні без інтернету</h2>
      <ul id="saved" style="padding-left:18px;line-height:2"></ul>
    </section>
  </main>"""
OFFLINE_JS = """
(async () => {
  const ul = document.getElementById('saved'); if (!ul || !('caches' in window)) return;
  const names = {'':'Головна','index.html':'Головна','wellness.html':'Wellness','disease.html':'Disease','complex.html':'Complex',
    'pricing.html':'Ціни','contacts.html':'Контакти','about.html':'Про нас','laboratories.html':'Лабораторії','care.html':'Ведення з лікарем','blog.html':'Блог','dna-finder.html':'Підбір тесту'};
  const seen = new Set();
  for (const k of await caches.keys()) for (const r of await (await caches.open(k)).keys()){
    const f = new URL(r.url).pathname.split('/').pop();
    if (!(f in names) || f === 'offline.html' || seen.has(names[f])) continue;
    seen.add(names[f]); const li = document.createElement('li'); li.innerHTML = '<a href="' + (f || './') + '">' + names[f] + '</a>'; ul.appendChild(li);
  }
})();"""

PRECACHE = ["./", "index.html", "offline.html", "wellness.html", "disease.html", "complex.html", "contacts.html",
            "assets/site.css", "assets/site.js", "assets/fonts/montserrat-cyrillic.woff2", "assets/fonts/montserrat-latin.woff2",
            "assets/humess-logo-brand.webp", "assets/humess-logo-white.webp"] + \
           [f"assets/b/{k}{s}.webp" for k in ("wellness", "disease", "complex") for s in ("", "-s")]

def service_worker():
    import hashlib
    h = hashlib.sha1()
    for f in sorted(list(ROOT.glob("*.html")) + [x for x in (ROOT / "assets").rglob("*") if x.is_file()] + [ROOT / "tools" / "sw.template.js"]):
        h.update(f.name.encode()); h.update(f.read_bytes())
    for u in PRECACHE:
        assert u == "./" or (ROOT / u).exists(), u
    sw = (ROOT / "tools" / "sw.template.js").read_text(encoding="utf-8")
    sw = sw.replace("__VERSION__", h.hexdigest()[:10]).replace("__PRECACHE__", json.dumps(PRECACHE))
    (ROOT / "sw.js").write_text(sw, encoding="utf-8")
    print("built sw.js")

if __name__ == "__main__":
    build()
    page("offline.html", "Немає з’єднання · HUMESS", "Сторінка без інтернету.", "", OFFLINE_BODY, extra_js=OFFLINE_JS, with_consult=False)
    service_worker()
