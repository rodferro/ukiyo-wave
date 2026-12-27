"""Static gallery site for GitHub Pages, built from images already in the repo.

  python tools/site.py            # writes site/ (git-ignored): index.html + img/
  python tools/site.py OUTDIR     # somewhere else

Nothing here renders: it only resizes docs/img with Pillow and reads the
params JSON written by tools/gallery.py, so CI needs Pillow and nothing else
(no Cairo, no ukiyo import). The page is one self-contained index.html
(inline CSS and JS, no external fonts, scripts or trackers).

Sources:
  docs/img/curated/NN_<comp>_s<seed>.jpg + .json   the plates (tools/gallery.py curated)
  docs/img/contact/{contact,aspects}_<comp>.jpg    Explore (tools/gallery.py contact)
  docs/img/sweeps/sweep_<key>.jpg                  Explore (tools/gallery.py sweeps)
  README.md                                        intro paragraph, Earlier galleries table
"""
import glob, html, json, os, re, shutil, subprocess, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "docs", "img")
REPO = "https://github.com/rodferro/ukiyo-wave"
THUMB, LARGE = 1000, 2000          # long side, px
COMPS = ["monumental", "turbulent", "ornamental", "atmospheric"]
# Shared with the studio. Layout has its own resolved caption above the switches.
CAPTION_MODELS = {"monumental": ("water", "sea"), "turbulent": ("water", "storm"),
                  "ornamental": ("water", "ornament"), "atmospheric": ("water",)}
# what tools/gallery.py contact() draws (keep in step with it)
CONTACT_NOTE = "seeds 1–12, flat colour proofs at 16:10"
ASPECT_NOTE = "seed 4 composed for 2:3, 1:1, 16:10 and 7:3: the frame changes the composition, not only the crop"
SWEEP_NOTE = "monumental seed 5, flat colour proofs"

E = html.escape


# ------------------------------------------------------------------ images
def web(src, out, rel, long_side, quality):
    """Resize src so its long side is at most long_side; returns (rel path, w, h)."""
    im = Image.open(src).convert("RGB")
    s = min(1.0, long_side / max(im.size))
    if s < 1:
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    path = os.path.join(out, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, quality=quality, optimize=True, progressive=True)
    return rel, im.width, im.height


def pair(src, out, name):
    t = web(src, out, f"img/thumb/{name}.jpg", THUMB, 82)
    l = web(src, out, f"img/large/{name}.jpg", LARGE, 86)
    return t, l


# ------------------------------------------------------------------ curated
def command(name, p, W, H):
    """The CLI command for a curated image: the seed plus whatever the
    gallery pinned (layout, palette); tests/test_site.py checks that it
    resolves to the params JSON exactly."""
    cmd = ["python -m ukiyo.cli", f"--comp {p['composition']}", f"--seed {p['seed']}"]
    if p.get("palette", "auto") != "auto":
        cmd.append(f"--palette {p['palette']}")
    if p.get("layout", "auto") not in ("auto", None):
        cmd.append(f"--set layout={p['layout']}")
    cmd += [f"-W {W} -H {H}", f"-o {name}.png"]
    return " ".join(cmd)


def curated(out):
    items = []
    for jpg in sorted(glob.glob(os.path.join(IMG, "curated", "*.jpg"))):
        name = os.path.splitext(os.path.basename(jpg))[0]
        p = json.load(open(os.path.splitext(jpg)[0] + ".json"))
        W, H = Image.open(jpg).size
        thumb, large = pair(jpg, out, name)
        comp = p["composition"]
        meta = [f"{p.get('palette_resolved', p.get('palette'))} palette"]
        if comp == "monumental" and p.get("layout_resolved"):
            pinned = p.get("layout", "auto") != "auto"
            meta.append(f"{p['layout_resolved']} layout" + (" (pinned)" if pinned else " (auto)"))
        # only the model switches that act on this composition
        meta += [f"{k} {p[k]}" for k in CAPTION_MODELS[comp] if k in p]
        items.append(dict(name=name, no=int(name[:2]), comp=comp, seed=p["seed"], W=W, H=H,
                          meta=meta, cmd=command(name, p, W, H), thumb=thumb, large=large,
                          params=f"docs/img/curated/{name}.json"))
    return items


