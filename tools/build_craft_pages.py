"""Build the landing pages for the hosted Craft apps (PhotoCraft and friends).

Each app is a prebuilt upstream web release served unchanged from its own
folder (/photocraft/, /wordcraft/, ...). These landing pages sit next to the app
so visitors get real content, the app's privacy story and its licence credit
before the editor opens, and so the app pages themselves stay free of ads.

    python3 tools/build_craft_pages.py

Writes <slug>.html in the site root and appends them to sitemap.xml through
tools/build_index_files.py (STATIC_PAGES).
"""

import html
import os
from string import Template

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://vktechlearn.site"
AUTHOR = "Vïnâý Kúshwâhå"
DATE_ISO = "2026-11-29"
DATE_HUMAN = "29 November 2026"
PUBLISHER = "ca-pub-6586397768938605"

TOOLS = [
    {
        "slug": "photocraft",
        "name": "PhotoCraft",
        "version": "0.23.1",
        "kind": "photo editor",
        "tag": "Image",
        "parent": ("Image tools", "/img/"),
        "title": "PhotoCraft — Browser में चलने वाला Free Open-Source Photo Editor",
        "desc": "PhotoCraft एक free open-source photo editor है जो browser में चलता है — layers, masks, adjustment layers, layer styles, type, vectors और filters, साथ में PSD files। कोई upload नहीं।",
        "og_desc": "Layers, masks, adjustment layers, layer styles, type, vectors, brushes और PSD — सब browser में, बिना upload और बिना account। Open-source (MIT/Apache-2.0)।",
        "cover_alt": "PhotoCraft browser photo editor — layers panel, photo frames, brush cursor और mask",
        "cover_note": "Photo खोलो, layers और masks से edit करो — file आपके device से बाहर नहीं जाती",
        "h1": "PhotoCraft — browser में चलने वाला free open-source photo editor",
        "lede": """
      <p>Photo editing के लिए आज भी भारी software चाहिए — या कोई ऐसी website जो आपकी image अपने server पर upload कर दे। PhotoCraft दोनों से बचता है: यह एक पूरा layered image editor है जो <strong>आपके browser के अंदर</strong> चलता है, और image आपके device से बाहर नहीं जाती।</p>

      <p>यह app open-source है (pure Rust, WebAssembly में compile) और इस साइट पर upstream के official web build के रूप में hosted है — यानी वही app, वही features, बिना किसी बदलाव के। PhotoCraft एक clean-room project है, यानी कोई पुराना code copy नहीं किया गया; workflow उसी तरह का है जिसका आदी हर editor होता है।</p>

      <p><strong>छोटा जवाब:</strong> अगर आपको layers, masks, colour corrections, text, shapes या filters के साथ photo edit करनी है और PSD file खोलनी/सेव करनी है — तो PhotoCraft browser में यह सब कर देता है। पहली बार खोलने पर app download होता है, इसलिए Wi-Fi पर एक बार खोल लें।</p>
""",
        "features": [
            ("Layers और masks:", "unlimited layers, layer groups, opacity, blend modes और हर layer पर mask।"),
            ("Adjustment layers:", "Curves (per-channel), Levels with histogram, Vibrance, Hue/Saturation, Black &amp; White, Channel Mixer, Gradient Map, Photo Filter और more — सब live और re-editable।"),
            ("Layer styles:", "Drop Shadow, Inner Shadow, Outer/Inner Glow, Bevel &amp; Emboss, Satin, Stroke और Color/Gradient/Pattern Overlay — type पर भी।"),
            ("Selections:", "Marquee, lasso, Magic Wand, Quick Selection, Object Selection, Select Subject और Select and Mask hairline edges के लिए।"),
            ("Smart selection, local:", "subject/object selection आपके machine पर चलता है — कोई cloud, कोई account नहीं।"),
            ("Type layers:", "point और paragraph text canvas पर ही edit करें — font, size, leading, tracking, alignment, colour।"),
            ("Vector shapes:", "Rectangle, Ellipse, Polygon, Line और Pen/Curvature Pen, gradient fill और dashed strokes के साथ।"),
            ("Filters with preview:", "Gaussian, Motion, Radial, Lens blurs, Blur Gallery, Sharpen, Noise और distort filters — हर dialog selection के अंदर live preview देता है।"),
            ("Smart objects:", "filter लगाने के बाद भी editable रहते हैं — hide, reorder या mask कर सकते हैं।"),
            ("Transform और history:", "Free Transform (scale, rotate, skew, distort, perspective), flips, History panel और History Brush।"),
            ("PSD files:", "PSD open/save — layers, masks, styles और type layers round-trip करते हैं।"),
            ("Export:", "JPG/PNG quality, scale और transparency के साथ, preview और file-size estimate; dark और light themes।"),
        ],
        "privacy": """
      <p>कहीं नहीं। PhotoCraft WebAssembly में चलता है, यानी image decode करना, layers render करना, filters लगाना और export करना — सब आपके browser के अंदर होता है। कोई account नहीं बनता, कोई telemetry नहीं जाती, और image किसी server पर upload नहीं होती।</p>

      <p>यही वजह है कि personal photos, client work, ID scans या design files के लिए यह upload-wali websites से ज़्यादा सुरक्षित है। App एक बार load होने के बाद internet बंद करके भी चलता रहता है।</p>
""",
        "steps": [
            ("PhotoCraft खोलें:", "ऊपर वाले button से editor खुलेगा। पहली बार app का engine download होता है, इसलिए थोड़ा इंतज़ार लग सकता है।"),
            ("Image खोलें:", "File से अपनी photo चुनें — browser में ही खुलती है, upload नहीं होती।"),
            ("Edit करके export करें:", "layers, masks और adjustments लगाएँ, फिर Export As से नई JPG/PNG अपने device पर रख लें। मूल file वैसी ही रहती है।"),
        ],
        "cautions": [
            ("Early alpha:", "project अभी alpha stage में है — काम के बीच में save/export करते रहें, बहुत लंबा session एक ही tab पर न छोड़ें।"),
            ("पहली load भारी है:", "app का engine लगभग 16 MB का है (compressed parts में); mobile data पर नहीं, Wi-Fi पर खोलें — browser फिर cache कर लेता है।"),
            ("बहुत बड़ी images:", "50+ megapixel files और कई layers mobile पर भारी पड़ सकते हैं; desktop पर बेहतर चलता है।"),
            ("PSD compatibility:", "आम layers, masks, styles और type ठीक round-trip करते हैं, पर Photoshop के कुछ rare effects हर हाल में 1:1 नहीं होंगे — important file की copy रखें।"),
            ("Trademark:", "PhotoCraft का नाम और logo ArtCraft Team के trademark हैं; यह साइट उनका official channel नहीं है।"),
        ],
        "faqs": [
            ("क्या PhotoCraft पूरी तरह free है?", "हाँ। यह open-source app है और इस साइट पर खोलने के लिए कोई fee, signup या daily limit नहीं है।"),
            ("क्या मेरी photo किसी server पर जाती है?", "नहीं। सारी processing browser के अंदर होती है, file device से बाहर नहीं जाती।"),
            ("क्या PSD file खुलती है?", "हाँ, PSD open और save दोनों होते हैं — layers, masks, layer styles और type layers के साथ।"),
            ("क्या यह mobile पर चलता है?", "चलता है, पर छोटी screen पर layers और masks संभालना मुश्किल होता है — desktop/laptop पर अनुभव बेहतर है।"),
            ("क्या इसमें RAW support है?", "यह build आम formats (JPG, PNG, और PSD project files) पर केंद्रित है; camera RAW के लिए पहले JPG/TIFF में convert करना आसान रहेगा।"),
            ("इस पेज पर ads क्यों हैं?", "साइट के content और hosting का खर्च ads से निकलता है। App के अंदर कोई ad नहीं है — वह पूरी तरह साफ़ editor है।"),
        ],
        "siblings": True,
    },
    {
        "slug": "wordcraft",
        "name": "WordCraft",
        "version": "0.19.1",
        "kind": "word processor",
        "tag": "Documents",
        "parent": ("Home", "/"),
        "title": "WordCraft — Browser में चलने वाला Free Open-Source Word Processor",
        "desc": "WordCraft एक free open-source word processor है जो browser में चलता है — styles, tables, track changes, references, mail merge और .docx support। कोई upload नहीं।",
        "og_desc": "Ribbon, styles, tables, track changes, references और mail merge — .docx पढ़ें-लिखें, सब browser में, बिना upload। Open-source (MIT/Apache-2.0)।",
        "cover_alt": "WordCraft browser word processor — document page, formatting toolbar और style panel",
        "cover_note": "Document लिखो, format करो, .docx में save करो — सब browser में, file upload नहीं होती",
        "h1": "WordCraft — browser में चलने वाला free open-source word processor",
        "lede": """
      <p>Document लिखने के लिए आज भी एक भारी suite install करनी पड़ती है, और online editors में आपका draft उनके server पर रहता है। WordCraft तीसरा रास्ता देता है: पूरा word processor, ribbon और styles के साथ, जो <strong>आपके browser के अंदर</strong> चलता है और .docx सीधे खोलता-सेव करता है।</p>

      <p>यह app open-source है (pure Rust, WebAssembly) और इस साइट पर upstream के official web build के रूप में, बिना किसी बदलाव के hosted है।</p>

      <p><strong>छोटा जवाब:</strong> letter, assignment, report, resume या proposal — जिसमें headings, tables, page numbers और review comments चाहिए — वह सब WordCraft में बन सकता है, और file आपके device पर .docx के रूप में रहती है।</p>
""",
        "features": [
            ("Ribbon और styles:", "पहचाना हुआ layout — Home, Insert, Layout, References, Review; built-in style set, live gallery और style sets।"),
            ("Formatting:", "fonts, sizes, bold/italic/underline, highlight, colours, character spacing, Format Painter, Change Case।"),
            ("Paragraphs:", "alignment, indents (ruler पर drag), spacing, line spacing, tabs with leaders, borders और shading।"),
            ("Tables:", "grid से insert, merge/split, banded rows, borders, sort, formulas और text ↔ table conversion।"),
            ("Pages:", "margins, orientation, columns, section breaks, headers/footers, page numbers, watermark, page borders और line numbers।"),
            ("References:", "table of contents, footnotes/endnotes, citations (APA, MLA, Chicago, IEEE), captions, cross-references और index।"),
            ("Review:", "comments in margin, track changes, accept/reject, compare documents, spelling और grammar suggestions।"),
            ("Mail merge:", "CSV से merge fields, address block, greeting line, preview और finish to document; envelopes और labels।"),
            ("Objects:", "pictures (crop, recolour, brightness, background removal), shapes और text boxes with text wrapping।"),
            ("Files:", ".docx read/write, legacy .doc import, PDF export, और .odt, .rtf, .html, .md, .tex, .txt import/export।"),
            ("Views:", "print layout, web layout, draft, read mode, focus mode, zoom, dark mode और Navigation pane।"),
            ("Languages:", "interface कई भाषाओं में — English, 简体中文, 繁體中文 और more।"),
        ],
        "privacy": """
      <p>कहीं नहीं। WordCraft का पूरा engine WebAssembly में आपके browser में चलता है — typing, layout, spell check और .docx read/write सब local है। कोई account नहीं, कोई telemetry नहीं, कोई document upload नहीं।</p>

      <p>इसलिए offer letter, salary detail, client contract या personal draft जैसी files के लिए यह online editors से ज़्यादा सुरक्षित है: file आपके device से बाहर ही नहीं जाती।</p>
""",
        "steps": [
            ("WordCraft खोलें:", "ऊपर वाले button से editor खुलेगा; पहली बार engine download होने में थोड़ा समय लगता है।"),
            ("लिखें या .docx खोलें:", "खाली document से शुरू करें या अपनी .docx file चुनें — file browser में ही खुलती है।"),
            ("Save/Export करें:", ".docx में save करें या PDF export करके अपने device पर रख लें।"),
        ],
        "cautions": [
            ("पहली load भारी है:", "engine लगभग 71 MB का है (compression के बाद काफ़ी कम), इसलिए Wi-Fi पर एक बार खोलें — फिर browser cache से तेज़ खुलेगा।"),
            ("Complex layouts:", "बहुत भारी .docx (nested fields, exotic fonts) में spacing थोड़ा बदल सकता है — final file को एक बार desktop Word में भी खोलकर देख लें।"),
            ("Spell check languages:", "spelling/grammar सुझाव सीमित भाषाओं (English, Polish) के लिए हैं; Hindi के लिए अभी नहीं।"),
            ("Early stage:", "project सक्रिय development में है — बहुत लंबे documents में save करते रहें।"),
        ],
        "faqs": [
            ("क्या WordCraft free है?", "हाँ, open-source है और इस साइट पर खोलने के लिए कुछ नहीं देना पड़ता — न fee, न signup।"),
            ("क्या .docx file खुलती और सेव होती है?", "हाँ, .docx read और write दोनों; पुरानी .doc files सिर्फ़ import होती हैं।"),
            ("क्या document server पर जाता है?", "नहीं, पूरा काम browser में local होता है।"),
            ("क्या PDF बना सकते हैं?", "हाँ, PDF export built-in है।"),
            ("क्या mobile पर चलता है?", "चलता है, पर लंबा document लिखने के लिए keyboard और बड़ी screen वाला device बेहतर है।"),
            ("इस पेज पर ads क्यों हैं?", "साइट के content और hosting का खर्च ads से निकलता है; app के अंदर कोई ad नहीं है।"),
        ],
        "siblings": True,
    },
    {
        "slug": "gridcraft",
        "name": "GridCraft",
        "version": "0.20.0",
        "kind": "spreadsheet app",
        "tag": "Spreadsheets",
        "parent": ("Home", "/"),
        "title": "GridCraft — Browser में चलने वाला Free Open-Source Spreadsheet",
        "desc": "GridCraft एक free open-source spreadsheet है जो browser में चलता है — XLSX, 500+ formulas, tables, charts, pivot tables और conditional formatting, बिना upload।",
        "og_desc": "XLSX native, 500+ formulas, dynamic arrays, charts, tables और pivot tables — सब browser में, बिना upload और बिना subscription।",
        "cover_alt": "GridCraft browser spreadsheet — cell grid, formula bar और charts",
        "cover_note": "Sheet खोलो, formula लगाओ, chart बनाओ — file आपके device पर ही रहती है",
        "h1": "GridCraft — browser में चलने वाला free open-source spreadsheet",
        "lede": """
      <p>Excel जैसा काम करने के लिए आज या तो license खरीदना पड़ता है, या online sheet में पूरा data किसी और के server पर डालना पड़ता है। GridCraft दोनों की ज़रूरत खत्म करता है: पूरा spreadsheet app, formula bar और chart tools के साथ, जो <strong>आपके browser के अंदर</strong> चलता है।</p>

      <p>यह open-source है (pure Rust, WebAssembly) और इस साइट पर upstream के official web build के रूप में, बिना बदलाव के hosted है। XLSX इसका native format है, इसलिए जो file आप Excel में खोलते हैं वही यहाँ भी खुलती है।</p>

      <p><strong>छोटा जवाब:</strong> budget, attendance register, marksheet, quotation, stock list या sales report — formula और chart के साथ — GridCraft में बनाया और XLSX में सेव किया जा सकता है, बिना किसी subscription के।</p>
""",
        "features": [
            ("XLSX native:", "styles, themes, formulas, tables, conditional formats, validation, comments, hyperlinks, charts, pictures, sparklines, pivot tables और print settings round-trip करते हैं।"),
            ("500+ functions:", "worksheet functions के साथ LET, LAMBDA, MAP, REDUCE, SCAN, BYROW, BYCOL और MAKEARRAY।"),
            ("Dynamic arrays:", "spilling results और dependency-graph calculation engine — बदलाव पर सिर्फ़ ज़रूरी cells दोबारा calculate होती हैं।"),
            ("Familiar UI:", "ribbon, formula bar, Name Box, sheet tabs, fill handle, point-mode entry (coloured references) और Format Cells।"),
            ("Data tools:", "sort, AutoFilter, Flash Fill, data validation, subtotals, outlining और Paste Special।"),
            ("Tables और formats:", "structured table references, number-format language, conditional formatting और cell styles।"),
            ("Charts:", "native charts और in-cell sparklines, जो XLSX में सेव होते हैं।"),
            ("Pivot tables:", "summary tables बनाएँ और उन्हें workbook के साथ रखें।"),
            ("Other formats:", "CSV/TSV, legacy .xls (values, formulas, number formats), XLSB/ODS data import और in-cell pictures।"),
            ("Fast engine:", "copy-on-write workbooks, सस्ते undo snapshots और virtualised grid — बड़ी sheets भी smooth चलती हैं।"),
            ("Keyboard-first:", "shortcuts, range selection और formula editing जैसे desktop spreadsheet में होते हैं।"),
            ("No subscription:", "कोई licence server नहीं, कोई telemetry नहीं, कोई sign-in नहीं।"),
        ],
        "privacy": """
      <p>कहीं नहीं। GridCraft WebAssembly में चलता है — calculation, chart rendering और XLSX read/write सब आपके browser में होता है। कोई account नहीं, कोई upload नहीं, कोई tracking नहीं।</p>

      <p>Salary sheets, client quotations, stock और accounts जैसे data के लिए यह online sheets से ज़्यादा सुरक्षित है, क्योंकि file आपके device से बाहर नहीं जाती।</p>
""",
        "steps": [
            ("GridCraft खोलें:", "ऊपर वाले button से app खुलेगा; पहली बार engine download होता है।"),
            ("Sheet खोलें या नई बनाएँ:", "अपनी .xlsx file चुनें या खाली workbook से शुरू करें।"),
            ("काम करके save करें:", "formula और chart बनाएँ, फिर .xlsx में save करके अपने device पर रख लें।"),
        ],
        "cautions": [
            ("पहली load:", "engine लगभग 39 MB का है — Wi-Fi पर एक बार खोलें, फिर browser cache से तेज़ खुलेगा।"),
            ("Macros नहीं:", "VBA macros नहीं चलते; macro-wali workbook खुलेंगी पर उनका automation नहीं चलेगा।"),
            ("Legacy .xls:", ".xls से values, formulas और number formats आते हैं, पर formatting और objects नहीं।"),
            ("बहुत बड़ी files:", "लाखों rows वाली workbook mobile पर भारी पड़ेगी; desktop पर बेहतर चलती है।"),
        ],
        "faqs": [
            ("क्या GridCraft free है?", "हाँ, पूरी तरह open-source और इस साइट पर बिना किसी fee या signup के।"),
            ("क्या XLSX file खुलती है?", "हाँ, XLSX native format है — formula, table, chart और conditional formatting के साथ।"),
            ("क्या data server पर जाता है?", "नहीं, सारी calculation और file handling browser में local है।"),
            ("क्या pivot table बन सकती है?", "हाँ, pivot tables बनती हैं और workbook के साथ सेव होती हैं।"),
            ("क्या mobile पर चलता है?", "चलता है, पर बड़ी sheet edit करने के लिए desktop बेहतर है।"),
            ("इस पेज पर ads क्यों हैं?", "साइट के content और hosting का खर्च ads से निकलता है; app के अंदर कोई ad नहीं है।"),
        ],
        "siblings": True,
    },
    {
        "slug": "deckcraft",
        "name": "DeckCraft",
        "version": "0.20.0",
        "kind": "presentation editor",
        "tag": "Slides",
        "parent": ("Home", "/"),
        "title": "DeckCraft — Browser में चलने वाला Free Open-Source Presentation Maker",
        "desc": "DeckCraft एक free open-source presentation editor है जो browser में चलता है — themes, layouts, shapes, charts, animations और .pptx files, बिना upload।",
        "og_desc": "Slides, themes, shapes, charts, transitions और animations — .pptx खोलें-सेव करें, सब browser में, बिना upload। Open-source (MIT/Apache-2.0)।",
        "cover_alt": "DeckCraft browser presentation editor — slide frames, thumbnails और present mode",
        "cover_note": "Slides बनाओ, animation लगाओ, full screen present करो — file upload नहीं होती",
        "h1": "DeckCraft — browser में चलने वाला free open-source presentation editor",
        "lede": """
      <p>Presentation बनाने के लिए महँगा suite चाहिए या online slides जहाँ आपका deck उनके cloud में रहता है। DeckCraft एक तीसरा रास्ता है: slides, themes, charts और animations के साथ पूरा editor, जो <strong>आपके browser के अंदर</strong> चलता है और .pptx सीधे खोलता-सेव करता है।</p>

      <p>यह open-source है (pure Rust, WebAssembly) और इस साइट पर upstream के official web build के रूप में, बिना किसी बदलाव के hosted है।</p>

      <p><strong>छोटा जवाब:</strong> college seminar, office review, training deck या pitch — जिसमें master slides, charts, shapes और transitions चाहिए — वह सब DeckCraft में बन सकता है, और file .pptx के रूप में आपके device पर रहती है।</p>
""",
        "features": [
            ("Slide masters:", "eleven layouts, placeholders जो position और formatting inherit करते हैं, sections, custom slide sizes।"),
            ("Themes:", "आठ original themes, colour और font schemes, notes, comments और headers/footers।"),
            ("150+ shapes:", "adjust handles, connectors जो shapes से चिपके रहते हैं, freeform/curve/scribble tools और shape merge (union, combine, intersect, subtract)।"),
            ("Fills और effects:", "gradient, picture और pattern fills; outlines with dashes और arrowheads; shadows, glow, soft edges और reflections।"),
            ("Text:", "in-place editing, पूरा font और paragraph formatting, bullets, numbering, columns, autofit और vertical text।"),
            ("Content:", "pictures with crop और corrections, tables with styles, charts, SmartArt basics, audio और video।"),
            ("Present:", "full-screen slide show, presenter view, pen, rehearse timings और media playback।"),
            ("Animation:", "transitions (Morph सहित), entrance/emphasis/exit animations, motion paths और by-paragraph builds।"),
            ("Files:", ".pptx open/save, पुरानी .ppt/.pot/.pps import, PDF export (slides, notes, handouts), PNG/JPEG, animated GIF और outline।"),
            ("Slide sorter:", "सारे slides एक साथ, हर slide का transition नज़र आता है।"),
            ("Dark mode:", "presentation design करते समय आँखों के लिए आरामदायक dark interface।"),
            ("AutoRecover:", "unsaved काम tab में सुरक्षित रहता है।"),
        ],
        "privacy": """
      <p>कहीं नहीं। DeckCraft का पूरा engine browser में WebAssembly के रूप में चलता है — slide rendering, charts, animation और .pptx read/write सब local है। कोई account नहीं, कोई upload नहीं, कोई tracking नहीं।</p>

      <p>Client pitch, internal review या college project — किसी भी deck के लिए यह online slide tools से ज़्यादा सुरक्षित है, क्योंकि file आपके device से बाहर नहीं जाती।</p>
""",
        "steps": [
            ("DeckCraft खोलें:", "ऊपर वाले button से editor खुलेगा; पहली बार engine download होता है।"),
            ("Deck बनाएँ या .pptx खोलें:", "theme चुनकर नए slides बनाएँ, या अपनी .pptx file खोलें।"),
            ("Save/Export करें:", ".pptx में save करें, PDF/PNG export करें, या सीधे full screen present करें।"),
        ],
        "cautions": [
            ("Alpha stage:", "project अभी early development में है — presentation से पहले अपना deck एक बार पूरा चला कर देख लें।"),
            ("पहली load:", "engine लगभग 39 MB का है; Wi-Fi पर एक बार खोलें, फिर browser cache से तेज़ खुलेगा।"),
            ("Preferences:", "web build हर visit पर preferences नहीं रखता — अपना काम .pptx में save करते रहें।"),
            ("Complex templates:", "दूसरे software के भारी templates में fonts और effects थोड़े बदल सकते हैं; important deck को PDF में भी export कर लें।"),
        ],
        "faqs": [
            ("क्या DeckCraft free है?", "हाँ, open-source है और इस साइट पर खोलने के लिए कुछ नहीं देना पड़ता।"),
            ("क्या .pptx खुलती और सेव होती है?", "हाँ, .pptx open और save दोनों; .ppt/.pot/.pps सिर्फ़ import होती हैं।"),
            ("क्या slides offline चलेंगी?", "App एक बार load होने के बाद internet के बिना भी चलता है — full screen show भी।"),
            ("क्या PDF export मिलता है?", "हाँ, slides, notes pages और handouts का PDF बनता है, selectable text के साथ।"),
            ("क्या mobile पर चलता है?", "चलता है, पर slides design करने के लिए desktop/laptop बेहतर है।"),
            ("इस पेज पर ads क्यों हैं?", "साइट के content और hosting का खर्च ads से निकलता है; app के अंदर कोई ad नहीं है।"),
        ],
        "siblings": True,
    },
    {
        "slug": "cadcraft",
        "name": "CADCraft",
        "version": "0.21.0",
        "kind": "CAD app",
        "tag": "CAD",
        "parent": ("Home", "/"),
        "title": "CADCraft — Browser में चलने वाला Free Open-Source CAD Software",
        "desc": "CADCraft एक free open-source 2D CAD app है जो browser में चलता है — command line, object snaps, layers, dimensions, hatches, blocks और DXF files।",
        "og_desc": "Command line, object snaps, layers, dimensions, hatches, blocks और DXF — सब browser में, बिना upload और बिना license।",
        "cover_alt": "CADCraft browser CAD app — blueprint drawing, dimension lines और drafter tools",
        "cover_note": "Drawing बनाओ, dimension लगाओ, DXF में save करो — सब browser में, file upload नहीं होती",
        "h1": "CADCraft — browser में चलने वाला free open-source CAD software",
        "lede": """
      <p>CAD software की सबसे बड़ी अड़चन license है — सीखने के लिए, छोटे site plan के लिए या student project के लिए भारी subscription लेना महँगा पड़ता है। CADCraft एक open-source विकल्प है: command line, object snaps, layers और dimensions के साथ 2D drafting, जो <strong>आपके browser के अंदर</strong> चलता है।</p>

      <p>यह open-source है (pure Rust, WebAssembly) और इस साइट पर upstream के official web build के रूप में, बिना किसी बदलाव के hosted है। AutoCAD वाला workflow जानने वालों को commands और aliases पहचाने हुए लगेंगे।</p>

      <p><strong>छोटा जवाब:</strong> floor plan, site layout, furniture detail, electrical layout या mechanical part — DXF में बनाने और सेव करने के लिए CADCraft काफ़ी है, बिना किसी license के।</p>
""",
        "features": [
            ("Command line:", "prompts with keywords, history, AutoComplete, aliases, <code>@dx,dy</code> और <code>@d&lt;a</code> relative input, direct distance entry और repeat commands।"),
            ("Draw:", "LINE, PLINE (arcs, widths), CIRCLE, ARC, RECTANG, POLYGON, ELLIPSE, SPLINE, POINT, XLINE, RAY, DONUT, TEXT, MTEXT।"),
            ("Modify:", "ERASE, MOVE, COPY, ROTATE, SCALE, MIRROR, STRETCH, OFFSET, TRIM, EXTEND, FILLET, CHAMFER, BREAK, JOIN, EXPLODE, ARRAY और OVERKILL।"),
            ("Precision:", "object snaps — endpoint, midpoint, center, quadrant, intersection, perpendicular, tangent, nearest और more।"),
            ("Layers:", "Layer Properties Manager (on/off, freeze, lock, plot, colour, linetype) और isolate/freeze/match tools।"),
            ("Annotation:", "सारे dimension commands, DIMSTYLE variables, associative dimensions, MLEADER, TABLE और TrueType fonts।"),
            ("Hatch और blocks:", "pick-point hatch with islands, pattern/solid/gradient fills, BLOCK/INSERT, attributes और nested blocks।"),
            ("Files:", "DXF read (R12–2018, binary भी) और write (2000–2018); DWG read (acadrust library के ज़रिए)।"),
            ("Layouts और plotting:", "paper-space layouts, viewports with scale और layer freeze, page setups, PLOT और EXPORTPDF।"),
            ("Parametric:", "geometric और dimensional constraints, PARAMETERS with expressions — हर edit के बाद constraints दोबारा solve होते हैं।"),
            ("Grips:", "hot grips से Stretch, Move, Rotate, Scale और Mirror।"),
            ("Languages:", "interface English, Spanish, German, French, Portuguese, Russian, Ukrainian और more में।"),
        ],
        "privacy": """
      <p>कहीं नहीं। CADCraft browser में WebAssembly के रूप में चलता है — drawing render करना, geometry solve करना और DXF read/write सब आपके device पर होता है। कोई account नहीं, कोई upload नहीं, कोई telemetry नहीं।</p>

      <p>Client drawings, site plans या proprietary layouts के लिए यह खास तरह से उपयोगी है: काम किसी cloud पर नहीं जाता।</p>
""",
        "steps": [
            ("CADCraft खोलें:", "ऊपर वाले button से app खुलेगा; पहली बार engine download होता है।"),
            ("Drawing बनाएँ या DXF खोलें:", "command line में <code>LINE</code> जैसे commands टाइप करें, या अपनी DXF file खोलें।"),
            ("Save/Plot करें:", "DXF में save करें या EXPORTPDF से print-ready PDF बनाएँ।"),
        ],
        "cautions": [
            ("Early development:", "project तेज़ी से बन रहा है — जटिल drawings में कुछ commands अभी पूरे नहीं हैं; काम बीच-बीच में save करें।"),
            ("पहली load:", "engine लगभग 48 MB का है; Wi-Fi पर एक बार खोलें, फिर cache से तेज़ खुलेगा।"),
            ("DWG:", "DWG पढ़ा जा सकता है, पर लिखने के लिए DXF चुनें — सबसे सुरक्षित round-trip DXF का है।"),
            ("3D:", "यह build 2D drafting पर केंद्रित है; 3D modelling अभी रोडमैप पर है।"),
        ],
        "faqs": [
            ("क्या CADCraft free है?", "हाँ, open-source है और इस साइट पर खोलने के लिए कोई license, fee या signup नहीं है।"),
            ("क्या DXF file खुलती है?", "हाँ, DXF R12–2018 (binary भी) पढ़ी जाती है और 2000–2018 में लिखी जाती है।"),
            ("क्या DWG support है?", "DWG पढ़ने की सुविधा है; लिखने के लिए DXF इस्तेमाल करें।"),
            ("क्या drawing server पर जाती है?", "नहीं, सारा काम browser में local होता है।"),
            ("क्या mobile पर चलता है?", "चलता है, पर command line और precision snaps के लिए keyboard-mouse वाला desktop ही सही है।"),
            ("इस पेज पर ads क्यों हैं?", "साइट के content और hosting का खर्च ads से निकलता है; app के अंदर कोई ad नहीं है।"),
        ],
        "siblings": True,
    },
]

