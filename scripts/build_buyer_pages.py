#!/usr/bin/env python3
"""Build small, readable buyer pages around the existing EVERSENSE catalog.

Run from any directory. Product facts come from extract_products.py, editorial
content from content/buyer-guides.json. No third-party build dependencies.
"""
from pathlib import Path
from html import escape
import json
import posixpath
import sys
from explore_product import render_layers
from explore_interiors import render_interiors
from explore_guides import render_designs, render_sample, render_situations, render_next
from installation_guides import render_installation_guide
from laminate_classes import render_laminate_classes
from history import write_history_page

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / 'assets/products-data.json').read_text())
PRODUCTS = DATA if isinstance(DATA, list) else DATA['products']
PRODUCTS.sort(key=lambda p: (['nature','luxury','minimal'].index(p['collectionID']), int(p['sku'][2:])))
GUIDES = json.loads((ROOT / 'content/buyer-guides.json').read_text())
INSTALLATION_GUIDES = json.loads((ROOT / 'content/installation-guides.json').read_text())
VERSION = '20261112favoriteportrait'
CATALOG_VERSION = '20261124carddetails'
HEART_ICON = '<svg class="ev-heart-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M20.8 4.6c-2.1-2.1-5.5-2.1-7.6 0L12 5.8l-1.2-1.2c-2.1-2.1-5.5-2.1-7.6 0s-2.1 5.5 0 7.6L12 21l8.8-8.8c2.1-2.1 2.1-5.5 0-7.6Z"/></svg>'
COLLECTIONS = [
    ('nature', 'Природная эстетика', 'Спокойные древесные оттенки и выразительные рисунки дуба.'),
    ('luxury', 'Тихая роскошь', 'Натуральные и глубокие тона для интерьера с характером.'),
    ('minimal', 'Новый минимализм', 'Светлое дерево, бежевые и серые тона, рисунок мрамора.'),
]
COLLECTION_PATHS = {c: next(p['canonicalPath'].rsplit('/', 2)[0] + '/' for p in PRODUCTS if p['collectionID'] == c) for c, _, _ in COLLECTIONS}

def e(value):
    return escape(str(value), quote=True)

def href(target, page):
    if target.startswith(('https://', 'http://', 'tel:', 'mailto:', '#')):
        return target
    target = target.lstrip('/')
    result = posixpath.relpath(target or '.', posixpath.dirname(page) or '.')
    if target.endswith('/') and not result.endswith('/'):
        result += '/'
    return result

def link(label, target, page, cls='', extra=''):
    return f'<a href="{e(href(target, page))}"' + (f' class="{e(cls)}"' if cls else '') + (f' {extra}' if extra else '') + f'>{label}</a>'

def footer(page):
    groups = [
        ('Выбрать и купить', [('Все декоры', 'catalog-ru/'), ('Помощь с выбором', 'choose.html'), ('Интерьеры', 'projects.html'), ('Где купить', 'where-to-buy.html'), ('Контакты', 'contacts.html')]),
        ('Полезно знать', [('О продукте', 'about.html'), ('Укладка и тёплый пол', 'installation.html'), ('Уход', 'care.html'), ('Гарантия', 'warranty.html'), ('Ответы на вопросы', 'faq.html'), ('Документы', 'downloads.html')]),
    ]
    return '<footer class="ev-footer"><div class="ev-wrap"><div>' + link('<img class="ev-footer-logo" src="'+e(href('assets/original-tilda/44ef8387add2-Frame_784.svg',page))+'" alt="EVERSENSE" width="220" height="80">', 'index.html', page, 'ev-footer-brand') + '<p>Напольные покрытия на древесной основе.</p><p>Представитель в Беларуси — ООО «Флорсток».<br>УНП 192608003<br>220062, г. Минск, пр. Победителей, д. 129, пом. 358</p><p><a href="tel:+375296713971">+375 29 671-39-71</a></p></div>' + ''.join('<div><h2>'+title+'</h2><nav aria-label="'+title+'">'+''.join(link(label, url, page) for label, url in items)+'</nav></div>' for title, items in groups) + '<div class="ev-footer-bottom"><span>© EVERSENSE · Беларусь</span>'+link('Все страницы', 'sitemap.html', page)+link('Конфиденциальность', 'privacy.html', page)+'</div></div></footer>'

