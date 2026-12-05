#!/usr/bin/env python3
"""Builds the Prayer Chants lesson from tools/data/PRC-001.json.

Writes into PRC-001/ in the repository checkout:
  index.html                          reading page (also the page embedded in the Satsang Study lesson)
  Vedanta_NZ_Prayer_Chants.pdf        desktop deck, landscape 16:9, one prayer per page
  Vedanta_NZ_Prayer_Chants_Mobile.pdf portrait for phones, larger Sanskrit
  CORRECTIONS.md                      what changed against the version first published (audit trail)

Usage:  python3 tools/make_prayers.py --repo /home/claude/satsangs --fonts /tmp/prcfonts/node_modules/@fontsource
The PDFs need Chrome (google-chrome) and the playwright Python package, plus the Noto font files from npm
(@fontsource/noto-serif, noto-sans, noto-serif-devanagari, noto-sans-devanagari). Use --no-pdf to skip them.
"""
import argparse, html, json, os, sys

MAROON, GOLD, CREAM = "#6B1414", "#9C6B14", "#FBF5EA"
BASE = "https://ramakrishna-vedanta-centre-nz.github.io/satsangs/PRC-001/"
e = html.escape


def nb(t):
    """Keep each danda or bar on the line of the word before it."""
    return t.replace(" \u0964", "\u00a0\u0964").replace(" \u0965", "\u00a0\u0965").replace(" |", "\u00a0|")


def check(d):
    errs = []
    P = d["prayers"]
    if len(P) != 26:
        errs.append("expected 26 prayers, got %d" % len(P))
    for p in P:
        if len(p["sa"]) != len(p["tr"]):
            errs.append("slide %s: Sanskrit and transliteration line counts differ" % p["slide"])
        for k in ("meaning", "name", "deity"):
            if "—" in p[k] or "–" in p[k]:
                errs.append("slide %s: dash in %s" % (p["slide"], k))
    if errs:
        sys.exit("CHECK FAILED:\n" + "\n".join(errs))


def fonts_css(fonts_dir):
    """@font-face rules pointing at local woff2 files (used for the PDFs only)."""
    out = []
    def face(pkg, fam, file, weight, style="normal", rng=""):
        path = os.path.join(fonts_dir, pkg, "files", file)
        if os.path.exists(path):
            out.append("@font-face{font-family:'%s';font-style:%s;font-weight:%s;src:url('file://%s') format('woff2');%s}"
                       % (fam, style, weight, path, rng))
    for w in (400, 600, 700):
        for st in ("normal", "italic"):
            face("noto-serif", "Noto Serif", "noto-serif-latin-%d-%s.woff2" % (w, st), w, st)
            face("noto-serif", "Noto Serif", "noto-serif-latin-ext-%d-%s.woff2" % (w, st), w, st)
    for w in (400, 600, 700):
        face("noto-sans", "Noto Sans", "noto-sans-latin-%d-normal.woff2" % w, w)
        face("noto-sans", "Noto Sans", "noto-sans-latin-ext-%d-normal.woff2" % w, w)
    for w in (400, 600, 700):
        face("noto-serif-devanagari", "Noto Serif Devanagari", "noto-serif-devanagari-devanagari-%d-normal.woff2" % w, w)
        face("noto-sans-devanagari", "Noto Sans Devanagari", "noto-sans-devanagari-devanagari-%d-normal.woff2" % w, w)
    return "\n".join(out)


WEB_FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif:ital,wght@0,400..700;1,400..700'
             '&family=Noto+Sans:wght@400..700&family=Noto+Serif+Devanagari:wght@400..700&family=Noto+Sans+Devanagari:wght@400..700&display=swap">')


