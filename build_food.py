"""Render the food field guide as standalone, readable HTML; filtering is optional."""
from html import escape
import json

GROUPS = {'all':'Всё', 'fruit':'Фрукты', 'fish':'Рыба', 'seafood':'Морепродукты',
          'main':'Блюда', 'snack':'Закуски', 'sweet':'Десерты'}
MONTHS = 'Январь Февраль Март Апрель Май Июнь Июль Август Сентябрь Октябрь Ноябрь Декабрь'.split()


def ext(url, label):
    return f'<a href="{escape(url)}" rel="noopener noreferrer" target="_blank">{escape(label)} ↗</a>'


def build_food(root, places):
    book = json.loads((root/'foods.json').read_text())
    photos = json.loads((root/'food-photos.json').read_text())
    rows, refs = book['items'], book['refs']
    def card(row):
        key = row['id']
        group = row['groups'][0]
        photo = photos.get(key)
        pic = (f'<a class="food-photo" href="img/food/{key}.webp" aria-label="Увеличить фото: {escape(row["name"])}">'
               f'<img src="img/food/{key}.webp" width="140" height="122" loading="lazy" alt="{escape(photo["alt"])}"></a>') if photo else ''
        months = row.get('months', [])
        encoded = 'all' if months == 'all' else ' '.join(map(str, months))
        season = f'<p class="season"><b>Когда:</b> {escape(row["season"])}</p>' if months else ''
        links = ''.join('<li>'+ext(refs[r][1],refs[r][0])+'</li>' for r in row['refs'])
        clips = row.get('clips', [])
        seen = ('<small>Видео по-русски</small><ul>' +
                ''.join('<li>'+ext(url,label)+'</li>' for label,url in clips) + '</ul>') if clips else ''
        caution = f'<p class="food-caution"><b>На рынке:</b> {escape(row["caution"])}</p>' if row.get('caution') else ''
        place = places.get(row.get('place'))
        local = f'<p class="near"><a href="./#/{place["area"]}/all/{place["id"]}">В дневнике: {escape(place["name"])} →</a></p>' if place else ''
        return f"""<article class="food-card" id="dish-{key}" data-groups="{' '.join(row['groups'])}" data-months="{encoded}" data-video="{'ru' if clips else ''}">
        <div class="food-intro">{pic}<small>{GROUPS[group]}</small><h2>{escape(row['name'])}</h2><p class="where">{escape(row['location'])}</p></div>
        <div class="say"><b lang="th">{escape(row['th'])}</b><span>{escape(row['pron'])}</span></div>
        <p>{escape(row['taste'])}</p>{season}{caution}
        <details><summary>Как выбрать или заказать</summary><p>{escape(row['tip'])}</p>{local}{seen}<small>Источники</small><ul>{links}</ul></details></article>"""

    picks = ''.join(f'<button type="button" data-kind="{key}" aria-pressed="{str(key=="all").lower()}">{name}</button>' for key,name in GROUPS.items())
    options = ''.join(f'<option value="{i}">{m}</option>' for i,m in enumerate(MONTHS,1))
    credits = ''.join(f'<li>{ext(p["source"],p["title"])} — {escape(p["author"])} · {ext(p["licenseUrl"],p["license"])}</li>' for p in photos.values())
    cards = '\n'.join(map(card, rows))
    (root/'food.html').write_text(f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#173f36"><meta name="description" content="Что попробовать на востоке Таиланда: фрукты по месяцам, рыба и морепродукты, местные блюда и тайские названия для заказа.">
<title>Что попробовать? — Береговой дневник</title><link rel="icon" href="icon.svg"><link rel="apple-touch-icon" href="touch.png">
<link rel="stylesheet" href="style.css?v=4"><link rel="stylesheet" href="food.css?v=2"><script defer src="food.js?v=2"></script></head>
<body><header class="mast"><a href="./"><img src="icon.svg" alt="" width="34" height="34"> Береговой дневник</a><a class="skip" href="./">← К местам</a></header>
<main><section class="food-hero"><div><div class="kicker"><span>●</span> Восточный Таиланд · Еда</div><h1>Что попробовать<span>?</span></h1><p>Что взять на рынке и что заказать у моря — от Банг-Саре до Ко Чанга. Тайское название в карточке можно показать продавцу.</p></div>
<aside aria-label="Фраза для заказа"><small>За столом</small><b lang="th">ไม่ใส่พริก</b><span>«Май сай пхрик» — без чили</span></aside></section>
<section class="picker" id="picker" aria-label="Фильтры еды" hidden>
<div class="kicker">Выберите по вкусу</div><div class="choices" role="group" aria-label="Категория еды">{picks}</div>
<div class="tools"><label>Поиск по названию<input id="q" type="search" placeholder="Например, краб" maxlength="100"></label>
<label id="month-label" hidden>Месяц поездки<select id="month"><option value="">Все месяцы</option>{options}</select></label></div>
<label class="video-choice"><input type="checkbox" id="video-ru"> Показано в русскоязычных видео</label><p id="scope"></p></section><noscript><p>Ниже весь каталог. Сезон каждого фрукта указан в карточке.</p></noscript>
<p id="result" role="status">Карточек: {len(rows)}</p><p id="empty" hidden>Совпадений нет. <button type="button" id="clear">Сбросить фильтры</button></p>
<div class="food-grid">{cards}</div><footer class="end"><strong>О продуктах и сезонах</strong>
<p>Месяцы показывают, когда стоит искать фрукт, а не всё, что может быть на прилавке. Для восточных садов указан местный сбор; для других плодов подписан общетайский ориентир. Сроки зависят от сорта и погоды.</p><p>Меню подтверждает, что блюдо готовят на побережье, но не то, что рыбу поймали рядом или она есть сегодня. На рынке уточните цену за вес, вес порции и плату за готовку до заказа.</p>
<details><summary>Фотографии и лицензии</summary><p>Фотографии помогают узнать продукт или подачу, а не определяют сорт, место выращивания или ресторан. Снимки с Wikimedia Commons уменьшены и переведены в WebP; миниатюры кадрированы. Лицензия каждого изображения указана рядом с оригиналом.</p><ul>{credits}</ul></details>
<a href="./">← В каталог мест</a></footer></main></body></html>""")