def write_page(page, title, lead, body, page_type='', collection='', hero_actions='', structured=None):
    canonical = 'https://eversense.by/' + (page[:-10] if page.endswith('index.html') else page)
    schema = structured or {'@context':'https://schema.org','@type':'WebPage','name':title,'description':lead or title,'url':canonical,'inLanguage':'ru'}
    version = CATALOG_VERSION if page_type in ('catalog', 'favorites') else VERSION
    buyer_version = '20261127buttons' if page_type == 'calculator' else version
    core_version = '20261127estimate' if page_type == 'calculator' else VERSION
    extras = []
    if page_type in ('product', 'choose', 'faq', 'installation', 'care', 'warranty', 'downloads'):
        extras.append('explore-guides.css')
    if page_type == 'installation':
        extras.append('installation-guides.css')
    if page_type == 'classes':
        extras.extend(['installation-guides.css', 'laminate-classes.css'])
    if page_type == 'product':
        extras.extend(['explore-product.css', 'explore-product.js'])
    if page_type == 'projects':
        extras.extend(['explore-interiors.css', 'explore-interiors.js'])
    if page_type == 'calculator':
        extras.append('installation-costs.js')
    if page_type == 'contacts':
        extras.extend(['contact/form.css', 'contact/form.js'])
    extra_version = '20261127postcard' if page_type == 'contacts' else VERSION
    if page == 'installation-underlay.html':
        extra_version = '20261127literal'
    elif page == 'installation-glue.html':
        extra_version = '20261203glue'
    extra_assets = '\n'.join(f'<link rel="stylesheet" href="{href("assets/"+file,page)}?v={extra_version}">' if file.endswith('.css') else f'<script src="{href("assets/"+file,page)}?v={extra_version}" defer></script>' for file in extras)
    is_installation_hub = page == 'installation.html'
    if is_installation_hub:
        extra_assets += f'\n<link rel="stylesheet" href="{href("assets/installation-hub.css", page)}?v=20261128hub1">'
    if is_installation_hub or page == 'installation-glue.html':
        font_links = f'<link href="{href("assets/vendor/fonts/manrope.css", page)}" rel="stylesheet">'
    else:
        font_links = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
                      '<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700&amp;display=swap" rel="stylesheet">')
    breadcrumb = link('Главная', 'index.html', page) + '<span aria-hidden="true">/</span>'
    if page_type == 'installation' and page != 'installation.html':
        breadcrumb += link('Укладка', 'installation.html', page) + '<span aria-hidden="true">/</span>'
    breadcrumb += '<span>' + e(title) + '</span>'
    noscript_note = ('Для расчёта включите JavaScript. <a href="catalog-ru/">Перейти в каталог</a>' if page_type == 'calculator' else
                     'Для расчёта, фильтров и избранного включите JavaScript. Страницы декоров и полезные материалы доступны по обычным ссылкам.')
    lead_html = f'<p class="ev-lead">{e(lead)}</p>' if lead else ''
    hero = '' if is_installation_hub else f'<section class="ev-hero"><div class="ev-wrap"><nav class="ev-breadcrumb" aria-label="Хлебные крошки">{breadcrumb}</nav><h1>{e(title)}</h1>{lead_html}{hero_actions}</div></section>'
    html = f'''<!doctype html>
<html lang="ru" data-buyer-static="true"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#343333"><meta name="robots" content="noindex,nofollow">
<title>{e(title)} — EVERSENSE Беларусь</title><meta name="description" content="{e(lead or title)}">
<link rel="canonical" href="{canonical}"><meta property="og:type" content="website"><meta property="og:locale" content="ru_RU"><meta property="og:title" content="{e(title)} — EVERSENSE"><meta property="og:description" content="{e(lead or title)}"><meta property="og:url" content="{canonical}">
{font_links}
<link rel="stylesheet" href="{href('assets/buyer.css',page)}?v={buyer_version}" data-ev-buyer-css>
{extra_assets}
<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False).replace('<',chr(92)+'u003c')}</script>
<script src="{href('assets/products-data.js',page)}?v={VERSION}" defer></script>
<script src="{href('assets/buyer-core.js',page)}?v={core_version}" defer></script>
<script src="{href('assets/prices.js',page)}?v={version}" defer></script>
<script src="{href('assets/buyer.js',page)}?v={buyer_version}" defer></script>
</head><body class="ev-buyer" data-buyer-page="{e(page_type)}" data-collection="{e(collection)}">
<a href="#main" class="ev-skip-link">Перейти к содержанию</a>
<main id="main">{hero}
{body}</main>{footer(page)}
<noscript><div class="ev-wrap ev-note">{noscript_note}</div></noscript>
</body></html>'''
    path = ROOT / page
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html + '\n')

