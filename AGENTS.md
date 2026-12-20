# VK Tech Learn — project rules

Static site: `index.html` (homepage), `posts/<slug>.html` (89 post pages generated from the
Blogger feed), shared `post.css`, generator `tools/build_posts.py`.
Live domain: https://vktechlearn.online (GitHub Pages, `main` branch → Actions → Pages).
Blogger blog id: 994118461602418597 — posts are written on Blogger, then synced.

## Post writing rules (apply to every new post, unless the user says otherwise)

When the user gives a topic, write the post yourself — title, headings, text, images, meta —
in **Hindi or Hinglish** (match the language of the topic/user request; Hinglish = Hindi
sentence structure with common English tech words, same as existing posts).

1. **Length: 2000+ words minimum.** Explain the topic properly, with context, examples,
   steps, and real-world use — not padding or repeated lines.
2. **Language:** simple, natural Hindi/Hinglish. Technical terms English me, par sentence
   Hindi. No machine-translation tone, no English-only paragraphs.
3. **Structure (SEO):**
   - One `H1` only — the post title (Blogger title, 55–65 characters, main keyword near start).
   - Intro paragraph: keyword in the first 100 words, tells the reader what they will get.
   - 5–9 `H2` sections, each with 1–3 `H3` sub-points where useful.
   - Include a "quick answer / short summary" block near the top (good for featured snippets).
   - End with a conclusion + a short FAQ (3–5 questions as `H3` + 1–2 line answers).
   - Use lists, tables, and step-by-step (`1., 2., 3.`) where they help scanning.
4. **On-page SEO:**
   - Meta description 150–160 characters, contains the main keyword, written as a benefit.
   - Slug: short, English, hyphenated, keyword-first (e.g. `best-free-pdf-tools`).
   - Main keyword used naturally in H1, first paragraph, one or two H2s, and image alt text;
     secondary keywords spread across sections. No keyword stuffing.
   - 2–4 internal links to related posts/tools on this site, 1–2 outbound authority links.
   - Labels/categories: 2–4 relevant labels.
5. **Paragraphs:** every paragraph is `text-align: justify` (both edges aligned) — never
   left-ragged or right-aligned. `post.css` already enforces this for `.post-body p` and `li`.
6. **Typography (already in the site CSS — keep it):**
   - Body/paragraphs: `Inter` for English + `Mukta` for Hindi, 17.5px, line-height 1.85.
   - Headings: `Sora` (English) + `Mukta` (Hindi); `Orbitron` only for the brand/logo.
   - Fonts must stay readable and friendly, not cyberpunk: no decorative face for long text.
   - Body text colour `#dbe6f5` on dark panels, links cyan `#00e5ff`.
   - Short paragraphs (2–4 lines), so justified text has no big gaps.
7. **Images:**
   - **Real images first (naya rule, har post par lagu):** har blog me 99% images **real**
     hone chahiye — asli photos (Unsplash/Pexels/Wikimedia Commons), official logos/product
     images, ya site ke apne branded graphics. AI-generated image sirf tab use karo jab real
     image na mile (ya copyrighted/paywalled ho); us case me caption me saaf likho ki image
     AI-generated hai.
   - Real image ka licence check karo (CC0/PD/CC BY) aur caption me credit do —
     photographer/source, licence aur “via Wikimedia Commons”.
   - One featured/hero image at the top, plus 2–4 in-body images for a 2000-word post.
   - Use free-licence sources (Unsplash/Pexels/Wikimedia) or the site's own branded graphics;
     never copy copyrighted screenshots or other sites' images.
   - Every image needs descriptive `alt` text with the keyword where natural, plus a caption.
   - Keep images compressed (WebP/JPG, under ~200 KB), 16:9 or 4:3, width 100%, responsive.
8. **Finish before publishing:** proofread for spelling, no broken markdown/HTML, tables and
   code blocks render fine on mobile, and the disclaimer/author box stays at the end.

## Author name rule (apply everywhere, always)

- The author byline is **always in English/Latin script — never in Hindi/Devanagari**,
  even when the post itself is fully in Hindi.
- Use exactly this spelling and casing, unchanged:
  `by Vïnâý Kúshwâhå`
- Do not capitalise differently, do not transliterate it (no "Vinay Kushwaha",
  no "विनाय कुशवाहा"), do not add or drop the diacritics (ï â ý û å).
- The same name is used in every post page, the homepage footer and any author box.

## Source citation rule (apply to every post, always)

- Har fact, number, feature ya claim ka source **original jagah** ka hona chahiye — jis
  company/product/study ki baat ho, usi ka official page:
  official docs, help center, official blog/changelog, pricing page, developer reference,
  ya original research paper / government portal.
- **Kisi doosre blog ka link source ke roop me mat do** jab original available hai —
  koi "top 10 tools" listicle, aggregator, news-recap ya copy-paste tech blog source nahi hai.
  Original page hi kholo aur wahi link karo (e.g. Windows feature ke liye Microsoft Learn,
  Android ke liye developer.android.com, AWS ke liye aws.amazon.com docs, GST ke liye
  gst.gov.in / CBIC).
- Agar original page hi na mile ya paywalled ho, to sabse primary alternate do — official
  documentation, standards body, regulator — content farm ya SEO blog nahi.