def card(p):
    sa = "<br>".join(nb(e(x)) for x in p["sa"])
    tr = "<br>".join(nb(e(x)) for x in p["tr"])
    return ('<article class="pc" id="p%s">'
            '<div class="tag"><span>%s</span><b>%s</b></div>'
            '<p class="sa" lang="sa">%s</p><p class="tr">%s</p>'
            '<p class="mean"><b>Meaning.</b> %s</p>'
            '<p class="src">%s: %s</p></article>'
            % (p["slide"], e(p["kind"]), e(p["deity"]), sa, tr, e(p["meaning"]), e(p["code"]), e(p["name"])))


READING_CSS = """
*{box-sizing:border-box;margin:0}
html{-webkit-text-size-adjust:100%%}
body{background:%(cream)s;color:#2b1a12;font-family:'Noto Sans',Arial,sans-serif;font-size:15px;line-height:1.75}
.wrap{max-width:760px;margin:0 auto;padding:18px 16px 60px}
header.hero{background:%(maroon)s;color:%(cream)s;border-radius:16px;padding:26px 22px;text-align:center}
header.hero img{height:54px;margin-bottom:10px}
header.hero h1{font-family:'Noto Serif',Georgia,serif;font-size:28px;line-height:1.25}
header.hero p{font-size:14px;opacity:.92;margin-top:6px}
.dl{margin:18px 0;padding:16px;border:1.5px solid %(gold)s;border-radius:14px;background:#fff}
.dl h2{font-family:'Noto Serif',serif;font-size:21px;color:%(maroon)s;margin-bottom:4px}
.dl p{font-size:13.5px;line-height:1.7}
.btns{display:flex;gap:10px;flex-wrap:wrap;margin-top:12px}
.btns a{flex:1 1 220px;text-align:center;text-decoration:none;font-weight:600;font-size:14px;padding:12px 14px;border-radius:12px;background:%(maroon)s;color:%(cream)s}
.btns a span{display:block;font-weight:400;font-size:12.5px;opacity:.9}
.btns a.alt{background:%(gold)s}
.intro{margin:14px 0}
.intro p{margin-bottom:10px}
.quote{margin:18px 0;padding:16px 18px;border-left:4px solid %(gold)s;background:#fff;border-radius:0 12px 12px 0}
.quote small{display:block;font-size:11.5px;letter-spacing:.12em;text-transform:uppercase;color:%(gold)s;font-weight:700}
.quote p{font-family:'Noto Serif',serif;font-style:italic;font-size:15px;margin-top:4px}
.quote cite{display:block;font-size:12.5px;font-style:normal;margin-top:6px;color:#6b5a4a}
.toc{margin:16px 0;font-size:13.5px;line-height:1.9}
.toc a{color:%(maroon)s;text-decoration:none;white-space:nowrap;margin-right:4px}
.toc a:hover{text-decoration:underline}
.pc{background:#fff;border:1px solid #e4d6bd;border-radius:16px;padding:20px 18px;margin:16px 0;scroll-margin-top:12px}
.tag{display:flex;justify-content:space-between;align-items:baseline;gap:10px;border-bottom:1px solid #eadfca;padding-bottom:8px;margin-bottom:12px}
.tag span{font-size:11px;letter-spacing:.14em;color:%(gold)s;font-weight:700}
.tag b{font-family:'Noto Serif',serif;font-size:21px;color:%(maroon)s}
.sa{font-family:'Noto Serif Devanagari','Noto Sans Devanagari',serif;font-size:23px;line-height:1.9;color:%(maroon)s;text-align:center;margin:6px 0 12px}
.tr{font-family:'Noto Serif',Georgia,serif;font-style:italic;font-size:15px;line-height:1.8;text-align:center;color:#4a3426;margin-bottom:12px}
.mean{font-size:15px;line-height:1.75;background:#fbf5ea;border-radius:10px;padding:12px 14px}
.src{font-size:11.5px;color:#8a7763;margin-top:10px}
footer{text-align:center;font-size:12.5px;color:#8a7763;margin-top:30px}
@media(min-width:700px){.sa{font-size:28px}}
html.embed header.hero,html.embed .dl,html.embed footer{display:none}
html.embed .wrap{padding-top:6px}
@media print{.dl,.toc{display:none}.pc{break-inside:avoid}}
""" % dict(cream=CREAM, maroon=MAROON, gold=GOLD)