def catalog_card(product, page, show_collection):
    sku = e(product['sku'])
    name = e(product['name'])
    url = e(href(product['canonicalPath'], page))
    photo = e(href(product['productImage'], page))
    interior = e(href(product['interiorImage'], page))
    collection = f'<span>{e(product["collectionName"])}</span>' if show_collection else ''
    size = f'{product["lengthMM"]} × {product["widthMM"]} × {product["thicknessMM"]} мм'
    return f'''<article class="ev-card" data-product="{sku}">
  <a class="ev-card-image" href="{url}">
    <img src="{photo}" alt="{name}" width="640" height="500" loading="lazy">
    <img class="ev-card-interior" src="{interior}" alt="" width="640" height="500" loading="lazy">
  </a>
  <span class="ev-sku">{sku}</span>
  <h2 class="ev-card-title"><a href="{url}">{name}</a></h2>
  <div class="ev-card-details">
    <p class="ev-card-meta">{collection}<span class="ev-card-size">{size}</span></p>
    <button type="button" class="ev-card-favorite" data-ev-favorite="{sku}" aria-pressed="false" aria-label="Избранное: {name}">{HEART_ICON}</button>
  </div>
  <div class="ev-price-box" data-buyer-price="{sku}"><span class="ev-price-pending">Цена уточняется</span></div>
</article>'''

def field(label, name, options, value=''):
    return '<div class="ev-field"><label for="ev-'+name+'">'+label+'</label><select id="ev-'+name+'" name="'+name+'">'+''.join('<option value="'+e(v)+'"'+(' selected' if v==value else '')+'>'+e(t)+'</option>' for v,t in options)+'</select></div>'

TONE = [('', 'Все оттенки'), ('light', 'Светлые'), ('natural', 'Натуральные'), ('gray', 'Серые'), ('brown', 'Коричневые'), ('beige', 'Бежевые')]
DESIGN = [('', 'Все группы'), ('wood', 'Дубовые декоры'), ('stone', 'Мрамор'), ('plain', 'Песок и серый')]

def catalogs():
    for collection, title, lead, page in [('', 'Каталог декоров', '30 декоров. Найдите свой оттенок и сохраните понравившиеся варианты.', 'catalog-ru/index.html')] + [(c,t,d,COLLECTION_PATHS[c].lstrip('/')+'index.html') for c,t,d in COLLECTIONS]:
        items = [p for p in PRODUCTS if not collection or p['collectionID']==collection]
        nav = '<nav class="ev-inline-nav" aria-label="Коллекции">'+link('Все декоры', 'catalog-ru/', page, extra='aria-current="page"' if not collection else '')+''.join(link(t, COLLECTION_PATHS[c], page, extra='aria-current="page"' if c==collection else '') for c,t,_ in COLLECTIONS)+'</nav>'
        design_options = [(v,t) for v,t in DESIGN if not v or any(p['tags']['design']==v for p in items)]
        cards = '\n'.join(catalog_card(p, page, show_collection=not collection) for p in items)
        body = f'''<section class="ev-section"><div class="ev-wrap">
{nav}
<form id="ev-catalog-filters" role="search">
  <div class="ev-field"><label for="ev-q">Поиск по названию или артикулу</label><input id="ev-q" name="q" type="search" placeholder="Например, EL1052 или дуб" autocomplete="off"></div>
  {field('Оттенок', 'tone', TONE)}
  {field('Группа декоров', 'design', design_options)}
  <button type="button" class="ev-text-link" data-reset-filters hidden>Сбросить фильтры</button>
</form>
<p class="ev-sr-only" id="ev-catalog-status" role="status"></p>
<div class="ev-grid" id="ev-catalog-results">
{cards}
  <div class="ev-empty" id="ev-catalog-empty" hidden><h2>Таких декоров не найдено</h2><p>Попробуйте другой запрос или сбросьте фильтры.</p></div>
</div></div></section>
<section class="ev-section"><div class="ev-wrap"><p class="ev-note">Оттенок на экране зависит от освещения и настроек устройства. Перед покупкой посмотрите реальный образец. Наличие нужного количества уточняйте у продавца.</p>{link('Помочь с выбором', 'choose.html', page, 'ev-button')}</div></section>'''
        write_page(page, title, lead, body, 'catalog', collection)

def finder(page):
    return '<section class="ev-section" id="finder"><div class="ev-wrap"><span class="ev-eyebrow">02 · От впечатления к вариантам</span><h2>Сузим круг выбора</h2><p class="ev-lead">Оттенок и рисунок определят подборку. Комната подскажет, на что обратить внимание в эксплуатации.</p><form id="ev-finder"><div class="ev-filter-row">'+field('Комната','room',[('living','Гостиная'),('bedroom','Спальня'),('kitchen','Кухня'),('hall','Прихожая')])+field('Оттенок','tone',TONE)+field('Группа декоров','design',DESIGN)+'</div><button class="ev-button ev-button--primary" type="submit">Показать декоры</button></form><div id="ev-finder-results" class="ev-section" tabindex="-1" hidden></div></div></section>'

