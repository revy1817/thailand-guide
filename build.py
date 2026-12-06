"""Regenerate the static guide with Python 3; no dependencies or network."""
from pathlib import Path
from html import escape as h
from urllib.parse import urlencode
import json
root = Path(__file__).resolve().parent
places = json.loads((root/'places.json').read_text())
credits = json.loads((root/'credits.json').read_text())
tags = {'all':'Все','green':'Прогулки','culture':'Достопримечательности','view':'Красивый вид','sea':'Купание','food':'Еда','active':'Активно','massage':'Массаж'}
names = {'sare':'Паттайя и окрестности','samet':'Ко Самет','chang':'Ко Чанг'}
subtitles={'sare':'Материк · от Банг-Саре','samet':'Остров · пешком и на такси','chang':'Остров · авто и мото'}
by_id={p['id']:p for p in places}
def e(x): return h(str(x),quote=True)
def src(p):
 img=p['img']
 return 'img/'+img+('.svg' if (root/'img'/(img+'.svg')).exists() else '.webp')
def route(p, mode=None):
 q={'api':'1','destination':p['dest'],'travelmode':mode or p['mode']}
 if p['pid']:q['destination_place_id']=p['pid']
 return 'https://www.google.com/maps/dir/?'+urlencode(q)
def link(url,name):return f'<a href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(name)} ↗</a>'
def card(p):
 n=places.index(p)+1
 a=p['area']; num=f'{n:02}'; mode='Пешком' if p['mode']=='walking' else 'На машине'
 if a=='samet' and p['mode']=='driving': mode='На такси'
 art='<span class="art-label">Иллюстрация</span>' if p.get('img') and src(p).endswith('.svg') else ''
 extras=''.join(link(u,l) for u,l in p.get('more',[]))
 bike=(f'<a class="bike" href="{e(route(p,"two-wheeler"))}" target="_blank" rel="noopener noreferrer" aria-label="Маршрут на мотоцикле: {e(p["name"])}">На мотоцикле ↗</a>' if a!='samet' and p['mode']=='driving' else '')
 if p.get('img'):
  visual=f'''<div class="pic"><img src="{src(p)}" alt="{e(p['alt'])}" width="680" height="350" loading="lazy">{art}<span class="chip">{e(tags[p['tags'][0]])}</span></div>'''
 else:
  label,url=p['gallery']
  visual=f'<div class="place-gallery"><strong>{e(tags[p["tags"][0]])}</strong>{link(url,label)}</div>'
 related=''
 if p.get('related'):
  links=''.join(f'<a href="#/{by_id[k]["area"]}/all/{k}">{e(by_id[k]["name"])} →</a>' for k in p['related'])
  related=f'<div class="related"><b>Ещё в каталоге</b><div class="source-links">{links}</div></div>'
 timing=f'<span class="timing">{e(p["brief"])}</span>' if p.get('brief') else ''
 return f'''<article class="place" id="p-{p['id']}" data-area="{a}" data-tags="{' '.join(p['tags'])}">
 {visual}
 <div class="body"><small>{num} / {e(p['en'])}</small><h3>{e(p['name'])}</h3><p>{e(p['lead'])}</p>
 <div class="facts"><span>◷ На месте: {e(p['time']).lower()}</span><span>↝ {e(p['road'])}</span>{timing}</div>
 <details class="detail"><summary>Что знать перед выходом</summary><dl><dt>Как добраться</dt><dd>{e(p['walk'])}</dd><dt>Учтите</dt><dd>{e(p['note'])}</dd><dt>Деньги и вход</dt><dd>{e(p['fee'])}</dd></dl><div class="source-links">{link(p['source'],p['label'])}{extras}</div>{related}</details>
 <footer><a class="go" href="{e(route(p))}" target="_blank" rel="noopener noreferrer" aria-label="Маршрут: {e(p['name'])}">Маршрут <span aria-hidden="true">↗</span></a><span>{mode}<br>{e(p['pin'])}</span></footer>{bike}</div></article>'''