SUITE = [
    ("pdfcraft", "PdfCraft", "PDF editor"),
    ("photocraft", "PhotoCraft", "photo editor"),
    ("wordcraft", "WordCraft", "word processor"),
    ("gridcraft", "GridCraft", "spreadsheet"),
    ("deckcraft", "DeckCraft", "presentation editor"),
    ("cadcraft", "CADCraft", "CAD app"),
]

PAGE = Template(r"""<!doctype html>
<html lang="hi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>$title | VK Tech Learn</title>
<meta name="description" content="$desc">
<link rel="canonical" href="$site/$slug.html">
<meta property="og:type" content="article">
<meta property="og:site_name" content="VK Tech Learn">
<meta property="og:locale" content="hi_IN">
<meta property="og:title" content="$title">
<meta property="og:description" content="$og_desc">
<meta property="og:url" content="$site/$slug.html">
<meta property="og:image" content="$site/img/$slug-cover.jpg">
<meta property="og:image:alt" content="$cover_alt">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="$title">
<meta name="twitter:description" content="$og_desc">
<meta name="twitter:image" content="$site/img/$slug-cover.jpg">
<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"Article","headline":"$title","description":"$desc","inLanguage":"hi","mainEntityOfPage":{"@type":"WebPage","@id":"$site/$slug.html"},"author":{"@type":"Person","name":"$author","url":"$site/about.html"},"publisher":{"@type":"Organization","name":"VK Tech Learn","url":"$site/"},"url":"$site/$slug.html","image":[{"@type":"ImageObject","url":"$site/img/$slug-cover.jpg"}],"datePublished":"${date_iso}T20:30:00+05:30","dateModified":"${date_iso}T20:30:00+05:30"},{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"$site/"},{"@type":"ListItem","position":2,"name":"$parent_name","item":"$site$parent_path"},{"@type":"ListItem","position":3,"name":"$name","item":"$site/$slug.html"}]}]}</script>
<link rel="icon" type="image/png" href="/img/favicon.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Mukta:wght@400;500;600;700&family=Sora:wght@600;700&family=Orbitron:wght@700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/post.min.css">
<style>
.cta-row { display: flex; flex-wrap: wrap; gap: .7rem; margin: 1.2rem 0 .4rem; }
.cta-row a { display: inline-block; padding: .65rem 1.1rem; border-radius: 999px; text-decoration: none; font-weight: 600; font-size: .95rem; }
.cta-main { background: linear-gradient(90deg, #00d5ff, #00a2ff); color: #04121d; }
.cta-alt { border: 1px solid var(--line); color: var(--text); }
.credit { margin-top: 1.4rem; padding: .8rem 1rem; border: 1px solid var(--line); border-left: 3px solid var(--cyan); border-radius: 0 10px 10px 0; background: rgba(0, 229, 255, .05); font-size: .88rem; color: var(--muted); }
.credit a { color: var(--cyan); }
.feature-list { columns: 2; column-gap: 1.6rem; }
.suite { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: .6rem; margin: 1rem 0 0; padding: 0; list-style: none; }
.suite li { border: 1px solid var(--line); border-radius: 10px; padding: .6rem .8rem; font-size: .9rem; }
.suite li a { font-weight: 600; }
.suite li span { display: block; color: var(--muted); font-size: .78rem; }
@media (max-width: 620px) { .feature-list { columns: 1; } }
</style>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=$publisher"
     crossorigin="anonymous"></script>
</head>
<body>
<header class="post-head">
  <div class="wrap">
    <a class="brand" href="/">VK <span>TECH</span> LEARN</a>
    <a class="back" href="$parent_path">&larr; $parent_name</a>
  </div>
</header>

<main class="post">
  <div class="wrap">
    <div class="meta">
      <span class="tag">$tag</span><span class="tag">Free Tool</span>
      <time datetime="$date_iso">$date_human</time>
      <span class="author" style="color: var(--muted); font-size: .78rem;">by $author</span>
    </div>

    <h1 class="post-title">$h1</h1>

    <figure class="post-hero">
      <img src="/img/$slug-cover.jpg" alt="$cover_alt" width="1392" height="752" loading="eager" decoding="async" fetchpriority="high">
      <figcaption>$cover_note</figcaption>
    </figure>

    <article class="post-body">
$lede

      <div class="cta-row">
        <a class="cta-main" href="/$slug/" target="_blank" rel="noopener">$name खोलें →</a>
        <a class="cta-alt" href="/ai-tools.html">बाकी free tools देखें</a>
      </div>

      <h2>$name में क्या-क्या मिलता है</h2>

      <ul class="feature-list">
$features
      </ul>

      <h2>Privacy — file कहाँ जाती है?</h2>
$privacy

      <h2>कैसे इस्तेमाल करें — 3 स्टेप</h2>

      <ol>
$steps
      </ol>

      <h2>किन बातों का ध्यान रखें</h2>

      <ul>
$cautions
      </ul>

      <h2>License और credit</h2>

      <p>$name open-source project है और हमने इसे upstream के official browser build के रूप में, बिना किसी बदलाव के host किया है। App का code <b>MIT OR Apache-2.0</b> license के तहत है और copyright ArtCraft Team तथा $name contributors के पास है। App folder में पूरी attribution list और third-party licenses रखी हैं।</p>

      <div class="credit">
        <p><b>$name v$version</b> — open-source $kind, MIT/Apache-2.0, © ArtCraft Team</p>
        <p>License: $license_links</p>
        <p>App में हमने कोई बदलाव नहीं किया — जो build upstream release करता है, वही यहाँ चलता है।</p>
      </div>

      <h2>अक्सर पूछे जाने वाले सवाल</h2>

$faqs

      <div class="cta-row">
        <a class="cta-main" href="/$slug/" target="_blank" rel="noopener">$name खोलें →</a>
        <a class="cta-alt" href="/pdfcraft.html">PdfCraft</a>
      </div>

      <h2>बाकी Craft tools भी free हैं</h2>

      <p>ये सब एक ही परिवार (ArtCraft) के open-source apps हैं और इस साइट पर बिना बदलाव के hosted हैं — हर एक का अपना पूरा editor, वही privacy नियम।</p>

      <ul class="suite">
$suite
      </ul>

      <div class="author-box" style="margin-top:1.4rem;padding:.9rem 1rem;border:1px solid var(--line);border-radius:12px;background:rgba(0,229,255,.05);font-size:.9rem">
        <p style="margin:.3rem 0"><strong>By $author</strong> — VK Tech Learn पर computer, AI और free tools की guides Hinglish में।</p>
        <p style="margin:.3rem 0;color:var(--muted);font-size:.85rem">$name एक third-party open-source project है; इस साइट का इसके developers से कोई official संबंध नहीं है। License के अनुसार credit और license links दिए गए हैं।</p>
      </div>
    </article>

    <div class="post-foot">
      <a href="/">&larr; Home</a>
      <a href="/ai-tools.html">AI tools</a>
      <a href="/pdf/">PDF tools</a>
      <a href="/$slug/" target="_blank" rel="noopener">$name खोलें</a>
    </div>
  </div>
</main>

<footer class="site-foot">
  <div class="wrap">&copy; 2026 VK Tech Learn &middot; All rights reserved &middot; <a href="/">vktechlearn</a></div>
</footer>
</body>
</html>
""")