def guides():
    for key, page in [('product','about.html'),('choose','choose.html'),('faq','faq.html'),('care','care.html'),('warranty','warranty.html'),('downloads','downloads.html')]:
        g = GUIDES[key]
        sections = [s for s in g['sections'] if key != 'choose' or s['id'] not in COLLECTION_PATHS]
        toc = '<aside class="ev-toc"><strong>На этой странице</strong><ul>'+''.join('<li>'+link(e(s['title']),'#'+s['id'],page)+'</li>' for s in sections)+'</ul></aside>'
        prose = ''
        for s in sections:
            prose += '<section id="'+s['id']+'"><h2>'+e(s['title'])+'</h2>'
            if key == 'product' and s['id'] == 'layers':
                prose += render_layers(page, href)
            else:
                prose += ''.join('<p>'+e(t)+'</p>' for t in s.get('body',[]))
            if key == 'choose' and s['id'] == 'collections':
                for collection, title, description in COLLECTIONS:
                    prose += '<div class="ev-collection-glance" id="'+collection+'"><h3>'+e(title)+'</h3><p>'+e(description)+'</p>'+link('Рассмотреть коллекцию',COLLECTION_PATHS[collection],page,'ev-text-link')+'</div>'
            if key == 'choose' and s['id'] == 'sample':
                prose += render_sample()
            if s.get('bullets'):
                prose += '<ul>'+''.join('<li>'+e(t)+'</li>' for t in s['bullets'])+'</ul>'
            for f in s.get('faqs',[]):
                target = None
                q = f['q'].lower()
                if 'упаковок' in q: target = ('Рассчитать упаковки', 'calculator.html')
                elif 'образец' in q: target = ('Найти магазин', 'where-to-buy.html')
                elif 'проблема' in q or 'сохранить' in q or 'коммерческ' in q: target = ('Гарантия и обращение', 'warranty.html')
                elif any(w in q for w in ['мыть','паровую','отциклевать','мебели','песка','животные']): target = ('Правила ухода', 'care.html')
                elif any(w in q for w in ['монтаж','подлож','зазор','кухню','расклад','ванной','кухни','тёплый']): target = ('Укладка и условия применения', 'installation.html')
                elif 'коллекц' in q or 'цвет' in q: target = ('Помощь с выбором', 'choose.html')
                else: target = ('Подробнее о продукте', 'about.html')
                prose += '<details><summary>'+e(f['q'])+'</summary><div><p>'+e(f['a'])+'</p>'+link(target[0],target[1],page,'ev-text-link')+'</div></details>'
            for l in s.get('links',[]):
                prose += link(e(l['label'])+' <span aria-hidden="true">↗</span>',l['url'],page,'ev-document', 'target="_blank" rel="noopener noreferrer"' if l['url'].startswith('https://') else '')
            if s['id'] in COLLECTION_PATHS:
                prose += link('Смотреть коллекцию',COLLECTION_PATHS[s['id']],page,'ev-text-link')
            prose += '</section>'
        extra = render_designs(page, PRODUCTS, href) + finder(page) if key=='choose' else ''
        if key=='product':
            p = next(p for p in PRODUCTS if p['sku']=='EL2151')
            extra = '<section class="ev-section"><div class="ev-wrap ev-article-visual"><img src="'+e(href(p['interiorImage'],page))+'" alt="'+e(p['name'])+' в интерьере" width="900" height="650"><div><span class="ev-eyebrow">Дуб · Мрамор · Бежевые и серые тона</span><h2>Три коллекции.<br>Ваш характер дома.</h2><p class="ev-lead">Выберите настроение, затем оцените материал вживую. Разница видна в рисунке, оттенке и формате.</p>'+link('Посмотреть все декоры','catalog-ru/',page,'ev-button')+'</div></div></section>'
        body = (extra if key=='choose' else render_situations(key,page,href))+'<section class="ev-section"><div class="ev-wrap ev-article-layout">'+toc+'<div class="ev-prose">'+prose+'</div></div></section>'+ (extra if key=='product' else '') + render_next(key,page,href)
        primary = {
            'product': ('Посмотреть конструкцию', '#layers'),
            'choose': ('Посмотреть рисунки', '#designs'),
            'installation': ('Открыть инструкцию PDF', 'https://drive.google.com/file/d/1dImDaWKPtefl-TOjxHiSL3zauqBfHdJH/view'),
            'care': ('Правила ежедневной уборки', '#daily-cleaning'),
            'warranty': ('Запросить условия гарантии', 'contacts.html'),
            'downloads': ('Инструкция по укладке PDF', 'https://drive.google.com/file/d/1dImDaWKPtefl-TOjxHiSL3zauqBfHdJH/view'),
        }.get(key, ('Каталог декоров', 'catalog-ru/'))
        secondary = ('Каталог декоров', 'catalog-ru/') if key in ('installation','care','warranty','downloads') else ('Где посмотреть образец','where-to-buy.html')
        write_page(page,g['title'],g['lead'],body,key,hero_actions='' if key=='choose' else '<div class="ev-actions">'+link(primary[0],primary[1],page,'ev-button ev-button--primary', 'target="_blank" rel="noopener noreferrer"' if primary[1].startswith('https://') else '')+link(secondary[0],secondary[1],page,'ev-button')+'</div>')

