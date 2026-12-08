"""Social share bar used by every post page (Hindi + English) and the homepage.

The bar is plain HTML with share-intent links, so it works without JavaScript.
The copy-link button is a small <button>; a single guarded script (inlined with
the bar) handles copying through the clipboard API with a textarea fallback.
"""
import html
from urllib.parse import quote

_ICONS = {
    "wa": (
        "WhatsApp",
        "M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15"
        "-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463"
        "-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606"
        ".134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52"
        "-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01"
        "-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875"
        " 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625"
        ".712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289"
        ".173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378"
        "l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26"
        "c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994"
        "c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0"
        "C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654"
        "a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893"
        "a11.821 11.821 0 00-3.48-8.413Z",
    ),
    "fb": (
        "Facebook",
        "M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854"
        "v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235"
        "v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385"
        "C19.612 23.027 24 18.062 24 12.073z",
    ),
    "x": (
        "X (Twitter)",
        "M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83"
        "L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z",
    ),
    "tg": (
        "Telegram",
        "M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0"
        "a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325"
        "c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23"
        "-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21"
        ".258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041"
        "-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008"
        "-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663"
        " 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z",
    ),
    "li": (
        "LinkedIn",
        "M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445"
        "-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85"
        " 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 01-2.063-2.065"
        " 2.064 2.064 0 112.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771"
        "C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227"
        " 24 22.271V1.729C24 .774 23.2 0 22.225 0z",
    ),
}

_COPY_ICON = (
    '<path d="M10 13a5 5 0 0 0 7.07 0l3-3a5 5 0 0 0-7.07-7.07l-1.5 1.5"/>'
    '<path d="M14 11a5 5 0 0 0-7.07 0l-3 3a5 5 0 0 0 7.07 7.07l1.5-1.5"/>'
)

_TEXT = {
    "hi": {
        "label": "यह पोस्ट शेयर करें",
        "copy": "लिंक कॉपी करें",
        "copied": "कॉपी हो गया",
        "site_label": "साइट शेयर करें",
        "site_copy": "साइट का लिंक कॉपी करें",
    },
    "en": {
        "label": "Share this post",
        "copy": "Copy link",
        "copied": "Copied!",
        "site_label": "Share this site",
        "site_copy": "Copy site link",
    },
}

_SCRIPT = """<script>
(function () {
  if (window.vkShareReady) return;
  window.vkShareReady = true;
  function fallbackCopy(url, done) {
    var ta = document.createElement("textarea");
    ta.value = url;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.top = "-1000px";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); done(); } catch (err) {}
    document.body.removeChild(ta);
  }
  document.addEventListener("click", function (e) {
    var btn = e.target.closest ? e.target.closest(".share-copy") : null;
    if (!btn) return;
    var url = btn.getAttribute("data-url") || location.href;
    var original = btn.getAttribute("aria-label") || "Copy link";
    var done = function () {
      btn.classList.add("copied");
      btn.setAttribute("aria-label", btn.getAttribute("data-copied") || "Copied");
      setTimeout(function () {
        btn.classList.remove("copied");
        btn.setAttribute("aria-label", original);
      }, 1800);
    };
    e.preventDefault();
    if (navigator.share) {
      navigator.share({ title: document.title, url: url }).then(done, function () {});
      return;
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(done, function () { fallbackCopy(url, done); });
    } else {
      fallbackCopy(url, done);
    }
  });
})();
</script>"""


def _icon(key):
    name, path = _ICONS[key]
    return (
        '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false">'
        f'<path d="{path}"></path></svg>'
    )


def block(url, title, lang="hi", label=None, site=False):
    """Return the share bar markup for `url`/`title` in the page language."""
    text = _TEXT.get(lang, _TEXT["hi"])
    u = quote(url, safe="")
    t = quote(title, safe="")
    label_text = label or (text["site_label"] if site else text["label"])
    copy_label = text["site_copy"] if site else text["copy"]
    buttons = [
        (
            "share-wa",
            f"https://wa.me/?text={t}%20{u}",
            f"WhatsApp {label_text}",
        ),
        (
            "share-fb",
            f"https://www.facebook.com/sharer/sharer.php?u={u}",
            f"Facebook {label_text}",
        ),
        (
            "share-x",
            f"https://x.com/intent/post?text={t}&url={u}",
            f"X (Twitter) {label_text}",
        ),
        (
            "share-tg",
            f"https://t.me/share/url?url={u}&text={t}",
            f"Telegram {label_text}",
        ),
        (
            "share-li",
            f"https://www.linkedin.com/sharing/share-offsite/?url={u}",
            f"LinkedIn {label_text}",
        ),
    ]
    keys = ("wa", "fb", "x", "tg", "li")
    links = []
    for (cls, href, aria), key in zip(buttons, keys):
        links.append(
            f'<a class="share-btn {cls}" href="{html.escape(href, quote=True)}" target="_blank" '
            f'rel="noopener nofollow" aria-label="{html.escape(aria)}" title="{html.escape(aria)}">'
            f"{_icon(key)}</a>"
        )
    links.append(
        f'<button class="share-btn share-copy" type="button" data-url="{html.escape(url, quote=True)}" '
        f'data-copied="{html.escape(text["copied"])}" aria-label="{html.escape(copy_label)}" '
        f'title="{html.escape(copy_label)}"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" '
        f'stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" '
        f'aria-hidden="true" focusable="false">{_COPY_ICON}</svg></button>'
    )
    return (
        '<div class="share-bar" role="group" aria-label="' + html.escape(label_text) + '">\n'
        f'      <span class="share-label">{html.escape(label_text)}</span>\n      '
        + "\n      ".join(links)
        + "\n    </div>\n    "
        + _SCRIPT
    )
