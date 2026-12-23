#!/usr/bin/env python3
"""Shared page builder for the courses section.

tools/build_course.py (Basic Computer + hub) and tools/build_hacking_course.py
(Ethical Hacking) both describe a course as data and call the helpers here, so
page chrome, the playlist page, lesson pages and chapter tests live in one place.

    python3 tools/build_course.py
    python3 tools/build_hacking_course.py
"""

import html
import json
import os

import adsense
import analytics

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://vktechlearn.online"
AUTHOR = "Vïnâý Kúshwâhå"
UPDATED = "2026-11-28"


def esc(text):
    return html.escape(text, quote=True)


def head(title, description, canonical, og_image, extra=""):
    return f"""<!doctype html>
<html lang="hi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} — VK Tech Learn</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="VK Tech Learn">
<meta property="og:locale" content="hi_IN">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}{og_image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}">
<meta name="twitter:image" content="{SITE}{og_image}">
<link rel="icon" type="image/png" href="/img/favicon.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Mukta:wght@400;500;600;700&family=Sora:wght@600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/course.css">{extra}
{adsense.SNIPPET}
{analytics.SNIPPET}
<link rel="stylesheet" href="/particles-bg.css">
</head>
<body>
<div id="particles-js" aria-hidden="true"></div>
<header class="c-head">
  <div class="wrap">
    <a class="brand" href="/"><img class="brand-mark" src="/img/logo.png" alt="" width="116" height="40" aria-hidden="true" decoding="async" /><span class="brand-name brand-glitch" data-text="VK TECH LEARN">VK <span>TECH</span> LEARN</span></a>
    <nav aria-label="मुख्य लिंक">
      <a href="/">Home</a>
      <a href="/courses/" aria-current="page">Courses</a>
      <a href="/courses/basic-computer/">Basic Computer</a>
      <a href="/courses/ethical-hacking/">Ethical Hacking</a>
      <a href="/courses/#word">MS Word</a>
      <a href="/courses/#excel">MS Excel</a>
    </nav>
  </div>
</header>
"""


def foot():
    return f"""
<footer class="c-foot">
  <div class="wrap">
    <span>&copy; 2026 VK Tech Learn &middot; by <a href="{SITE}/profile.html">{AUTHOR}</a></span>
    <span><a href="/courses/">Courses</a> &middot; <a href="/about.html">About</a> &middot; <a href="/privacy-policy.html">Privacy</a></span>
  </div>
</footer>
<script src="/particles-bg.js" defer></script>
</body>
</html>
"""


def write(out_dir, relative, content):
    path = os.path.join(out_dir, relative)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(content)


def crumbs(course, tail):
    return (
        f'<a href="/">Home</a><span>/</span><a href="/courses/">Courses</a><span>/</span>'
        f'<a href="{course.base}/">{course.label}</a><span>/</span>{tail}'
    )


class Course:
    """One course: where its content lives, its chapters and its artwork.

    chapters: (num, title, intro) tuples; extra fields are ignored so a script
    can keep chapter images inline with the chapter list.
    images: {num: (file, alt)}
    lesson_img: {slug: (file, alt)} to override a single lesson's artwork
    source_note: optional template with a {chapter} placeholder
    """

    def __init__(
        self,
        slug,
        label,
        out_dir,
        lesson_dir,
        quiz_dir,
        chapters,
        images,
        og_image,
        lesson_img=None,
        source_note=None,
        lesson_jsonld=False,
        schema_name=None,
    ):
        self.slug = slug
        self.label = label
        self.out_dir = out_dir
        self.lesson_dir = lesson_dir
        self.quiz_dir = quiz_dir
        self.chapters = [(num, title, intro) for num, title, intro, *_ in chapters]
        self.titles = {num: title for num, title, _ in self.chapters}
        self.images = images
        self.lesson_img = lesson_img or {}
        self.og_image = og_image
        self.source_note = source_note
        self.lesson_jsonld = lesson_jsonld
        self.schema_name = schema_name or label

    @property
    def base(self):
        return "/courses/" + self.slug

    def figure(self, num, slug=None, css="fig"):
        img, alt = self.lesson_img.get(slug, self.images[num])
        return (
            f'<figure class="{css}"><img src="/img/courses/{img}" alt="{alt}" width="1200" height="648" loading="lazy" decoding="async">'
            f"<figcaption>{alt} — Chapter {num}: {self.titles[num]}</figcaption></figure>"
        )

    def read_lesson(self, slug):
        with open(os.path.join(self.lesson_dir, slug + ".html"), encoding="utf-8") as handle:
            return handle.read().strip()

    def questions(self, num):
        with open(os.path.join(self.quiz_dir, f"chapter-{num}.json"), encoding="utf-8") as handle:
            return json.load(handle)["questions"]

    def missing_lessons(self, lessons):
        return [
            slug
            for slug, *_ in lessons
            if not os.path.exists(os.path.join(self.lesson_dir, slug + ".html"))
        ]