def laminate_classes_page():
    page = 'laminate-classes.html'
    guide = json.loads((ROOT / 'content/laminate-classes.json').read_text())
    body = render_laminate_classes(guide, page, href)
    write_page(page, guide['title'], guide['lead'], body, 'classes')

def water_resistance_page():
    page = 'water-resistance.html'
    guide = GUIDES['water-resistance']
    items = ''.join('<li>' + e(point) + '</li>' for point in guide['points'])
    body = ('<article class="ev-section"><div class="ev-wrap ev-prose"><h2>' + e(guide['heading']) +
            '</h2><ul>' + items + '</ul><div class="ev-actions">' +
            link('Правила ухода', 'care.html#water-and-spills', page, 'ev-text-link') +
            link('Инструкция по укладке', 'installation.html', page, 'ev-text-link') +
            '</div></div></article>')
    write_page(page, guide['title'], guide['lead'], body, 'water-resistance')

def installation_pages():
    for key, page in [('installation', 'installation.html'), ('underlay', 'installation-underlay.html'), ('glue', 'installation-glue.html'), ('methods', 'installation-methods.html')]:
        guide = INSTALLATION_GUIDES[key]
        literal = (ROOT / 'content' / f'{page}.in').read_text() if key in ('underlay', 'glue') else None
        body = render_installation_guide(guide, page, href, literal_html=literal)
        write_page(page, guide['title'], guide['lead'], body, 'installation')

def installation_estimate():
    def card(method, title, material, labor, layer):
        return f'''<article class="ev-install-card" data-install-method="{method}">
<header><h3 id="ev-install-{method}">{title}</h3>
<svg viewBox="0 0 110 52" width="76" height="42" aria-hidden="true" focusable="false">
<path d="M5 39h86l14-7v6l-14 7H5Z" fill="#b1aaa0"/><path d="M5 39l14-7h86l-14 7Z" fill="#e1d9cd"/>
{layer}
<path d="M5 19h86l14-7v7l-14 7H5Z" fill="#9a8061"/><path d="M5 19l14-8h86l-14 8Z" fill="#cfbca4" stroke="#ad987d" stroke-width=".8"/>
<path d="m24 15 45 .2m-29-1.8h40" stroke="#b7a184" fill="none"/></svg></header>
<table aria-labelledby="ev-install-{method}"><tbody>
<tr><th scope="row"><span class="ev-install-kind">Материал для примера</span>{material}</th><td class="ev-install-cost" data-install-value="material"></td></tr>
<tr><td colspan="2" class="ev-install-details"><p data-install-value="package"></p><p data-install-value="quantity"></p></td></tr>
<tr class="ev-install-labor"><th scope="row"><span class="ev-install-kind">Примерная стоимость работ</span>{labor}</th><td class="ev-install-cost" data-install-value="work"></td></tr>
<tr><td colspan="2" class="ev-install-details"><p data-install-value="rate"></p></td></tr>
</tbody><tfoot><tr><th scope="row">Итого за укладку</th><td class="ev-install-cost" data-install-value="total"></td></tr></tfoot></table></article>'''

    glue = card('glue', 'Укладка на клей', 'Kesto Flex Silan', 'Приклеивание ламината',
                '<path d="m6 34 4-4 4 4 4-4 4 4 4-4 4 4 4-4 4 4 4-4 4 4 4-4 4 4 4-4 4 4 4-4 4 4 4-4 4 4 4-4 4 4 4-4" stroke="#947a59" stroke-width="2.6" fill="none"/>')
    underlay = card('underlay', 'Укладка на подложку', 'Bonkeel Smart Aquastop', 'Плавающая укладка',
                    '<path d="M6 30h85l12-6v5l-12 6H6Z" fill="#8c8b72"/><path d="M6 30h85l12-6M91 30v5" fill="none" stroke="#d3d3ba"/>')
    return f'''<section id="ev-install-estimate" class="ev-install-estimate" aria-labelledby="ev-install-heading" hidden>
<div class="ev-install-heading-row"><h2 id="ev-install-heading">Сколько стоит укладка</h2>
<a class="ev-text-link ev-install-compare" href="installation-methods.html">Сравнить укладку на клей и на подложку <span aria-hidden="true">→</span></a></div>
<div class="ev-install-summary"><img data-install-swatch alt="" width="60" height="54">
<div><strong data-install-name></strong><small data-install-sku></small></div>
<div class="ev-install-area"><strong data-install-area></strong><small>Чистая площадь</small></div></div>
<div class="ev-install-options">{glue}{underlay}</div>
<p class="ev-install-footnote">Выше указаны рекомендуемые материалы и стоимость работ для ориентира. Точную стоимость дополнительных материалов уточняйте в точке продаж. <span data-install-cached hidden>Цены по последнему доступному расчёту.</span></p>
<section class="ev-order-summary" aria-labelledby="ev-order-heading">
<div><h3 id="ev-order-heading">Итого за покрытие и укладку</h3>
<p>Покрытие по расчёту — <span data-order-packs></span> · <span data-order-floor></span><br>В каждый итог включены материал для укладки и работа.</p></div>
<dl><div><dt>С укладкой на клей</dt><dd data-order-total="glue"></dd></div>
<div><dt>С плавающей укладкой на подложку</dt><dd data-order-total="underlay"></dd></div></dl></section>
<div class="ev-calc-end-actions ev-actions">
<button type="button" class="ev-button" data-share-calculation>Скопировать ссылку на расчёт</button>
<button type="button" class="ev-button" data-print>Распечатать расчёт</button>
<a class="ev-button" href="where-to-buy.html">Где купить</a>
</div></section>'''

