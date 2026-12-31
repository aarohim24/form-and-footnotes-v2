"""Build every journal route as a standalone, accessible HTML document."""
from html import escape
from pathlib import Path
import json
from content import *

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = 'https://aarohim24.github.io/form-and-footnotes-v2/'
IMAGES = json.loads((ROOT / 'src/images.json').read_text())
SEARCH = []


def esc(value):
    return escape(str(value), quote=True)


def path_prefix(route):
    return '../' * len(Path(route).parts) or './'


def link(route, target, text, classes='text-link'):
    return f'<a class="{classes}" href="{path_prefix(route)}{target}">{esc(text)}</a>'


def img(route, code, alt, *, eager=False, classes='', sizes='(max-width: 650px) 100vw, (max-width: 1000px) 50vw, 33vw'):
    variants = sorted(IMAGES[code], key=lambda item: item['size'])
    widths = {variant['width']: variant for variant in variants}
    srcset = ', '.join(f"{path_prefix(route)}assets/images/{item['file']} {width}w" for width, item in sorted(widths.items()))
    fallback = variants[1]
    loading = 'eager' if eager else 'lazy'
    priority = ' fetchpriority="high"' if eager else ''
    return (f'<img class="{classes}" src="{path_prefix(route)}assets/images/{fallback["file"]}" srcset="{srcset}" '
            f'sizes="{sizes}" width="{fallback["width"]}" height="{fallback["height"]}" '
            f'alt="{esc(alt)}" loading="{loading}" decoding="async"{priority}>')


def figure(route, code, alt, caption='', *, classes='', eager=False, sizes='(max-width: 650px) 100vw, 50vw'):
    cap = f'<figcaption>{esc(caption)}</figcaption>' if caption else ''
    return f'<figure class="{classes}">{img(route, code, alt, eager=eager, sizes=sizes)}{cap}</figure>'


def title_block(label, title, description='', extra=''):
    return f'<header class="page-intro"><div><p class="eyebrow">{esc(label)}</p><h1>{title}</h1></div><div class="intro-aside"><p>{esc(description)}</p>{extra}</div></header>'


def section(title, subtitle='', action=''):
    return f'<div class="section-title"><div><h2>{title}</h2>{f"<p>{esc(subtitle)}</p>" if subtitle else ""}</div>{action}</div>'


def header(route):
    prefix = path_prefix(route)
    active = 'fragments/' if route.startswith('fragments-1/') else 'writing/' if route == 'blank/' else route
    current = ' aria-current="page"'
    nav = ''.join(f'<a href="{prefix}{target}"{current if target == active else ""}>{name}</a>' for name, target in NAV)
    return f'''<header class="site-header"><div class="shell masthead">
  <a class="brand" href="{prefix}" aria-label="Form and Footnotes home">form <em>&amp;</em> footnotes<span>.</span></a>
  <p class="masthead-caption">An independent digital journal<br>of form, place &amp; observation.</p>
  <div class="header-actions"><button type="button" class="icon-button search-toggle" aria-label="Search journal"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 4.5 4.5"/></svg><span>Search</span></button>
  <button class="menu-toggle icon-button" type="button" aria-expanded="false" aria-controls="site-nav"><span>Menu</span><span aria-hidden="true" class="menu-lines">☰</span></button></div>
</div><div class="nav-band"><nav class="shell site-nav" id="site-nav" aria-label="Main navigation">{nav}</nav></div></header>'''


def footer(route):
    prefix = path_prefix(route)
    return f'''<footer class="site-footer"><div class="shell footer-inner"><div><p class="eyebrow">The last page, for now</p><a class="brand footer-brand" href="{prefix}">form <em>&amp;</em> footnotes<span>.</span></a><p>Independent digital journal and creative publication.</p></div><div class="footer-links"><div><a href="{prefix}about/">About the journal</a><a href="{prefix}club/">Join the club</a><a href="{prefix}archive/#submit">Submit a photograph</a></div><div><a href="mailto:{EMAIL}">{EMAIL}</a><a href="{prefix}contact/">Get in touch</a><a href="#top">Back to top ↑</a></div></div></div><div class="shell footer-bottom"><span>© 2026 form and footnotes. All rights reserved.</span><span>Read slowly, with tea.</span></div></footer>'''