plans=[('sare','Медленное утро у моря','1,5–2 часа','Начните с круга по парку. Когда проголодаетесь, до столика над водой примерно 250 метров. Можно оставить машину на месте.',['park','food']),('sare','Сад и золотая скала','Около 3 часов','Сначала французский сад, пока прохладно. Потом короткий переезд к скале: вторую остановку можно посмотреть с земли, без лестниц.',['garden','buddha']),('samet','Массаж и закат в одной бухте','Около 2 часов','Сначала запишитесь на массаж ног ближе к вечеру. Затем выйдите на песок Ао Прао: ради заката не придётся переезжать в другую бухту.',['spa','prao'])]
def plan(a,title,t,desc,ids):
 links=''.join(f'<a href="#/{a}/all/{i}">{j+1}. {e(next(p["name"] for p in places if p["id"]==i))} →</a>' for j,i in enumerate(ids))
 return f'<details class="plan" data-area="{a}"><summary><span>{e(title)}</span><em>{e(t)}</em></summary><p>{e(desc)}</p><div>{links}</div></details>'
credititems="".join(f'<li>{link(x["file"],x["title"])} — {e(x["author"])} · {link(x["licenseUrl"],x["license"])}</li>' for x in credits)
head='''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#173f36"><meta name="description" content="Путеводитель по Паттайе и окрестностям, Ко Самету и Ко Чангу: прогулки, пляжи, тайская еда и маршруты в один клик."><title>Куда сегодня? — Паттайя и окрестности, Ко Самет и Ко Чанг</title><link rel="icon" href="icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="touch.png"><link rel="stylesheet" href="style.css?v=3"><script defer src="app.js?v=3"></script></head>'''
body='''<body><header class="mast"><a href="#top"><img src="icon.svg" alt="" width="34" height="34"> Береговой дневник</a><a class="skip" href="#catalog">К местам ↓</a></header><main id="top"><section class="hero"><div><div class="kicker"><span>●</span> Путеводитель · Таиланд</div><h1>Куда сегодня<span>?</span></h1><p>В сад, к морю или за чем-нибудь вкусным. <br>Выберите берег и то, чего хочется сейчас.</p></div><figure class="postcard"><img src="img/cho.webp" width="350" height="155" alt="Пирс в Ао Чо на Ко Самете"><figcaption>Открытка с Самета · Ао Чо</figcaption></figure></section>
 <section class="choose" aria-label="Выбор района и занятия"><div class="kicker">01 / Где гуляем</div><div class="areas">'''
body+=''.join(f'<a class="area" href="#/{k}/all" data-region="{k}"><b>{v}</b><small>{subtitles[k]}</small></a>' for k,v in names.items())
body+='</div><div class="kicker">02 / Чего хочется</div><nav class="moods" aria-label="Занятие">'+''.join(f'<a href="#/sare/{k}" data-mood="{k}">{v}</a>' for k,v in tags.items())+'</nav></section>'
body+='<section class="plans" aria-label="Готовые маршруты"><details class="planbox"><summary><strong>Уже придумано за вас</strong><span>Готовые прогулки</span></summary>'+''.join(plan(*x) for x in plans)+'</details></section>'
body+='''<section id="catalog" tabindex="-1"><div class="catalog-head"><div class="kicker">03 / Карточки мест</div><h2 id="list-title">Места на побережье</h2><p id="origin">Время на месте — наша рекомендация. Дорога — ориентир, не прогноз пробок.</p></div><p id="count" class="sr" aria-live="polite"></p><div class="grid">'''+''.join(card(p) for p in places)+'''</div></section>
 <footer class="end"><strong>Береговой дневник</strong><p>Проверено по источникам 6 декабря 2026 г. Сайт не запрашивает геолокацию. Кнопка «Маршрут» передаёт Google Картам только пункт назначения; старт выбираете вы.</p><details><summary>Фотографии и карты</summary><p>Снимки и иллюстрация реки: Wikimedia Commons и Flickr. Изображения уменьшены, переведены в WebP и кадрируются на экране. Для каждого действуют указанные лицензии. Тематические рисунки — иллюстрации, не фотографии мест.</p><ul>'''+credititems+'''</ul><p>Расстояния и время: OSRM по данным <a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a>. Пешие оценки округлены, подъёмы и остановки меняют время. Источники по местам — в карточках.</p></details><a href="#top">В начало ↑</a></footer></main></body></html>'''
(root/'index.html').write_text(head+body)