- Wikipedia/News sirf background samajhne ke liye; post me link tabhi jab primary source na ho,
  aur preferably wahi primary source jo Wikipedia ne cite kiya hai.
- Source section me link ke saath 2–4 shabd ka context likho ki kis claim ka support hai
  (e.g. "Microsoft Learn — Windows 11 system requirements"). Dead ya redirect ho chuke link
  publish se pehle check karo.
- Outbound links 1–2 hi rakho (rule 4), isliye sirf wahi official sources chuno jo sabse
  zaroori claims cover karte hain.

## Bilingual posts rule (apply to every new post, always)

- Har naye post ka **English version bhi likhna hai** — hand-written, machine/Google Translate nahi.
  Transliteration nahi, proper English translation: technical terms aur numbers wahi, tone natural.
- English version ka source `tools/en_posts/<slug>.json` (title, description, published, labels,
  hero, hero_caption) + `tools/en_posts/<slug>.html` (body) me rakho, aur render karo:
  `python3 tools/build_en_posts.py` → page `posts/en/<slug>.html` banega.
- Hindi page ke header me "Read in English" switch aur English page me "हिंदी में पढ़ें" switch
  generator khud lagata hai (file hone par hi) — hand-edit mat karo, `post_actions()` dekhta hai.
- English version bhi inhi rules ka paband hai: 2000+ words, ek `H1` (55–65 chars),
  5–9 `H2`, quick-answer block, FAQ, 150–160 char meta description, 2–4 internal links,
  1–2 official sources, author byline `by Vînâý Kúshwâhå`, hero + in-body images with alt text.
- Dono pages ka `lang` attribute sahi ho (`hi` / `en`), canonical apna, aur dono taraf
  `hreflang` alternate — ye generator already karta hai, isliye template se hi chalao.
- Update ke baad check: `python3 tools/build_en_posts.py --check` aur
  `python3 tools/build_local_posts.py --check` dono "nothing to write" bolein.

## AdSense compliance is mandatory on every post

- Naya post (Hindi ya English) publish karne se pehle ye sab check karo:
  original insight ya "what I learned" paragraph, no AI phrases, no filler/padding,
  no machine-translation tone, descriptive alt text aur captions, tables/code mobile par theek,
  disclaimer/author box end me, aur ads ke beech content real value de (thin content nahi).
- Kahin bhi copyrighted image, kisi aur site ka screenshot, ya duplicate copy-paste content nahi.
- AdSense snippet (`ca-pub-6586397768938605`) har page ke `<head>` me rehna chahiye —
  template se aata hai, use hatao mat.
- **Ad slots har post me hone chahiye (naya rule, sab post par lagu).**
  - Har post me teen ad unit: intro ke baad, article ke beech, aur article ke end me.
    700 shabd se chhote post me sirf ek unit, article ke end me.
  - Ye kaam `tools/adsense.py` ka `insert_units()` karta hai aur generator khud lagata hai
    (`build_posts.py`, `build_local_posts.py`, `build_en_posts.py`) — hand-edit me ads hatao mat.
  - Hindi aur English dono page par ad slots barabar hone chahiye.
  - Hand-written pages (toolkit, landing pages) me `inject_unit()` se ek unit lagao.
    Policy pages (privacy, terms, disclaimer, about, contact) par ad unit nahi.
  - Publish se pehle check karo: `grep -c 'class="ad-slot"' posts/<slug>.html` — 2000+ shabd
    wale post me 3 aana chahiye, chhote post me 1. Zero aaye to post publish mat karo.
  - Ads ke beech real content ho: ek page par ads text se zyada na hon, warna AdSense
    low-value page maanta hai.
- Policy pages (privacy, terms, disclaimer, about, contact) live aur update rakho, kyunki
  AdSense review inhe bhi dekhta hai.

## Publishing flow (important)

- Write/update the post on **Blogger** (source of truth). GitHub Actions `sync.yml` rebuilds
  `posts/*.html` from the Blogger feed every 3 hours (`17 */3 * * *`) and deploys to Pages.
- Never hand-edit a generated `posts/*.html` file — the next sync overwrites it. Change the
  post on Blogger, or change the generator `tools/build_posts.py` for site-wide changes.
- Homepage changes go in `index.html`; the `POSTS` array there is refreshed by
  `python3 tools/build_posts.py --update-index`.
- Commit + push to `main` → workflow "Deploy static site to GitHub Pages" → live in 1–2 minutes.
- `vktechlearn.freebuff.page` is a separate mirror and does not update on push by itself.

9. **AI-detection & AdSense compliance:**
   - Never use AI-written phrases like "As an AI language model," "In conclusion," or repetitive transition sentences.
   - Write in natural human style: vary sentence length, use personal pronouns (मैं, आप), include real experiences or case-like examples.
   - Avoid "lorem ipsum" filler, redundant adjectives, and paragraph padding just to hit word count — real examples and step-by-step guides pass AdSense review.
   - Keep a clear author voice; cite sources or mention real tools/software names where relevant.
   - No automated translation or machine-translation tone; Hindi sentences must feel natural, not translated by bot.
   - Include at least one original insight or "what I learned" paragraph per post; AdSense reviewers check for human depth.
   - Image alt text and captions should be descriptive and context-aware, not generic "image of" labels.