def reading_page(d):
    P = d["prayers"]
    toc = " ".join('<a href="#p%s">%s</a>' % (p["slide"], e(p["deity"] if p["deity"] not in ("The Lord", "Brahman") else p["name"].split(" (")[0]))
                   for p in P)
    q = d["quote"]
    return """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Prayer Chants | Ramakrishna Vedanta Centre NZ</title>
<meta name="description" content="The prayer chants of the Garland of Prayers, with Sanskrit, transliteration and meaning, and downloadable PDFs for desktop and mobile.">
<meta property="og:type" content="website"><meta property="og:title" content="Prayer Chants: Sanskrit, transliteration and meaning">
<meta property="og:description" content="Section 2 of the Garland of Prayers, Ramakrishna Vedanta Centre NZ. Read online or download the PDFs.">
<meta property="og:url" content="%(base)s">
%(fonts)s
<script>try{if(/[?&]embed=1/.test(location.search))document.documentElement.classList.add("embed")}catch(e){}</script>
<style>%(css)s</style></head><body><div class="wrap">
<header class="hero"><img src="../assets/vedantanz-logo.png" alt="Ramakrishna Vedanta Centre NZ"><h1>%(title)s</h1><p>%(sub)s</p></header>
<section class="dl"><h2>Download the prayer chants</h2>
<p>The same prayers as on this page, ready to open on a screen, print, or keep on your phone.</p>
<div class="btns"><a href="%(base)s%(pd)s" download>Desktop PDF<span>Landscape slides for screens, projecting and printing</span></a>
<a class="alt" href="%(base)s%(pm)s" download>Mobile PDF<span>Portrait pages with larger Sanskrit, for phones</span></a></div></section>
<section class="intro"><p>These are the prayer chants we sing and recite together at satsang and in class. Each prayer is given in three parts: the <b>Sanskrit</b> as it is chanted, the <b>transliteration</b> in Roman letters (the marks over and under the letters show how to pronounce them), and the <b>meaning</b> in plain English.</p>
<p>You do not need any background to begin. Chant slowly, a line at a time, and let the meaning rest in your mind as you sing. Over time the words become your own prayer.</p></section>
<section class="quote"><small>%(qhead)s</small><p>&ldquo;%(qtext)s&rdquo;</p><cite>%(qsrc)s</cite></section>
<nav class="toc" aria-label="Prayers">%(toc)s</nav>
%(cards)s
<footer>Ramakrishna Vedanta Centre NZ &middot; vedanta.nz</footer></div></body></html>""" % dict(
        base=BASE, fonts=WEB_FONTS, css=READING_CSS, title=e(d["title"]), sub=e(d["subtitle"]),
        pd=d["pdf"]["desktop"], pm=d["pdf"]["mobile"], qhead=e(q["head"]), qtext=e(q["text"]), qsrc=e(q["source"]),
        toc=toc, cards="\n".join(card(p) for p in P))