# ------------------------------------------------------------------ explore
def explore(out):
    sheets, sweeps = [], []
    for comp in COMPS:
        for kind, note in (("contact", CONTACT_NOTE), ("aspects", ASPECT_NOTE)):
            src = os.path.join(IMG, "contact", f"{kind}_{comp}.jpg")
            if os.path.exists(src):
                t, l = pair(src, out, f"{kind}_{comp}")
                title = f"{comp.capitalize()}: " + ("twelve seeds" if kind == "contact" else "four frames")
                sheets.append(dict(title=title, note=note, thumb=t, large=l))
    for src in sorted(glob.glob(os.path.join(IMG, "sweeps", "sweep_*.jpg"))):
        key = os.path.basename(src)[6:-4]
        t, l = pair(src, out, f"sweep_{key}")
        sweeps.append(dict(title=key.replace("_", " "), note=f"{key}: {SWEEP_NOTE}", thumb=t, large=l))
    return sheets, sweeps


# ------------------------------------------------------------------ README
def readme():
    text = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    title = re.search(r"^# (.+)$", text, re.M).group(1).strip()
    body = text.split("\n", 1)[1].strip()
    # the intro is the first paragraph about the artwork: skip the image,
    # tile and gallery-link blocks (they link to github.io) and the note on
    # how this site is built (it names tools/site.py)
    intro = " ".join(next(q for q in body.split("\n\n")
                          if "github.io" not in q and "tools/site.py" not in q).split())
    sec = text.split("## Earlier galleries", 1)[1].split("\n## ", 1)[0]
    tags = []
    for line in sec.splitlines():
        m = re.match(r"\|\s*`(gallery-[\w-]+)`\s*\|\s*([^|]+?)\s*\|", line)
        if m:
            tags.append((m.group(1), m.group(2)))
    return title, intro, tags


def check_tags(tags):
    """Warn (locally) if the README table and the repo's gallery-* tags differ."""
    try:
        have = set(subprocess.run(["git", "tag", "-l", "gallery-*"], cwd=ROOT, capture_output=True,
                                  text=True, check=True).stdout.split())
    except Exception:
        return
    listed = {t for t, _ in tags}
    if have and have != listed:
        print("warning: README Earlier galleries vs git tags:",
              "missing", sorted(have - listed), "unknown", sorted(listed - have), file=sys.stderr)


def revision():
    sha = os.environ.get("GITHUB_SHA")
    if not sha:
        try:
            sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                                 text=True, check=True).stdout.strip()
        except Exception:
            return ""
    return sha[:7]