def tools_pages():
    page = 'calculator.html'
    body = '''<section class="ev-section"><div class="ev-wrap ev-calculator">
<header class="ev-calc-print-head"><img src="assets/original-tilda/44ef8387add2-Frame_784.svg" alt="EVERSENSE" width="126" height="46"><div><strong>Расчёт покупки</strong><small>Дата печати — <time id="ev-calc-print-time"></time> (Минск)</small></div></header>
<section id="ev-calc-empty" hidden><h2>Какой декор рассчитать?</h2><p>Откройте карточку нужного декора и нажмите «Рассчитать».</p><a class="ev-button ev-button--primary" href="catalog-ru/">Выбрать декор в каталоге</a></section>
<form id="ev-calc-form" novalidate hidden><input type="hidden" name="sku"><div id="ev-calc-product"></div>
<a class="ev-calc-print-guide" href="https://eversense.by/installation-methods.html"><span>Сравнить укладку<br>на клей и на подложку</span><img src="assets/installation/methods-qr.svg" width="96" height="96" alt=""></a>
<div class="ev-calc-inputs"><h2 class="ev-calc-fields-title">Параметры расчёта</h2><div class="ev-filter-row">
<div class="ev-field"><label for="ev-area">Площадь помещений, м²</label><input type="text" inputmode="decimal" id="ev-area" name="area" placeholder="Например, 20,5" required autocomplete="off" aria-describedby="ev-area-hint"><small id="ev-area-hint">Укажите «чистую» площадь в м² как есть из плана объекта.</small></div>
<div class="ev-field"><label for="ev-reserve">Запас на подрезку, %</label><input type="text" inputmode="decimal" id="ev-reserve" name="reserve" value="5" required aria-describedby="ev-reserve-hint"><small id="ev-reserve-hint">При палубной укладке стандартная прирезка — 5%. Если укладка диагональная, прирезка может составить 8–10%.</small></div>
</div><button type="submit" class="ev-button ev-button--primary">Рассчитать</button></div></form>
<section id="ev-calc-result" class="ev-result" aria-live="polite" tabindex="-1" hidden></section>
''' + installation_estimate() + '</div></section>'
    write_page(page,'Рассчитать покупку','Рассчитайте количество упаковок, стоимость покрытия и укладки.',body,'calculator')
    page='favorites.html'
    body='<section class="ev-section"><div class="ev-wrap"><div class="ev-favorites-bar"><p>В подборке: <b id="ev-favorite-total">0</b></p><div class="ev-actions"><button type="button" class="ev-button" data-share-selection disabled>Скопировать ссылку</button><button type="button" class="ev-text-link" data-print>Распечатать</button></div></div><div id="ev-shared-note" class="ev-note" hidden><p>Вы открыли подборку по ссылке. Её можно сохранить в своём избранном.</p><button type="button" class="ev-button" data-save-shared>Добавить в моё избранное</button></div><div id="ev-favorites"><p>Отметьте понравившиеся декоры в каталоге.</p>'+link('Открыть каталог','catalog-ru/',page,'ev-button')+'</div><p class="ev-note">Избранное хранится в этом браузере. Чтобы открыть подборку на другом устройстве или показать продавцу, скопируйте ссылку.</p></div></section>'
    cards = '\n'.join(catalog_card(p, page, show_collection=True) for p in PRODUCTS)
    body += f'<template id="ev-favorite-cards">{cards}</template>'
    write_page(page,'Ваши избранные декоры','Сохраните понравившиеся декоры и покажите подборку в магазине.',body,'favorites',hero_actions='')