def deck_html(d, mode, fontcss):
    """mode 'desktop' (1600x900 landscape) or 'mobile' (430x932 portrait). Returns the HTML for printing."""
    P = d["prayers"]; q = d["quote"]
    desk = mode == "desktop"
    W, H = (1600, 900) if desk else (430, 932)
    sa0, tr0, me0 = (56, 30, 30) if desk else (33, 18, 17.5)
    css = fontcss + """
@page{size:%(W)dpx %(H)dpx;margin:0}
*{box-sizing:border-box;margin:0}
body{background:#fff;font-family:'Noto Sans',sans-serif;color:#2b1a12}
.pg{width:%(W)dpx;height:%(H)dpx;position:relative;overflow:hidden;page-break-after:always;background:%(cream)s;display:flex;flex-direction:column}
.band{background:%(maroon)s;color:%(cream)s;padding:%(bp)s;display:flex;justify-content:space-between;align-items:baseline}
.band span{letter-spacing:.16em;font-size:%(bs)spx;color:#f1d58a;font-weight:700}
.band b{font-family:'Noto Serif',serif;font-size:%(bd)spx}
.body{flex:1;display:flex;flex-direction:column;justify-content:center;align-items:center;padding:%(pp)s;text-align:center;min-height:0}
.sa{font-family:'Noto Serif Devanagari','Noto Sans Devanagari',serif;font-size:%(sa)spx;line-height:1.75;color:%(maroon)s;font-weight:600}
.tr{font-family:'Noto Serif',serif;font-style:italic;font-size:%(tr)spx;line-height:1.6;color:#4a3426;margin-top:%(g1)spx}
.mean{font-size:%(me)spx;line-height:1.55;margin-top:%(g2)spx;background:#fff;border:1.5px solid %(gold)s;border-radius:16px;padding:%(mp)s;text-align:left;color:#2b1a12}
.mean b{color:%(maroon)s}
.foot{padding:%(fp)s;display:flex;justify-content:space-between;font-size:%(fs)spx;color:#8a7763}
.cover{background:%(maroon)s;color:%(cream)s;align-items:center;justify-content:center;text-align:center;padding:40px}
.cover img{height:%(logo)spx;margin-bottom:28px}
.cover h1{font-family:'Noto Serif',serif;font-size:%(h1)spx;line-height:1.2}
.cover p{margin-top:14px;font-size:%(cp)spx;color:#f1d58a}
.cover .names{display:flex;gap:%(ng)spx;margin-top:34px;font-family:'Noto Serif',serif;font-size:%(cn)spx;flex-wrap:wrap;justify-content:center}
.qt{font-family:'Noto Serif',serif;font-style:italic;font-size:%(qs)spx;line-height:1.6;max-width:%(qw)spx}
.qh{letter-spacing:.16em;font-weight:700;color:%(gold)s;font-size:%(bs)spx;margin-bottom:18px}
.qs{margin-top:20px;font-size:%(me)spx;color:%(maroon)s;font-weight:600}
""" % dict(W=W, H=H, cream=CREAM, maroon=MAROON, gold=GOLD,
           bp="26px 56px" if desk else "16px 20px", bs=15 if desk else 11.5, bd=32 if desk else 22,
           pp="10px 90px" if desk else "10px 22px", sa=sa0, tr=tr0, g1=18 if desk else 12, g2=28 if desk else 16,
           me=me0, mp="18px 28px" if desk else "12px 14px", fp="14px 56px" if desk else "10px 20px", fs=14 if desk else 11.5,
           logo=110 if desk else 84, h1=64 if desk else 36, cp=26 if desk else 17, ng=60 if desk else 14, cn=30 if desk else 17,
           qs=40 if desk else 21, qw=1100 if desk else 360)
    pages = []
    logo = "file://" + os.path.join(d["_repo"], "assets", "vedantanz-logo.png")
    names = "<span>Swami Vivekananda</span><span>Sri Ramakrishna</span><span>Sri Sarada Devi</span>"
    if not desk:
        pages.append('<section class="pg cover"><img src="%s"><h1>Ramakrishna Vedanta Centre New Zealand</h1><p>Prayer Chants</p><p>For satsangs and class</p></section>' % logo)
    pages.append('<section class="pg cover"><img src="%s"><h1>Vedanta NZ Prayer Chants</h1><p>Salutations to the Holy Trio and the Divine</p><div class="names">%s</div></section>' % (logo, names))
    pages.append('<section class="pg"><div class="band"><span>SRI RAMAKRISHNA SAYS</span><b>The Great Secret</b></div><div class="body fit"><div class="qt">&ldquo;%s&rdquo;</div><div class="qs">%s</div></div><div class="foot"><span>Ramakrishna Vedanta Centre NZ</span><span>%s</span></div></section>'
                 % (e(q["text"]), e(q["source"]), "" if desk else "3 / 29"))
    total = 29 if not desk else 28
    for i, p in enumerate(P):
        n = (i + 4) if not desk else (i + 3)
        pages.append('<section class="pg"><div class="band"><span>%s</span><b>%s</b></div><div class="body fit"><div class="sa">%s</div><div class="tr">%s</div><div class="mean"><b>MEANING.</b> %s</div></div><div class="foot"><span>%s%s</span><span>%s</span></div></section>'
                     % (e(p["kind"]), e(p["deity"]), "<br>".join(nb(e(x)) for x in p["sa"]), "<br>".join(nb(e(x)) for x in p["tr"]),
                        e(p["meaning"]), e(p["code"]), ((": " + e(p["name"])) if desk else ""), ("%d / %d" % (n, total)) if not desk else str(n)))
    js = """
document.fonts.ready.then(()=>{
 document.querySelectorAll('.body.fit').forEach(b=>{
  const els=[...b.querySelectorAll('.sa,.tr,.mean,.qt,.qs')];
  els.forEach(el=>el.dataset.fs=parseFloat(getComputedStyle(el).fontSize));
  let k=1; while(b.scrollHeight>b.clientHeight+1&&k>0.45){k-=0.03;els.forEach(el=>el.style.fontSize=(el.dataset.fs*k)+'px');}
 });
 document.body.dataset.ready='1';
});"""
    return "<!doctype html><html lang='en'><head><meta charset='utf-8'><style>%s</style></head><body>%s<script>%s</script></body></html>" % (css, "".join(pages), js)