def md(s):
    """The little inline markdown the README table and intro use: `code`, **bold**, [text](url)."""
    s = E(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{m.group(2) if "://" in m.group(2) else REPO + "/blob/main/" + m.group(2)}">{m.group(1)}</a>', s)


# ------------------------------------------------------------------ page
CSS = """
:root{--paper:#efe9db;--paper2:#e6dfcd;--ink:#26231f;--muted:#6d665a;--rule:#cfc6b2;--indigo:#2d4560;--seal:#a8402f;
--serif:"Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Georgia,serif;
--mono:ui-monospace,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace}
*{box-sizing:border-box}
html{background:var(--paper);color:var(--ink);font:17px/1.6 var(--serif);-webkit-text-size-adjust:100%}
body{margin:0}
a{color:var(--indigo);text-underline-offset:.18em;text-decoration-thickness:1px}
a:hover{color:var(--seal)}
code{font:.82em/1.4 var(--mono);background:var(--paper2);padding:.05em .3em;border-radius:2px}
.wrap{max-width:1180px;margin:0 auto;padding:0 28px}
header{padding:72px 0 40px}
header .wrap{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:20px 40px}
h1{font-weight:400;font-size:2.1rem;line-height:1.15;letter-spacing:.01em;margin:0;display:flex;align-items:center;gap:.55em}
h1 .seal{display:inline-block;width:.62em;height:.62em;background:var(--seal);border-radius:1px;flex:none}
.sub{color:var(--muted);margin:.5em 0 0;font-style:italic}
nav a{color:var(--muted);text-decoration:none;margin-left:1.4em;font-size:.95rem}
nav a:first-child{margin-left:0}
nav a:hover{color:var(--ink)}
h2{font-weight:400;font-size:1.45rem;margin:0 0 .3em;letter-spacing:.01em}
h3{font-weight:400;font-size:1.1rem;margin:2.4em 0 .8em;color:var(--muted)}
section{padding:56px 0;border-top:1px solid var(--rule)}
section>.wrap>p.lede{color:var(--muted);max-width:44em;margin:0 0 2.2em}
.plates{list-style:none;margin:0;padding:0}
.plate{margin:0 0 96px}
.plate:last-child{margin-bottom:24px}
.plate a.view{display:block;width:fit-content;max-width:100%;margin:0 auto;line-height:0;cursor:zoom-in}
.plate img{display:block;max-width:100%;height:auto;max-height:84vh;width:auto;margin:0 auto;
box-shadow:0 1px 2px rgba(40,30,15,.12),0 6px 24px rgba(40,30,15,.10)}
.cap{display:grid;grid-template-columns:minmax(0,15em) minmax(0,1fr);gap:4px 32px;max-width:960px;margin:22px auto 0;font-size:.93rem}
.cap .t{font-size:1.02rem}
.cap .t .no{color:var(--seal);font-variant-numeric:tabular-nums;margin-right:.5em}
.cap .m{color:var(--muted)}
.cap .m span{white-space:nowrap}
.cap .m span:not(:last-child)::after{content:"·";margin:0 0 0 .5em;color:var(--rule)}
.cmd{grid-column:2;display:flex;gap:8px;align-items:flex-start;margin-top:4px}
.cmd code{display:block;flex:1;min-width:0;white-space:pre-wrap;padding:.5em .7em;background:var(--paper2);font-size:.78rem;color:#3d382f}
.cmd button,.lb button{font:inherit;font-size:.8rem;color:var(--muted);background:none;border:1px solid var(--rule);border-radius:2px;padding:.35em .6em;cursor:pointer}
.cmd button:hover{color:var(--ink);border-color:var(--muted)}
.exact{grid-column:2;color:var(--muted);font-size:.82rem}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,var(--min,420px)),1fr));gap:40px 32px;margin:0;padding:0;list-style:none}
.grid.small{--min:300px}
.grid figure{margin:0}
.grid a{display:block;line-height:0;cursor:zoom-in}
.grid img{width:100%;height:auto;display:block;box-shadow:0 1px 2px rgba(40,30,15,.12)}
.grid figcaption{margin-top:10px;font-size:.9rem}
.grid figcaption .n{display:block;color:var(--muted);font-size:.84rem}
.tags{list-style:none;padding:0;margin:0;max-width:52em}
.tags li{display:grid;grid-template-columns:12em 1fr;gap:16px;padding:12px 0;border-bottom:1px solid var(--rule)}
.tags li:first-child{border-top:1px solid var(--rule)}
.tags a{font-family:var(--mono);font-size:.85rem}
.about p{max-width:40em}
footer{padding:40px 0 64px;color:var(--muted);font-size:.85rem;border-top:1px solid var(--rule)}
.lb{position:fixed;inset:0;z-index:10;background:var(--paper);display:none;flex-direction:column}
.lb.open{display:flex}
.lb .stage{flex:1;min-height:0;display:flex;align-items:center;justify-content:center;padding:16px 64px 0}
.lb img{max-width:100%;max-height:100%;object-fit:contain;box-shadow:0 6px 30px rgba(40,30,15,.18)}
.lb .bar{display:flex;align-items:center;gap:16px;padding:14px 20px 18px;font-size:.9rem}
.lb .bar p{margin:0;flex:1;min-width:0;color:var(--muted)}
.lb .bar p b{font-weight:400;color:var(--ink)}
.lb .side{position:absolute;top:50%;transform:translateY(-50%);border:none;font-size:1.8rem;line-height:1;padding:.4em .5em;color:var(--muted)}
.lb .prev{left:8px}.lb .next{right:8px}
.lb .side:hover,.lb .close:hover{color:var(--ink)}
.lb .close{font-size:.9rem}
:focus-visible{outline:2px solid var(--indigo);outline-offset:3px}
@media (max-width:720px){
html{font-size:16px}
.wrap{padding:0 18px}
header{padding:44px 0 24px}
h1{font-size:1.6rem}
nav a{margin-left:1em}
section{padding:40px 0}
.plate{margin-bottom:64px}
.plate img{max-height:none}
.cap{grid-template-columns:minmax(0,1fr);gap:2px}
.cmd,.exact{grid-column:1}
.tags li{grid-template-columns:minmax(0,1fr);gap:2px}
.lb .stage{padding:8px 0 0}
.lb .side{font-size:1.5rem;padding:.35em .45em;background:rgba(239,233,219,.85)}
.lb .prev{left:0}.lb .next{right:0}
}
@media (prefers-reduced-motion:no-preference){.plate img,.grid img{transition:opacity .3s}}
"""

JS = """
(function(){
var lb=document.getElementById('lb'),im=lb.querySelector('img'),cap=lb.querySelector('.bar p'),
    links=[],group=[],i=0,back=null,x0=null;
document.querySelectorAll('a[data-lb]').forEach(function(a){
  links.push(a);
  a.addEventListener('click',function(e){
    if(e.metaKey||e.ctrlKey||e.shiftKey||e.button)return;
    e.preventDefault();
    group=links.filter(function(b){return b.dataset.lb===a.dataset.lb});
    back=a;show(group.indexOf(a));lb.classList.add('open');document.body.style.overflow='hidden';
    lb.querySelector('.close').focus();
  });
});
function show(k){
  i=(k+group.length)%group.length;var a=group[i];
  im.src=a.href;im.alt=a.querySelector('img').alt;cap.innerHTML=a.dataset.cap;
  var n=group[(i+1)%group.length];(new Image()).src=n.href;
  lb.querySelectorAll('.side').forEach(function(b){b.hidden=group.length<2});
}
function close(){lb.classList.remove('open');im.removeAttribute('src');document.body.style.overflow='';if(back)back.focus()}
lb.querySelector('.close').onclick=close;
lb.querySelector('.prev').onclick=function(){show(i-1)};
lb.querySelector('.next').onclick=function(){show(i+1)};
lb.querySelector('.stage').addEventListener('click',function(e){if(e.target===this)close()});
document.addEventListener('keydown',function(e){
  if(!lb.classList.contains('open'))return;
  if(e.key==='Escape')close();else if(e.key==='ArrowLeft')show(i-1);else if(e.key==='ArrowRight')show(i+1);
  else if(e.key==='Tab'){var f=[].slice.call(lb.querySelectorAll('button:not([hidden])'));
    var j=f.indexOf(document.activeElement);if(e.shiftKey?j<=0:j===f.length-1){e.preventDefault();f[e.shiftKey?f.length-1:0].focus()}}
});
lb.addEventListener('touchstart',function(e){x0=e.touches[0].clientX},{passive:true});
lb.addEventListener('touchend',function(e){if(x0===null)return;var dx=e.changedTouches[0].clientX-x0;x0=null;
  if(Math.abs(dx)>50)show(i+(dx<0?1:-1))});
document.querySelectorAll('.cmd button').forEach(function(b){
  b.addEventListener('click',function(){
    var t=b.previousElementSibling.textContent,done=function(){b.textContent='Copied';setTimeout(function(){b.textContent='Copy'},1500)};
    if(navigator.clipboard)navigator.clipboard.writeText(t).then(done,function(){});
  });
});
})();
"""


def img_tag(thumb, large, alt, sizes, eager=False):
    (t, tw, th), (l, lw, _) = thumb, large
    srcset = f' srcset="{t} {tw}w, {l} {lw}w" sizes="{sizes}"' if lw > tw else ""
    load = "" if eager else ' loading="lazy"'
    return f'<img src="{t}"{srcset} width="{tw}" height="{th}" alt="{E(alt)}"{load} decoding="async">'


def page(items, sheets, sweeps, title, intro, tags, rev):
    out = []
    w = out.append
    w('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
      '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
      f'<title>Ukiyo Wave · procedural woodblock waves</title>\n'
      f'<meta name="description" content="{E(intro)}">\n'
      '<meta name="color-scheme" content="light">\n'
      f'<style>{CSS}</style>\n</head>\n<body>\n')
    w('<header><div class="wrap"><div><h1><span class="seal" aria-hidden="true"></span>Ukiyo Wave</h1>'
      '<p class="sub">Procedural ocean waves in the spirit of Japanese woodblock prints</p></div>'
      '<nav aria-label="Sections"><a href="#works">Works</a><a href="#explore">Explore</a>'
      '<a href="#earlier">Earlier</a><a href="#about">About</a></nav></div></header>\n<main>\n')

    # plates
    w('<section id="works" style="border-top:none;padding-top:8px"><div class="wrap">'
      '<h2 class="vh" style="position:absolute;left:-9999px">Works</h2><ol class="plates">\n')
    for k, it in enumerate(items):
        name = f"{it['comp'].capitalize()}, seed {it['seed']}"
        alt = f"Plate {it['no']}: {it['comp']} composition, seed {it['seed']}, {it['meta'][0]}"
        lbcap = (f"<b>{it['no']:02d} · {E(name)}</b> · " + " · ".join(E(m) for m in it["meta"])
                 + f" · {it['W']}×{it['H']}")
        w(f'<li class="plate" id="p{it["no"]:02d}"><figure style="margin:0">'
          f'<a class="view" href="{it["large"][0]}" data-lb="works" data-cap="{E(lbcap)}">'
          + img_tag(it["thumb"], it["large"], alt, "(max-width: 1180px) 100vw, 1130px", eager=k < 2)
          + '</a><figcaption class="cap">'
          f'<div class="t"><span class="no">{it["no"]:02d}</span>{E(name)}</div>'
          f'<div class="m">' + " ".join(f"<span>{E(m)}</span>" for m in it["meta"]) + "</div>"
          f'<div></div><div class="cmd"><code>{E(it["cmd"])}</code><button type="button">Copy</button></div>'
          f'<div></div><div class="exact">{it["W"]}×{it["H"]}; exact parameters: '
          f'<a href="{REPO}/blob/main/{it["params"]}">{E(os.path.basename(it["params"]))}</a></div>'
          '</figcaption></figure></li>\n')
    w('</ol></div></section>\n')

    # explore
    w('<section id="explore"><div class="wrap"><h2>Explore</h2>'
      '<p class="lede">Working sheets from the generator: many seeds of each composition, the same seed '
      'composed for different frames, and one-parameter sweeps. These are flat colour proofs, '
      'without the printed finish.</p>\n')
    for head, group, cls, key in (("Seeds and frames", sheets, "grid", "sheets"),
                                  ("Parameter sweeps", sweeps, "grid small", "sweeps")):
        w(f'<h3>{head}</h3><ul class="{cls}">\n')
        for s in group:
            cap = f"<b>{E(s['title'])}</b> · {E(s['note'])}"
            w(f'<li><figure><a href="{s["large"][0]}" data-lb="{key}" data-cap="{E(cap)}">'
              + img_tag(s["thumb"], s["large"], f"{s['title']}: {s['note']}", "(max-width: 720px) 100vw, 560px")
              + f'</a><figcaption>{E(s["title"])}<span class="n">{E(s["note"])}</span></figcaption></figure></li>\n')
        w('</ul>\n')
    w('</div></section>\n')

    # earlier galleries
    w('<section id="earlier"><div class="wrap"><h2>Earlier galleries</h2>'
      '<p class="lede">Each time the generator changed what the curated works look like, the previous set '
      'was kept as a git tag. Oldest first; each link opens that set on GitHub.</p><ul class="tags">\n')
    for tag, desc in tags:
        w(f'<li><a href="{REPO}/tree/{tag}/docs/img/curated">{tag}</a><span>{md(desc)}</span></li>\n')
    w(f'<li><a href="{REPO}/tree/main/docs/img/curated">main</a><span>the works above</span></li>\n')
    w('</ul></div></section>\n')

    # about
    w('<section id="about" class="about"><div class="wrap"><h2>About</h2>'
      f'<p>{md(intro)}</p>'
      '<p>The rule is strict: every mark is generated by code from a seed and explicit parameters. '
      'Japanese prints of water by Hokusai, Hiroshige, Kōrin, Sekka, Hasui and others inform the '
      'artistic principles, but nothing in the artwork is traced, sampled as a texture or produced by '
      'an image-generation model. AI-assisted programming is used; the artwork itself stays procedural.</p>'
      f'<p>Source, research notes and the command-line tool: <a href="{REPO}">github.com/rodferro/ukiyo-wave</a>. '
      'Every work above can be rendered again at any size with the command under it.</p>'
      '</div></section>\n</main>\n')
    w('<footer><div class="wrap">Built from the images in <code>docs/img</code> by <code>tools/site.py</code>'
      + (f' at <a href="{REPO}/commit/{rev}">{rev}</a>' if rev else "") + '.</div></footer>\n')

    w('<div class="lb" id="lb" role="dialog" aria-modal="true" aria-label="Image viewer">'
      '<div class="stage"><img alt=""></div>'
      '<button type="button" class="side prev" aria-label="Previous">‹</button>'
      '<button type="button" class="side next" aria-label="Next">›</button>'
      '<div class="bar"><p></p><button type="button" class="close">Close</button></div></div>\n')
    w(f'<script>{JS}</script>\n</body>\n</html>\n')
    return "".join(out)


def main():
    out = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, "site")
    shutil.rmtree(os.path.join(out, "img"), ignore_errors=True)   # only what this script writes
    os.makedirs(out, exist_ok=True)
    items = curated(out)
    sheets, sweeps = explore(out)
    title, intro, tags = readme()
    check_tags(tags)
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(page(items, sheets, sweeps, title, intro, tags, revision()))
    files = [os.path.join(d, n) for d, _, ns in os.walk(out) for n in ns]
    size = sum(os.path.getsize(f) for f in files)
    big = max(files, key=os.path.getsize)
    print(f"{out}: {len(items)} works, {len(sheets)} sheets, {len(sweeps)} sweeps, {len(tags)} tags; "
          f"{len(files)} files, {size / 1e6:.1f} MB; largest {os.path.relpath(big, out)} {os.path.getsize(big) / 1e3:.0f} kB")


if __name__ == "__main__":
    main()