def licence_links(slug):
    attr = "ATTRIBUTION.md" if os.path.exists(os.path.join(ROOT, slug, "ATTRIBUTION.md")) else "README.md"
    attr_label = "Attribution" if attr == "ATTRIBUTION.md" else "Attribution (README)"
    return (
        f'<a href="/{slug}/LICENSE-MIT">MIT</a> · '
        f'<a href="/{slug}/LICENSE-APACHE">Apache-2.0</a> · '
        f'<a href="/{slug}/NOTICE">NOTICE</a> · '
        f'<a href="/{slug}/{attr}">{attr_label}</a> · '
        f'<a href="https://github.com/storytold/{slug}" target="_blank" rel="noopener nofollow">Upstream source</a>'
    )


def suite_list(current):
    rows = []
    for slug, name, kind in SUITE:
        if slug == current:
            continue
        rows.append(
            f'        <li><a href="/{slug}.html">{name}</a><span>open-source {kind}</span></li>'
        )
    return "\n".join(rows)


def build(tool):
    features = "\n".join(f"        <li><b>{head}</b> {body}</li>" for head, body in tool["features"])
    steps = "\n".join(f"        <li><b>{head}</b> {body}</li>" for head, body in tool["steps"])
    cautions = "\n".join(f"        <li><b>{head}</b> {body}</li>" for head, body in tool["cautions"])
    faqs = "\n".join(
        f'      <h3>{html.escape(question)}</h3>\n      <p>{answer}</p>' for question, answer in tool["faqs"]
    )
    parent_name, parent_path = tool["parent"]
    page = PAGE.substitute(
        slug=tool["slug"],
        name=tool["name"],
        version=tool["version"],
        kind=tool["kind"],
        tag=tool["tag"],
        title=tool["title"],
        desc=html.escape(tool["desc"], quote=True),
        og_desc=html.escape(tool["og_desc"], quote=True),
        h1=tool["h1"],
        cover_alt=html.escape(tool["cover_alt"], quote=True),
        cover_note=tool["cover_note"],
        lede=tool["lede"].rstrip(),
        features=features,
        privacy=tool["privacy"].rstrip(),
        steps=steps,
        cautions=cautions,
        faqs=faqs,
        suite=suite_list(tool["slug"]),
        license_links=licence_links(tool["slug"]),
        parent_name=parent_name,
        parent_path=parent_path,
        site=SITE,
        author=AUTHOR,
        date_iso=DATE_ISO,
        date_human=DATE_HUMAN,
        publisher=PUBLISHER,
    )
    out = os.path.join(ROOT, tool["slug"] + ".html")
    with open(out, "w", encoding="utf-8") as handle:
        handle.write(page)
    return out, len(page.split())


def main():
    for tool in TOOLS:
        path, words = build(tool)
        print(f"wrote {os.path.relpath(path, ROOT)} ({words} words)")


if __name__ == "__main__":
    main()