def course_jsonld(course, lessons, name, description):
    items = ",".join(
        "{"
        f'"@type":"ListItem","position":{index},"name":"{title}",'
        f'"url":"{SITE}{course.base}/{slug}.html"'
        "}"
        for index, (slug, title, *_) in enumerate(lessons, 1)
    )
    return (
        '<script type="application/ld+json">{"@context":"https://schema.org","@graph":['
        f'{{"@type":"Course","name":"{name}","description":"{description}",'
        f'"inLanguage":"hi","url":"{SITE}{course.base}/",'
        f'"provider":{{"@type":"Organization","name":"VK Tech Learn","url":"{SITE}/"}},'
        '"hasCourseInstance":{"@type":"CourseInstance","courseMode":"online","courseWorkload":"PT3H"}},'
        '{"@type":"BreadcrumbList","itemListElement":['
        f'{{"@type":"ListItem","position":1,"name":"Home","item":"{SITE}/"}},'
        f'{{"@type":"ListItem","position":2,"name":"Courses","item":"{SITE}/courses/"}},'
        f'{{"@type":"ListItem","position":3,"name":"{course.label}","item":"{SITE}{course.base}/"}}]}},'
        f'{{"@type":"ItemList","name":"{course.label} course lessons","itemListElement":[{items}]}}'
        "]}</script>"
    )


def lesson_jsonld(course, slug, title, summary):
    safe_title = title.replace('"', '\\"')
    return (
        '<script type="application/ld+json">{"@context":"https://schema.org","@graph":['
        f'{{"@type":"Article","headline":"{safe_title}","description":"{summary}","inLanguage":"hi",'
        f'"url":"{SITE}{course.base}/{slug}.html",'
        f'"author":{{"@type":"Person","name":"{AUTHOR}","url":"{SITE}/profile.html"}},'
        f'"publisher":{{"@type":"Organization","name":"VK Tech Learn","url":"{SITE}/"}},'
        f'"isPartOf":{{"@type":"Course","name":"{course.schema_name}","url":"{SITE}{course.base}/"}}}},'
        '{"@type":"BreadcrumbList","itemListElement":['
        f'{{"@type":"ListItem","position":1,"name":"Home","item":"{SITE}/"}},'
        f'{{"@type":"ListItem","position":2,"name":"Courses","item":"{SITE}/courses/"}},'
        f'{{"@type":"ListItem","position":3,"name":"{course.label}","item":"{SITE}{course.base}/"}},'
        f'{{"@type":"ListItem","position":4,"name":"{safe_title}","item":"{SITE}{course.base}/{slug}.html"}}]}}]}}</script>'
    )


def playlist(course, lessons):
    """Chapter sections with their lesson rows, artwork and test button."""
    sections = []
    for num, title, intro in course.chapters:
        rows = []
        for index, (slug, name, chapter, summary, minutes) in enumerate(lessons, 1):
            if chapter != num:
                continue
            rows.append(
                f"""<li><a class="lesson-row" href="{course.base}/{slug}.html">
<span class="idx">{index:02d}</span>
<span><b>{name}</b><small>{summary}</small></span>
<span class="mins">{minutes} मिनट</span></a></li>"""
            )
        sections.append(
            f"""<section class="chapter" id="chapter-{num}">
<div class="chapter-head"><span class="num">CHAPTER {num}</span><h2>{title}</h2><span class="count">{len(rows)} लेसन</span></div>
<p style="color:var(--muted);margin-top:-.3rem">{intro}</p>
{course.figure(num, css="fig")}
<ul class="lesson-list">{''.join(rows)}</ul>
<p class="quiz-cta"><a class="cta ghost" href="{course.base}/quiz-chapter-{num}.html">Chapter {num} टेस्ट — 20 सवाल</a></p>
</section>"""
        )
    return "".join(sections)


def tests_panel(course):
    nav = "".join(
        f'<li><a href="{course.base}/quiz-chapter-{num}.html"><b>Chapter {num}</b>'
        f"<small>{title} · 20 सवाल</small></a></li>"
        for num, title, _ in course.chapters
    )
    return f"""<div class="panel">
  <h2>Chapter टेस्ट — हर चैप्टर के 20 सवाल</h2>
  <p style="color:var(--muted)">हर चैप्टर के बाद 20 सवालों का टेस्ट है। पहले खुद जवाब दें, फिर अंत में दी उत्तर-कुंजी से जाँचें।</p>
  <ul class="test-grid">{nav}</ul>
</div>"""