def page(route, name, description, contents, *, article=False):
    prefix = path_prefix(route)
    title = 'Form & Footnotes — An independent digital journal' if not route else f'{name} | Form & Footnotes'
    url = PUBLIC + route
    top_image = PUBLIC + 'assets/images/0f6f20d594-960.webp'
    path = ROOT / route / 'index.html'
    path.parent.mkdir(parents=True, exist_ok=True)
    document = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(description)}"><meta name="theme-color" content="#f7f3eb">
<link rel="canonical" href="{url}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{top_image}"><meta property="og:type" content="{'article' if article else 'website'}">
<link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml"><link rel="preload" href="{prefix}assets/fonts/instrument-serif-1.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="{prefix}assets/fonts/dm-sans-0.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{prefix}assets/site.css"><script src="{prefix}assets/search-index.js" defer></script><script src="{prefix}assets/site.js" defer></script></head>
<body id="top" data-root="{prefix}"><a href="#main" class="skip-link">Skip to content</a>{header(route)}
<main id="main" class="shell" {'data-reading-progress' if article else ''}>{contents}</main>{footer(route)}
<dialog class="search-dialog" id="search-dialog" aria-labelledby="search-title"><div class="dialog-heading"><h2 id="search-title">Search the journal</h2><button type="button" class="close-button" data-close-dialog aria-label="Close search">×</button></div><label class="visually-hidden" for="search-query">Search writing, fragments, images and pages</label><input id="search-query" type="search" placeholder="Try ‘light’ or ‘architecture’" autocomplete="off"><p class="search-status" role="status" aria-live="polite"></p><ul id="search-results" class="search-results"></ul></dialog>
</body></html>'''
    path.write_text(document, encoding='utf-8')
    SEARCH.append({'title': name, 'description': description, 'route': route, 'type': 'Article' if article else 'Page'})


def add_search(title, description, route, category):
    SEARCH.append({'title': title, 'description': description, 'route': route, 'type': category})


def home():
    r = ''
    writing = ''.join(f'<article class="image-card">{figure(r, code, alt)}<p class="meta">{esc(date)}</p><h3>{esc(name)}</h3></article>' for date, name, code, alt in HOME_WRITING)
    objects = ''.join(f'<article class="image-card">{figure(r, code, name)}<h3>{esc(name)}</h3><p>{esc(desc)}</p></article>' for name, desc, code in OBJECTS)
    editions = ''.join(f'<article class="image-card book">{figure(r, code, name)}<p class="meta">{esc(label)}</p><h3>{esc(name)}</h3><p>{esc(desc)}</p></article>' for label,name,desc,code in IMPRINT)
    content = f'''<section class="hero" aria-labelledby="hero-title"><div class="hero-copy"><p class="eyebrow hero-issue"><span class="issue-star">✳</span> Issue no. ∞ <span class="hairline"></span> Form &amp; Footnotes</p><h1 id="hero-title">there is probably <em>a story</em> here<span>.</span><span class="ellipsis">..</span></h1><p class="hero-deck">we never stand outside a place and understand it, we move through it, piece by piece, forming it as we go.</p><div class="hero-actions">{link(r,'writing/','Explore the journal ↗','primary-button')}{link(r,'about/','About this space →')}</div></div><div class="hero-art">{figure(r,'0f6f20d594','Watercolour of a narrow historic street between warm stone buildings', 'Fig. 01 — A place, piece by piece.', classes='hero-figure',eager=True,sizes='(max-width: 800px) 100vw, 42vw')}<span class="handwritten hero-note">psst… read slowly,<br>with tea!</span></div></section>