def contacts_page():
    lead = 'Для покупки напольного покрытия обращайтесь к одному из наших сертифицированных партнёров.'
    buyer_actions = """
<p class="ev-contact-prep">Продавец ответит на ваши вопросы, проверит наличие и посчитает, сколько упаковок вам понадобится. Если нужно, пришлёт фото реальных образцов.</p>
<div id="ev-contact-selection" class="ev-note" hidden></div>
<div class="ev-actions"><a class="ev-button ev-store-button" href="where-to-buy.html">Где купить</a></div>"""
    body = """
<section class="ev-section" aria-labelledby="cooperation">
  <div class="ev-wrap">
    <div class="ev-contact-layout">
      <div class="ev-contact-intro">
        <h2 id="cooperation">Сотрудничество</h2>
        <p>Для связи по вопросам сотрудничества заполните форму или позвоните по телефону <a class="ev-contact-phone" href="tel:+375296713971">+375 29 671-39-71</a>.</p>
      </div>
      <form id="cooperation-form" class="ev-contact-form" method="post" action="assets/contact/submit.php" aria-labelledby="cooperation">
        <div class="ev-postcard-address">
          <div class="ev-postcard-recipient">
            <span class="ev-postcard-to">Кому</span>
            <p class="ev-postcard-name">ООО «Флорсток»</p>
            <p class="ev-postcard-city">Минск, Беларусь</p>
          </div>
          <div class="ev-postcard-postage" aria-hidden="true">
            <div class="ev-postcard-stamp">
              <img class="ev-postcard-photo" src="assets/contact/postcard-forest.webp" width="288" height="342" alt="">
              <img class="ev-postcard-logo" src="assets/original-tilda/44ef8387add2-Frame_784.svg" width="110" height="40" alt="">
            </div>
            <span class="ev-postcard-postmark"></span>
          </div>
        </div>
        <label class="ev-field ev-postcard-writing"><span>Сообщение</span>
          <textarea name="message" rows="5" maxlength="3000" placeholder="Расскажите о вашем предложении" required></textarea>
        </label>
        <div class="ev-contact-fields">
          <label class="ev-field"><span>Имя или компания</span><input name="name" autocomplete="name" maxlength="120" required></label>
          <label class="ev-field"><span>Почта или телефон</span><input type="text" name="contact" maxlength="254" autocapitalize="none" spellcheck="false" required></label>
        </div>
        <div hidden aria-hidden="true"><label>Ваш сайт<input name="website" tabindex="-1" autocomplete="off"></label></div>
        <div class="ev-postcard-actions">
          <button class="ev-button ev-contact-submit" type="submit">Отправить сообщение<span class="ev-postcard-arrow" aria-hidden="true">→</span></button>
          <p class="ev-contact-status" role="status" aria-live="polite" aria-atomic="true"></p>
          <p class="ev-contact-confirmation" id="cooperation-sent" tabindex="-1">Спасибо! Сообщение отправлено.</p>
        </div>
      </form>
    </div>
    <section class="ev-contact-company" aria-labelledby="company-details">
      <h2 id="company-details">Реквизиты</h2>
      <p><strong>ООО «Флорсток»</strong><br>Представитель торговой марки EVERSENSE в Беларуси.<br>УНП 192608003</p>
      <p>Юридический адрес — 220062, Республика Беларусь, г. Минск, пр. Победителей, д. 129, пом. 358.</p>
    </section>
  </div>
</section>"""
    write_page('contacts.html', 'Контакты в Беларуси', lead, body, 'contacts', hero_actions=buyer_actions)