def build_lessons(course, lessons):
    for index, (slug, title, chapter, summary, minutes) in enumerate(lessons, 1):
        article = course.read_lesson(slug)

        prev_link = '<span class="empty"></span>'
        next_link = '<span class="empty"></span>'
        if index > 1:
            pslug, ptitle = lessons[index - 2][:2]
            prev_link = f'<a class="prev" href="{course.base}/{pslug}.html"><small>← पिछला लेसन</small><b>{ptitle}</b></a>'
        if index < len(lessons):
            nslug, ntitle = lessons[index][:2]
            next_link = f'<a class="next" href="{course.base}/{nslug}.html"><small>अगला लेसन →</small><b>{ntitle}</b></a>'

        source_note = ""
        if course.source_note:
            source_note = f'\n<div class="source-note">{course.source_note.format(chapter=chapter)}</div>'

        extra = lesson_jsonld(course, slug, title, summary) if course.lesson_jsonld else ""
        page = head(title, summary, f"{SITE}{course.base}/{slug}.html", course.og_image, extra) + f"""
<main class="wrap">
<div class="crumbs">{crumbs(course, f"लेसन {index}")}</div>
<header class="lesson-head">
  <span class="badge">Chapter {chapter} · {course.titles[chapter]}</span>
  <h1>{title}</h1>
  <div class="lesson-meta"><span>लेसन {index} / {len(lessons)}</span><span>·</span><span>~{minutes} मिनट</span><span>·</span><span>by <a href="{SITE}/profile.html">{AUTHOR}</a></span></div>
  <div class="progress" aria-hidden="true"><i style="width:{round(index * 100 / len(lessons))}%"></i></div>
</header>
<article class="lesson-body">
{course.figure(chapter, slug)}
{article}{source_note}
</article>
<nav class="pager" aria-label="लेसन नेविगेशन">{prev_link}{next_link}</nav>
</main>
{foot()}"""
        write(course.out_dir, f"{slug}.html", page)


def build_quizzes(course, lessons):
    chapter_count = len(course.chapters)
    for num, title, _ in course.chapters:
        questions = course.questions(num)
        total = len(questions)

        items, answers = [], []
        for index, question in enumerate(questions, 1):
            options = "".join(
                '<li><label><input type="radio" name="q{}:{}" value="{}"><span class="opt-key">{})</span> {}</label></li>'.format(
                    num, index, i, "abcd"[i], esc(option)
                )
                for i, option in enumerate(question["options"])
            )
            correct = esc(question["options"][question["answer"]])
            items.append(
                f'<li data-answer="{question["answer"]}"><p>{esc(question["q"])}</p>'
                f'<ol class="q-options">{options}</ol>'
                f'<div class="quiz-explain" hidden><b>सही उत्तर: {correct}</b> — {esc(question["why"])}</div></li>'
            )
            letter = "abcd"[question["answer"]]
            answers.append(
                f"<li><b>Q{index} — ({letter})</b> {correct}"
                f'<br><span style="color:var(--muted)">{esc(question["why"])}</span></li>'
            )

        prev_link = '<span class="empty"></span>'
        next_link = f'<a class="next" href="{course.base}/"><small>कोर्स पर वापस</small><b>{course.label} playlist</b></a>'
        if num > 1:
            prev_link = f'<a class="prev" href="{course.base}/quiz-chapter-{num - 1}.html"><small>← पिछला टेस्ट</small><b>Chapter {num - 1} टेस्ट</b></a>'
        if num < chapter_count:
            next_link = f'<a class="next" href="{course.base}/quiz-chapter-{num + 1}.html"><small>अगला टेस्ट →</small><b>Chapter {num + 1} टेस्ट</b></a>'

        page = head(
            f"Chapter {num} टेस्ट — {total} सवाल ({title})",
            f"{title} चैप्टर पर {total} MCQs का मुफ़्त टेस्ट, उत्तर और छोटी व्याख्या अंत में। {course.label} कोर्स, Chapter {num}।",
            f"{SITE}{course.base}/quiz-chapter-{num}.html",
            course.og_image,
        ) + f"""
<main class="wrap">
<div class="crumbs">{crumbs(course, f"Chapter {num} टेस्ट")}</div>
<header class="lesson-head">
  <span class="badge">Chapter {num} · {title}</span>
  <h1>Chapter {num} टेस्ट — {total} सवाल</h1>
  <div class="lesson-meta"><span>{total} प्रश्न</span><span>·</span><span>हर सवाल 1 अंक</span><span>·</span><span>उत्तर अंत में</span></div>
</header>
<p class="quiz-note">हर सवाल का एक विकल्प चुनें और नीचे <b>जवाब जमा करें</b> दबाएँ — स्कोर और हर सवाल की व्याख्या तुरंत दिखेगी। 16 या ज़्यादा सही मतलब चैप्टर ठीक से समझ आ गया है।</p>
<form class="quiz-form" novalidate>
<ol class="quiz">{''.join(items)}</ol>
<div class="quiz-actions">
  <button class="cta" type="submit">जवाब जमा करें</button>
  <button class="cta ghost" type="reset" hidden>फिर से करें</button>
  <span class="quiz-count" aria-live="polite">0 / {total} चुने</span>
</div>
<div class="quiz-result" hidden tabindex="-1"></div>
</form>
<details class="answer-key-box" id="answers">
  <summary>उत्तर-कुंजी — सभी {total}</summary>
  <ol class="answer-key">{''.join(answers)}</ol>
</details>
<nav class="pager" aria-label="टेस्ट नेविगेशन">{prev_link}{next_link}</nav>
<p class="quiz-note">इस चैप्टर के लेसन फिर देखने हों तो <a href="{course.base}/#chapter-{num}">Chapter {num} की playlist</a> खोलें।</p>
<script src="/quiz.js" defer></script>
</main>
{foot()}"""
        write(course.out_dir, f"quiz-chapter-{num}.html", page)