<section class="editorial-section" id="writing">{section('Writings','Have you ever looked slowly enough to see the full story?',link(r,'writing/','View writing index →'))}<div class="card-grid three">{writing}</div></section>
<section class="fragment-feature" id="fragment"><div class="fragment-photo">{img(r,'3627bc4378','Soft silhouettes reflected across a sunlit wall',sizes='(max-width: 800px) 100vw, 45vw')}</div><div class="fragment-paper"><p class="eyebrow">From the archive · Fragment 042</p><p class="handwritten">↓ scribbled on the back of a receipt</p><blockquote>still thinking about the way shadows stretch across raw plaster walls at 4pm.</blockquote><p class="meta">Autumn 2026 · A little discovery.</p>{link(r,'fragments/','Find more fragments →')}</div></section>
<section class="editorial-section split-feature" id="visual-stories"><div><p class="eyebrow">Visual Stories</p><h2>Fragments<br>in <em>light.</em></h2><p class="lead">A curated collection of visual essays exploring the quiet intersections of form, light, and the passage of time. Each story is a fragment of a larger narrative, captured in the grain of a moment.</p>{link(r,'visual-stories/','Explore stories ↗','primary-button')}<p class="handwritten">— read slowly, maybe twice ✎</p></div>{figure(r,'82b28eb338','Editorial still life in soft directional light','No. 07 — Found & kept',classes='feature-figure')}</section>
<section class="editorial-section" id="playground">{section('The playground','Experimental studies in architectural thinking, representation and unfinished investigations.',link(r,'playground/','Enter the playground →'))}<div class="playground-preview"><article class="feature-card">{figure(r,'a45fd84aab','Black and white photograph of a railway station')}<p class="meta">Study 01 — Featured · One place, five readings</p><h3>A Railway Station, Five Readings</h3><p>Movement · Waiting · Sound · Boundaries · Informal occupation</p></article><div class="study-stack"><article class="feature-card compact">{figure(r,'13d969eedc','Architectural line drawing')}<div><p class="meta">Study 02 — The Unfinished Thought</p><h3>Can a boundary exist without a wall?</h3><p class="handwritten">no conclusion yet — that’s the point.</p></div></article><article class="feature-card text-study"><p class="meta">Study 03 — Translation Studies</p><h3>Sound into a section</h3><p>Source → method → intermediate studies → final drawing. Also: conversation into a plan, memory into a spatial drawing.</p></article></div></div></section>
<section class="editorial-section" id="archive">{section('The archive','Featured collection — The Ordinary Object Archive',link(r,'archive/','See the community archive →'))}<div class="archive-composition">{figure(r,'f76cd9e0f9','An ordinary chair against a weathered wall','Demonstration collection · No. 001',classes='archive-main')}<div><div class="card-grid three archive-cards">{objects}</div><p class="small-note">Entries shown are demonstration content. More entries soon.</p></div></div></section>
<section class="editorial-section" id="editions">{section('Editions','An independent imprint · Catalogue No. 01',link(r,'editions/','Browse editions →'))}<p class="section-deck">Independent zines, observation journals and collectible print series. Demonstration catalogue.</p><div class="card-grid three">{editions}</div></section>
<section class="about-strip" id="about"><div><p class="eyebrow">About the journal</p><h2>Curated <em>stories.</em></h2></div><div><p>{ABOUT_HOME}</p>{link(r,'about/','Read the manifesto →')}</div></section>
<section class="interlude"><p class="eyebrow">~ interlude ~ · a pause between pages</p><blockquote>“A building has at least two lives — the one imagined by its maker and the life it lives afterward, they are never the same.”</blockquote><cite>— Rem Koolhaas</cite><p class="handwritten">breathe here →</p></section>'''
    page(r,'Home','A visual notebook for fragments, thoughts, experiments and architectural observations.',content)
    for date,name,_,_ in HOME_WRITING:add_search(name,date,'#writing','Writing preview')
    for name,desc,_ in OBJECTS:add_search(name,desc,'#archive','Object archive')
    for label,name,desc,_ in IMPRINT:add_search(name,desc,'editions/#catalogue','Demonstration edition')
    add_search('A Railway Station, Five Readings','Movement, waiting, sound, boundaries and informal occupation','playground/#station','Playground study')
    add_search('The Unfinished Thought','Can a boundary exist without a wall?','playground/#unfinished','Playground study')
    add_search('Translation Studies','Sound into a section','playground/#translation','Playground study')


def writing_page():
    r='writing/'
    rows=''
    for n,(date,name,code,alt,target) in enumerate(WRITING,1):
        title=f'<a href="../{target}">{esc(name)}</a>' if target else esc(name)
        action = link(r,target,"Read essay ↗") if target else '<span class="meta">Index entry</span>'
        rows+=f'<article class="writing-row" id="writing-{n}"><div class="writing-date"><span>{esc(date)}</span></div>{figure(r,code,alt,classes="writing-image",eager=n==1)}<div class="writing-title"><h2>{title}</h2>{action}</div></article>'
        if not target:add_search(name,date,r+f'#writing-{n}','Writing index')
    content=title_block('Writing','index.','Essays, long-form writing and observations on architecture, light, memory and the everyday.')+f'<div class="writing-list">{rows}</div><p class="small-note">The full essay is available for The Architecture of Silence. The remaining titles are listed in the original journal index.</p>'
    page(r,'Writing','An index of essays and long-form architectural observations.',content)
    r='blank/'
    content=f'''<article class="reading-article"><div class="article-header">{link(r,'writing/','← Back to writing')}<p class="eyebrow">Essay · 12 October 2026</p><h1>The Architecture<br>of <em>Silence.</em></h1></div>{figure(r,'cbf3f7ad91','A solitary figure in a minimalist concrete hallway',classes='article-hero',eager=True,sizes='(max-width: 800px) 100vw, 900px')}<div class="article-text">{''.join(f'<p>{esc(p)}</p>' for p in ESSAY)}<div class="article-end">✳</div></div><div class="article-nav">{link(r,'writing/','← Return to the index')}{link(r,'fragments/','Explore fragments →')}</div></article>'''
    page(r,'The Architecture of Silence',ESSAY[0],content,article=True)


def fragments():
    r='fragments/'
    cards=''
    for slug,name,kind,date,description,note,code,alt in reversed(FRAGMENTS):
        route=f'fragments-1/{slug}/'
        cards+=f'<article class="image-card fragment-card" data-kind="{kind.lower()}"><a class="card-image-link" href="../{route}">{img(r,code,alt)}</a><p class="meta">{kind} · {date}</p><h2><a href="../{route}">{esc(name)}</a></h2><p>{esc(description)}</p>{link(r,route,"Go on, read →")}</article>'
    content=title_block('Fragments','pick up<br>the <em>pieces.</em>','A collection of fleeting thoughts, little observations, unfinished ideas and things that are too interesting to simply pass by.')+f'<div class="filter-bar" aria-label="Filter fragments"><button type="button" data-filter="all" aria-pressed="true">All fragments</button><button type="button" data-filter="fragment" aria-pressed="false">Fragments</button><button type="button" data-filter="observation" aria-pressed="false">Observations</button><span class="filter-count" role="status">6 entries</span></div><div class="card-grid three fragment-grid">{cards}</div>'
    page(r,'Fragments','Fleeting thoughts, little observations and unfinished ideas.',content)
    for i,(slug,name,kind,date,description,note,code,alt) in enumerate(FRAGMENTS):
        r=f'fragments-1/{slug}/'
        next_item=FRAGMENTS[(i+1)%len(FRAGMENTS)]
        content=f'''<article class="reading-article fragment-detail"><div class="article-header">{link(r,'fragments/','← All fragments')}<p class="eyebrow">{kind} · {date}</p><h1>{esc(name)}</h1></div>{figure(r,code,alt,classes='article-hero',eager=True,sizes='(max-width: 800px) 100vw, 900px')}<div class="notebook"><blockquote>{esc(description)}</blockquote><p class="meta">From the notebook</p><p>{esc(note)}</p></div><div class="article-nav">{link(r,'fragments/','← All fragments')}{link(r,f'fragments-1/{next_item[0]}/','Next fragment: '+next_item[1]+' →')}</div></article>'''
        page(r,name,description,content,article=True)


def visual_stories():
    r='visual-stories/'
    cards=''
    for n,(name,desc,code,alt) in enumerate(VISUALS,1):
        cards+=f'<figure class="visual-card" id="story-{n}"><a href="../assets/images/{code}-1600.webp" data-gallery-item data-title="{esc(name)}" data-description="{esc(desc)}" aria-label="View {esc(name)}"><span class="gallery-open" aria-hidden="true">↗</span>{img(r,code,alt,eager=n==1)}</a><figcaption><span class="meta">{n:02}</span><div><h2>{esc(name)}</h2><p>{esc(desc)}</p></div></figcaption></figure>'
        add_search(name,desc,r+f'#story-{n}','Visual story')
    content=title_block('Visual Stories','picture <em>this.</em>','A visual playground of photographs, illustrations, compositions and image-led narratives that tell stories beyond words.')+f'<div class="visual-grid">{cards}</div><dialog id="gallery-dialog" class="gallery-dialog" aria-labelledby="gallery-title"><div class="gallery-top"><p class="meta" id="gallery-counter"></p><button type="button" data-close-dialog class="close-button" aria-label="Close image viewer">×</button></div><div class="gallery-stage"><button type="button" data-gallery-prev aria-label="Previous photograph">←</button><img id="gallery-image" alt=""><button type="button" data-gallery-next aria-label="Next photograph">→</button></div><div class="gallery-caption"><h2 id="gallery-title"></h2><p id="gallery-description"></p></div></dialog>'
    page(r,'Visual Stories','Photographs, illustrations, compositions and image-led narratives.',content)


def playground():
    r='playground/'
    controls='';panels=''
    for n,(name,desc,code) in enumerate(STUDIES,1):
        controls+=f'<button type="button" id="study-tab-{n}" data-study="study-{n}"><span class="meta">{n:02}</span> {esc(name)}</button>'
        panels+=f'<article class="study-panel" id="study-{n}">{figure(r,code,f"{name} study",sizes="(max-width: 800px) 100vw, 35vw")}<div><p class="meta">Reading {n:02}</p><h3>{esc(name)}</h3><p>{esc(desc)}</p></div></article>'
        add_search(name,desc,r+f'#study-{n}','Playground study')
    content=title_block('Playground','wander off<br>a <em>little.</em>','An experimental space for curious ideas, unconventional architectural explorations, creative exercises and ways of seeing things differently.')+f'''<section class="editorial-section no-top" id="station">{section('The same place. Different ways of seeing it.','Series A · A railway station explored through movement, waiting, sound, boundaries and informal occupation.')}<div class="station-figure">{figure(r,'c2d93c0f2f','Perspective sketch of a railway station','Base drawing — the station, fixed. Five readings orbit it.',eager=True,sizes='(max-width: 800px) 100vw, 65vw')}</div><div class="study-controls" aria-label="Choose a reading">{controls}</div><div class="study-panels">{panels}</div></section><section class="editorial-section" id="unfinished">{section('The Unfinished Thought','An ongoing investigation')}<div class="unfinished-grid">{figure(r,'f3c0e20c00','A line of light and shadow across a floor')}{figure(r,'03ff8daf67','A freestanding doorway sketch')}<div class="thought-card"><h3>Can a boundary exist without a wall?</h3><p class="handwritten">→ a line of light? a change of floor?</p><p>Still open:</p><ul><li>When does a street become a room?</li><li>Can a space be defined by absence?</li><li>What makes a temporary structure permanent?</li></ul></div></div></section><section class="editorial-section" id="translation">{section('Translation Studies','Taking something familiar and seeing what it becomes in another form.')}<div class="translation-grid">{figure(r,'881b462cd2','People walking along a crowded urban street','Source — the sound of a street')}<span class="translation-arrow" aria-hidden="true">→</span>{figure(r,'81053e0107','Architectural section with overlaid sound-wave drawing','Outcome — a section')}</div><p>Also in progress: a conversation into a plan, a childhood memory into a spatial drawing, footsteps into a movement diagram.</p></section>'''
    page(r,'Playground','Experiments in architectural thinking, spatial representation and unfinished investigations.',content)


def email_form(kind):
    if kind=='archive':
        extra='<label>Photograph title <span>*</span><input name="Photograph title" required maxlength="150"></label><label>Location<input name="Location" maxlength="150" placeholder="Where was this photo taken?"></label><label class="full">Description<textarea name="Description" rows="5" maxlength="2000" placeholder="Tell us more about this photograph…"></textarea></label>'
        button='Prepare photograph submission'
        note='Attach your original photograph in the email before sending.'
    else:
        extra='<label class="full">What are you sharing? <span>*</span><select name="Submission type" required><option value="">Choose a type</option><option>Fragment or observation</option><option>Essay</option><option>Visual story</option><option>Experiment</option><option>Other</option></select></label><label class="full">Notes or fragments <span>*</span><textarea name="Notes or fragments" rows="6" required maxlength="5000" placeholder="Write your contribution…"></textarea></label>'
        button='Prepare contribution'
        note='Your contribution will be reviewed by the journal’s editors.'
    return f'''<form class="submission-form" method="post" data-submission="{kind}"><p class="form-help">Required fields are marked with an asterisk. {note} This form prepares an email draft for you to review and send.</p><div class="form-grid"><label>First name <span>*</span><input name="First name" autocomplete="given-name" required maxlength="100"></label><label>Last name <span>*</span><input name="Last name" autocomplete="family-name" required maxlength="100"></label><label class="full">Email address <span>*</span><input name="Email" type="email" autocomplete="email" required></label>{extra}</div><button class="primary-button" type="submit">{button} ↗</button><div class="draft-preview" hidden><h3>Your email draft</h3><p>Review your contribution before sending it to {EMAIL}.</p><pre class="draft-text"></pre><div class="draft-actions"><a class="primary-button draft-mail" href="mailto:{EMAIL}">Open email app ↗</a><button class="secondary-button draft-copy" type="button">Copy draft</button></div><p class="draft-status" role="status"></p></div><noscript><p>Email your submission directly to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p></noscript></form>'''


def archive():
    r='archive/'
    cards=''
    for n,(name,author,place,code) in enumerate(COMMUNITY,1):
        cards+=f'<article class="image-card" id="frame-{n}">{figure(r,code,name)}<p class="meta">January 2027 · Marginalia</p><h3>{esc(name)}</h3><p>{esc(author)}<br>{esc(place)}</p></article>'
        add_search(name,f'{author} · {place}',r+f'#frame-{n}','Community archive')
    collections=''.join(f'<li><span class="meta">{num}</span><span>{esc(title)}</span><span class="meta">{year}</span></li>' for num,title,year in COLLECTIONS)
    content=title_block('Archive','found, filed,<br><em>kept.</em>','A living contact sheet of photographs made by our community, gathered monthly, reviewed with care, and pinned here.')+f'''<section class="theme-card" id="theme">{figure(r,'309db2f1a8','A quiet photograph of light and shadow on a concrete step',eager=True)}<div><p class="eyebrow">This month’s theme · No. 07</p><h2>Ordinary <em>Light.</em></h2><p class="lead">Where did light surprise you this month — on a wall, a face, a kitchen table?</p><p>Send us one photograph you made yourself, with a title and a few words about the moment. Every submission is reviewed before it joins the archive.</p><a class="primary-button" href="#submit">Add a frame ↓</a></div></section><section class="editorial-section" id="contact-sheet">{section('The contact sheet.','January 2027 — Marginalia · Approved submissions from the original archive.')}<div class="card-grid three">{cards}</div></section><section class="editorial-section submission-section" id="submit"><div><p class="eyebrow">Add a frame</p><h2>Your own work<br><em>only, please.</em></h2><p>Send us your photograph with a title and a few words. Our editors review submissions before publishing approved frames in the archive.</p><ol class="process-list"><li>Fill in your details and prepare an email.</li><li>Attach the photograph you made yourself and send it.</li><li>Wait for editorial review.</li></ol></div>{email_form('archive')}</section><section class="editorial-section" id="previous">{section('Previous collections')}<ul class="collection-list">{collections}</ul></section>'''
    page(r,'Archive','A curated community contact sheet of photographs and monthly themes.',content)
    for number,name,year in COLLECTIONS:add_search(name,f'{number} · {year}',r+'#previous','Archive collection')
    add_search('Ordinary Light','Current community photography theme',r+'#theme','Archive theme')


def editions():
    r='editions/'
    cards=''.join(f'<article class="image-card book" id="edition-{i}">{figure(r,code,alt)}<p class="meta">{num}</p><h2>{esc(name)}</h2></article>' for i,(num,name,code,alt) in enumerate(EDITIONS,1))
    demo=''.join(f'<article class="image-card book">{figure(r,code,name)}<p class="meta">{esc(label)}</p><h3>{esc(name)}</h3><p>{esc(desc)}</p></article>' for label,name,desc,code in IMPRINT)
    content=title_block('Editions','small<br><em>publications.</em>','A collection of independent mini-publications, thoughtfully put together around ideas, stories and subjects worth exploring beyond the everyday.')+f'<div class="card-grid four editions-grid">{cards}</div><section class="editorial-section" id="catalogue">{section("The independent imprint","Catalogue No. 01 · Demonstration catalogue") }<div class="card-grid three">{demo}</div></section><p class="small-note">For enquiries about editions, <a href="mailto:{EMAIL}">get in touch</a>.</p>'
    page(r,'Editions','Independent mini-publications, zines, observation journals and collectible prints.',content)
    for i,(_,name,_,_) in enumerate(EDITIONS,1):add_search(name,'Independent mini-publication',r+f'#edition-{i}','Edition')


def club():
    r='club/'
    content=title_block('Club','the <em>club.</em>','A collaborative dialogue between the publication and its readers. Pinned notes, open calls and community fragments.')+f'''<section class="open-call"><p class="eyebrow">Open call · No. 07</p><h2>Fragment submissions:<br><em>Urban Shadows</em></h2><p>We are collecting short, 50-word observations on the way light interacts with concrete. Found moments from your notebook.</p><div class="hero-actions"><a class="primary-button" href="#join">Contribute a fragment ↓</a>{link(r,'archive/','Submit a photograph →')}</div></section><section class="editorial-section submission-section" id="join"><div><p class="eyebrow">Submissions desk · Archive post ✦</p><h2>Join the <em>club.</em></h2><p>We are always looking for new perspectives, experiments, and visual stories to add to the archive. Whether it’s a short fragment or a long-form essay, your contribution becomes part of this evolving publication.</p><p class="handwritten">— from the notebook</p></div>{email_form('club')}</section>'''
    page(r,'Club','Pinned notes, open calls and community fragments from the journal’s readers.',content)
    add_search('Urban Shadows','Open call for short observations about concrete and light',r+'#join','Open call')


def about():
    r='about/'
    content=title_block('About','why this<br><em>exists.</em>','Form & Footnotes is an independent digital journal and creative publication.')+f'''<section class="about-page"><div class="manifesto"><p class="lead">{ABOUT}</p><p>{ABOUT_HOME}</p><div class="hero-actions">{link(r,'writing/','Explore the journal ↗','primary-button')}{link(r,'contact/','Get in touch →')}</div></div>{figure(r,'b152e5fc8c','Seated woman in a creative studio','A personal creative world.',classes='about-portrait',eager=True)}</section><section class="interlude"><p class="eyebrow">A pause between pages</p><blockquote>“A building has at least two lives — the one imagined by its maker and the life it lives afterward, they are never the same.”</blockquote><cite>— Rem Koolhaas</cite></section>'''
    page(r,'About',ABOUT,content)


def contact():
    r='contact/'
    content=title_block('Contact','say <em>hello.</em>','Independent Digital Journal · Curated in a personal world.')+f'''<section class="contact-card"><div><p class="eyebrow">Get in touch</p><h2><a href="mailto:{EMAIL}">{EMAIL}</a></h2><p>For journal enquiries, collaborations and contributions.</p><a class="primary-button" href="mailto:{EMAIL}">Write an email ↗</a></div><div class="contact-note"><p class="handwritten">look closer →</p><p>Sharing something with the journal?</p>{link(r,'club/','Join the club →')}{link(r,'archive/#submit','Submit a photograph →')}</div></section>'''
    page(r,'Contact','Get in touch with Form and Footnotes.',content)


def main():
    home(); writing_page(); fragments(); visual_stories(); playground(); archive(); editions(); club(); about(); contact()
    (ROOT/'assets/search-index.js').write_text('window.JOURNAL_SEARCH = '+json.dumps(SEARCH,ensure_ascii=False,indent=2)+';\n',encoding='utf-8')
    (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{PUBLIC+item["route"]}</loc></url>' for item in SEARCH if item['type'] in ('Page','Article'))+'</urlset>\n',encoding='utf-8')
    print(f'Built {len([item for item in SEARCH if item["type"] in ("Page","Article")])} pages and {len(SEARCH)} search entries.')

if __name__ == '__main__':
    main()