def other_pages():
    contacts_page()
    page='projects.html'
    body=render_interiors(page, PRODUCTS, href)
    write_page(page,'Одна комната — разный характер','Три комнаты. Шесть декоров. Посмотрите, как пол меняет интерьер.',body,'projects')
    page='privacy.html'
    body='<section class="ev-section"><div class="ev-wrap ev-prose"><section><h2>Избранное</h2><p>Выбранные артикулы сохраняются локально в вашем браузере. Для избранного не нужны имя, телефон или регистрация. Удалить выбор можно кнопками в каталоге или очисткой данных сайта в настройках браузера.</p></section><section><h2>Ссылки на подборки</h2><p>При использовании «Скопировать ссылку» артикулы включаются в адрес страницы. Для расчёта в ссылке также сохраняются площадь и запас. Подборка станет доступна тому, кому вы отправите эту ссылку.</p></section><section><h2>Внешние сервисы</h2><p>Сайт загружает цены из публичной таблицы Google, шрифты и материалы производителя. При открытии сторонних сервисов и документов действуют их собственные условия обработки данных.</p></section><section><h2>Контакт по вопросам сайта</h2><p>ООО «Флорсток», УНП 192608003. Телефон: <a href="tel:+375296713971">+375 29 671-39-71</a>.</p></section></div></section>'
    write_page(page,'Конфиденциальность','Как работают сохранение выбора и ссылки на подборки.',body,'privacy')
    page='installers.html'
    body = '<section class="ev-section"><div class="ev-wrap ev-prose"><section><h2>До согласования стоимости</h2><p>Покажите мастеру план помещения, выбранный артикул и инструкцию EVERSENSE. Обсудите направление рядов, переходы между комнатами, трубы, дверные проёмы и встроенную мебель. Договоритесь, кто заказывает покрытие и расходные материалы.</p><ul><li>Какие измерения основания нужны: ровность, влажность и готовность подогрева.</li><li>Нужно ли снимать старое покрытие и выравнивать основание.</li><li>Какая подложка и пароизоляция предусмотрены для вашей конструкции.</li><li>Какие работы, профили, плинтусы и вывоз мусора включены в смету.</li></ul></section><section><h2>Перед началом укладки</h2><p>Сверьте количество упаковок с раскладкой и согласованным запасом. Вместе проверьте маркировку и состояние панелей. Попросите зафиксировать результаты измерений основания и уточните, где будут компенсационные зазоры и переходные профили.</p><div class="ev-actions">'+link('Этапы укладки','installation.html',page,'ev-button ev-button--primary')+link('Документы для мастера','downloads.html',page,'ev-button')+'</div></section><section><h2>При приёмке работы</h2><p>Осмотрите поверхность, соединения панелей, примыкания и дверные проёмы при хорошем освещении. Проверьте открывание дверей. Обсудите уход и защиту под мебелью, сохраните оставшиеся целые панели.</p><p>Попросите передать акт работ, сведения о подложке и результаты проверки основания. Этикетки упаковок и документы о покупке храните вместе: они помогут при последующем обращении по покрытию.</p>'+link('Как ухаживать за готовым полом','care.html',page,'ev-text-link')+'</section></div></section>'
    write_page(page,'Подготовка к работе с мастером','Короткий список для обсуждения сметы, подготовки основания и приёмки готового пола.',body,'installers')
    page='sitemap.html'
    nav=[('Главная','index.html'),('Каталог','catalog-ru/'),('Как выбрать','choose.html'),('О продукте','about.html'),('Наша история','history.html'),('Классы ламината и испытания','laminate-classes.html'),('Интерьеры','projects.html'),('Избранное','favorites.html'),('Укладка','installation.html'),('Укладка на подложку','installation-underlay.html'),('Укладка на клей','installation-glue.html'),('Способы укладки: плюсы и минусы','installation-methods.html'),('Уход','care.html'),('Влагостойкость','water-resistance.html'),('Гарантия','warranty.html'),('Вопросы и ответы','faq.html'),('Документы','downloads.html'),('Где купить','where-to-buy.html'),('Контакты','contacts.html'),('Подготовка к работе с мастером','installers.html'),('Конфиденциальность','privacy.html')]
    body='<section class="ev-section"><div class="ev-wrap"><div class="ev-link-grid">'+''.join(link('<h2>'+t+'</h2><span aria-hidden="true">↗</span>',u,page,'ev-link-card') for t,u in nav)+'</div><h2>Все декоры</h2><div class="ev-link-grid">'+''.join(link(p['sku']+' · '+e(p['name']),p['canonicalPath'],page,'ev-text-link') for p in PRODUCTS)+'</div></div></section>'
    write_page(page,'Все страницы','Разделы сайта и все декоры EVERSENSE.',body,'sitemap')

def redirect(page, target):
    url=href(target,page)
    (ROOT/page).write_text('<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>EVERSENSE — каталог</title><link rel="canonical" href="https://eversense.by/'+target.lstrip('/')+'"><meta http-equiv="refresh" content="0;url='+e(url)+'"></head><body><p>'+link('Перейти к декору или коллекции EVERSENSE',target,page)+'</p><script>location.replace('+json.dumps(url)+'+location.search+location.hash)</script></body></html>\n')

def aliases():
    redirect('compare.html','favorites.html')
    redirect('catalog.html','catalog-ru/')
    for old,c in [('nature-aesthetic.html','nature'),('quiet-luxury.html','luxury'),('new-minimalism.html','minimal')]:
        redirect(old,COLLECTION_PATHS[c])
    for p in PRODUCTS:
        redirect('products/'+p['sku']+'.html',p['canonicalPath'])

if __name__ == '__main__':
    if '--history-only' in sys.argv:
        write_history_page(ROOT, footer('history.html'))
        print('Built the EVERSENSE brand and production story.')
    elif '--classes-only' in sys.argv:
        laminate_classes_page()
        print('Built laminate classes and strength testing article.')
    elif '--installation-only' in sys.argv:
        installation_pages()
        print('Built installation hub, two instructions and comparison article.')
    else:
        catalogs();guides();installation_pages();laminate_classes_page();water_resistance_page();tools_pages();other_pages();aliases()
        write_history_page(ROOT, footer('history.html'))
        print('Built 4 catalogs, 7 buyer guides, 4 installation pages, 2 buyer tools, 5 support pages and 34 legacy redirects.')