def corrections_md(d):
    out = ["# Prayer Chants: corrections log", "",
           "Each entry records what changed against the version first published (the Drive deck of 5 December 2026).",
           "The wording shown is the corrected text now in the lesson and PDFs. Entries marked SANSKRIT changed the Sanskrit or transliteration itself.", ""]
    for p in d["prayers"]:
        if not p["changes"]:
            continue
        out.append("## Slide %d, %s (%s)" % (p["slide"], p["deity"], p["code"]))
        for c in p["changes"]:
            out.append("- " + c)
        if p.get("was_sa"):
            out.append("- Was (Sanskrit): " + " ".join(p["was_sa"]))
            out.append("- Was (transliteration): " + " ".join(p["was_tr"]))
        out.append("- Was (meaning): " + p["was"] if p.get("was") else "")
        out.append("- Now (meaning): " + p["meaning"])
        out.append("")
    out.append("## Unchanged")
    out.append("Slides " + ", ".join(str(p["slide"]) for p in d["prayers"] if not p["changes"]) + ".")
    return "\n".join(x for x in out if x is not None) + "\n"


def make_pdfs(d, outdir, fontcss):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
        for mode, name in (("desktop", d["pdf"]["desktop"]), ("mobile", d["pdf"]["mobile"])):
            tmp = os.path.join(outdir, "_tmp_%s.html" % mode)
            open(tmp, "w", encoding="utf-8").write(deck_html(d, mode, fontcss))
            pg = br.new_page()
            pg.goto("file://" + tmp)
            pg.wait_for_function("document.body.dataset.ready==='1'")
            pg.pdf(path=os.path.join(outdir, name), prefer_css_page_size=True, print_background=True)
            pg.close(); os.remove(tmp)
            print("wrote", name)
        br.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--fonts", default="/tmp/prcfonts/node_modules/@fontsource")
    ap.add_argument("--no-pdf", action="store_true")
    a = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    d = json.load(open(os.path.join(here, "data", "PRC-001.json"), encoding="utf-8"))
    d["_repo"] = a.repo
    check(d)
    out = os.path.join(a.repo, "PRC-001"); os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(reading_page(d))
    open(os.path.join(out, "CORRECTIONS.md"), "w", encoding="utf-8").write(corrections_md(d))
    print("wrote index.html and CORRECTIONS.md")
    if not a.no_pdf:
        make_pdfs(d, out, fonts_css(a.fonts))
