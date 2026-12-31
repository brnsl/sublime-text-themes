#!/usr/bin/env python3
"""Build the Goticus theme for Sublime Text 4.

Usage: python3 build.py

Needs Python 3.9+ and `python3 -m pip install resvg-py`.
(The `rsvg-convert` command from librsvg also works.) Writes to dist/:
  Goticus/                  the unpacked package
  Goticus.sublime-package   the installable file

Where to edit: palette (V, K), textures (tex), file icons (IC), file type
mapping (M), interface rules (r, bg, border, row) and code colours (sv, G, s).
"""

import json
import math
import os
import shutil
import subprocess
import sys
import zipfile

try:
    import resvg_py
except ImportError as error:
    resvg_py = None
    if not shutil.which("rsvg-convert"):
        sys.exit(
            f"Cannot draw the icons: {error}\n"
            f"Install the renderer for the Python running this script:\n"
            f'  "{sys.executable}" -m pip install resvg-py'
        )

N = "Goticus"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dist")
P = f"{ROOT}/{N}"
shutil.rmtree(P, ignore_errors=True)
os.makedirs(P + "/assets")
os.makedirs(P + "/icons")
A = lambda n: f"{N}/assets/{n}.png"
# ---------- palette ----------
K = "#000000"
V = dict(
    red="#FF1F1F",
    text="#FF4040",
    bright="#FFC9C2",
    dim="#D43636",
    faint="#8F1D1D",
    mute="#B02A2A",
    line="#6B0F0F",
    coral="#FF7A52",
    salmon="#FF9E8F",
    amber="#FFA45C",
    pale="#FFE0DB",
    deep="#E01010",
)


# ---------- textures ----------
def svg(path, w, h, body):
    # 1.01, not 1: resvg draws strokes of exactly one pixel with a blurry shortcut.
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><g fill="none" stroke="#fff" stroke-width="1.01" stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>'
    for z, suf in ((1, ""), (2, "@2x"), (3, "@3x")):
        out = f"{path}{suf}.png"
        if resvg_py:
            png = bytes(resvg_py.svg_to_bytes(svg_string=s, width=w * z, height=h * z))
            with open(out, "wb") as f:
                f.write(png)
        else:
            cmd = ["rsvg-convert", "-w", str(w * z), "-h", str(h * z), "-o", out]
            subprocess.run(cmd, input=s.encode(), check=True)


def tex(n, w, h, b):
    svg(f"{P}/assets/{n}", w, h, b)


F = 'fill="#fff" stroke="none"'
closed = (
    "M1.5 4 Q1.5 2.5 3 2.5 H6.2 L7.8 4.5 H13 Q14.5 4.5 14.5 6 V12 Q14.5 13.5 13 13.5 H3 Q1.5 13.5 1.5 12 Z"
)
back = "M1.5 11.8 V4 Q1.5 2.5 3 2.5 H6.2 L7.8 4.5 H12 Q13.5 4.5 13.5 6 V6.5"
front = "M1.6 12.6 L4 7.4 Q4.4 6.5 5.4 6.5 H15.6 Q16.9 6.5 16.4 7.7 L14.3 12.6 Q13.9 13.5 12.9 13.5 H2.2 Q1.2 13.5 1.6 12.6 Z"
tex("folder_fill", 18, 16, f'<path {F} d="{closed}"/>')
tex("folder_outline", 18, 16, f'<path d="{closed}"/>')
tex("folder_open_fill", 18, 16, f'<path {F} d="{back} L13.5 13 H1.5 Z"/><path {F} d="{front}"/>')
tex("folder_open_outline", 18, 16, f'<path d="{back}"/><path d="{front}"/>')
tex(
    "folder_link_outline",
    18,
    16,
    f'<path d="{closed}"/><path d="M5.5 11 V10 Q5.5 8.8 6.8 8.8 H10.2 M8.7 7.2 L10.4 8.8 L8.7 10.4"/>',
)
for i in range(8):
    a = i * math.pi / 4
    dots = "".join(
        f'<circle {F} opacity="{o}" cx="{8+2.6*math.cos(a-k*math.pi/4):.2f}" cy="{9+2.6*math.sin(a-k*math.pi/4):.2f}" r=".9"/>'
        for k, o in enumerate((1, 0.6, 0.3))
    )
    tex(f"folder_loading_{i+1}", 18, 16, f'<path d="{closed}"/>{dots}')
tex("outline", 12, 12, '<rect x=".5" y=".5" width="11" height="11" stroke-linejoin="miter"/>')
tex("outline_round", 12, 12, '<rect x=".5" y=".5" width="11" height="11" rx="2.5"/>')
tex(
    "row_selected",
    12,
    12,
    f'<rect x=".5" y=".5" width="11" height="11" stroke-linejoin="miter"/><rect {F} x="0" y="0" width="3" height="12"/>',
)
tex("line_top", 4, 4, f'<rect {F} x="0" y="0" width="4" height="1"/>')
tex("line_left", 4, 4, f'<rect {F} x="0" y="0" width="1" height="4"/>')
tex("line_right", 4, 4, f'<rect {F} x="3" y="0" width="1" height="4"/>')
tex(
    "tab_rounded_outline",
    42,
    32,
    '<path stroke-linecap="butt" d="M1 31.5 C4.5 31.5 5.5 29.5 5.5 26.5 V9 Q5.5 3.5 11 3.5 H31 Q36.5 3.5 36.5 9 V26.5 C36.5 29.5 37.5 31.5 41 31.5"/>',
)
tex(
    "tab_square_outline",
    8,
    32,
    f'<rect {F} x="0" y="0" width="8" height="2"/><rect {F} x="0" y="0" width="1" height="32"/><rect {F} x="7" y="0" width="1" height="32"/>',
)
# ---------- file icons ----------
page = "M2.5 2.5 Q2.5 1.5 3.5 1.5 H9.5 L13.5 5.5 V13.5 Q13.5 14.5 12.5 14.5 H3.5 Q2.5 14.5 2.5 13.5 Z M9.5 1.5 V5.5 H13.5"
pg = f'<path d="{page}"/>'
IC = {
    "default": pg,
    "text": pg + '<path d="M5 8.5 H11 M5 10.5 H11 M5 12.5 H9"/>',
    "source": pg + '<path d="M6.6 8 L4.7 10 L6.6 12 M9.4 8 L11.3 10 L9.4 12"/>',
    "markup": pg + '<path d="M6 8 L4.5 10 L6 12 M10 8 L11.5 10 L10 12 M8.7 7.8 L7.3 12.2"/>',
    "css": pg + '<path d="M7 7.5 L6.2 12.5 M9.8 7.5 L9 12.5 M5 9 H11.2 M4.8 11 H11"/>',
    "binary": pg + '<rect x="4.7" y="8" width="2.4" height="4.2" rx="1"/><path d="M9 8.7 L10 8 V12.2"/>',
    "image": '<rect x="1.5" y="2.5" width="14" height="11" rx="1.5"/><circle cx="5.2" cy="6" r="1.2"/><path d="M2 12 L6.3 8.6 L8.5 10.4 L11.6 6.8 L15.2 10.8"/>',
    "json": pg
    + '<path d="M7 7.6 Q5.8 7.6 5.8 8.7 Q5.8 10 4.8 10 Q5.8 10 5.8 11.3 Q5.8 12.4 7 12.4 M9 7.6 Q10.2 7.6 10.2 8.7 Q10.2 10 11.2 10 Q10.2 10 10.2 11.3 Q10.2 12.4 9 12.4"/>',
    "config": pg
    + f'<path d="M5 8.5 H11 M5 11.5 H11"/><circle {F} cx="9" cy="8.5" r="1.3"/><circle {F} cx="6.8" cy="11.5" r="1.3"/>',
    "markdown": '<rect x="1.5" y="3.5" width="14" height="9.5" rx="1.5"/><path d="M4 10.5 V6.2 L6 8.4 L8 6.2 V10.5 M11.5 6 V10.3 M9.8 8.8 L11.5 10.5 L13.2 8.8"/>',
    "shell": '<rect x="1.5" y="2.5" width="14" height="11" rx="1.5"/><path d="M4.2 5.8 L6.6 8 L4.2 10.2 M8.2 10.5 H12"/>',
    "database": '<ellipse cx="8.5" cy="3.8" rx="5.5" ry="2.3"/><path d="M3 3.8 V12.2 Q3 14.5 8.5 14.5 Q14 14.5 14 12.2 V3.8 M3 8 Q3 10.3 8.5 10.3 Q14 10.3 14 8"/>',
    "lock": f'<rect x="3" y="7" width="11" height="7.5" rx="1.2"/><path d="M5.5 7 V4.7 Q5.5 1.5 8.5 1.5 Q11.5 1.5 11.5 4.7 V7"/><circle {F} cx="8.5" cy="10.7" r="1.2"/>',
    "archive": '<rect x="2" y="1.5" width="13" height="4" rx=".8"/><path d="M3 5.5 V13.3 Q3 14.5 4.2 14.5 H12.8 Q14 14.5 14 13.3 V5.5 M7 8.5 H10"/>',
    "git": f'<circle cx="5" cy="3.5" r="1.8"/><circle cx="5" cy="12.5" r="1.8"/><circle cx="12" cy="6" r="1.8"/><path d="M5 5.3 V10.7 M12 7.8 Q12 9.5 9.5 9.5 H7.5 Q5 9.5 5 10.7"/>',
    "audio": '<circle cx="5" cy="12" r="2"/><circle cx="12" cy="10.5" r="2"/><path d="M7 12 V3.5 L14 2 V10.5"/>',
    "video": '<rect x="1.5" y="2.5" width="14" height="11" rx="1.5"/><path d="M7 5.5 L11 8 L7 10.5 Z"/>',
    "font": pg + '<path d="M5.3 12.3 L8 7.3 L10.7 12.3 M6.4 10.6 H9.6"/>',
    "docker": '<path d="M1.5 8.5 H15.5 Q14.8 13.5 8.5 13.5 Q2 13.5 1.5 8.5 Z"/><path d="M3.5 6 H5.5 V8.5 H3.5 Z M7 6 H9 V8.5 H7 Z M7 2.8 H9 V5 H7 Z M10.5 6 H12.5 V8.5 H10.5 Z"/>',
    "license": '<circle cx="8.5" cy="6" r="4.5"/><path d="M6 9.8 L5 14.5 L8.5 12.7 L12 14.5 L11 9.8 M7 6 L8.2 7.2 L10.2 4.9"/>',
}
STOCK = ("default", "text", "source", "markup", "css", "binary", "image")
for k, b in IC.items():
    svg(f"{P}/icons/goticus_{k}", 18, 16, b)
    if k in STOCK:
        svg(f"{P}/icons/file_type_{k}", 18, 16, b)
M = {
    "text": "txt log csv tsv tex bib rst textile adoc org",
    "source": "py pyi pyw js mjs cjs ts mts cts jsx tsx c h cc cpp cxx hpp hh hxx m mm cs java kt kts scala sc go rs rb php swift dart lua pl pm r R jl hs lhs erl hrl ex exs clj cljs cljc edn lisp cl el scm rkt ml mli fs fsx vb pas d nim zig v sv vhd vhdl asm s S groovy gradle tcl as applescript coffee sol proto graphql gql wgsl glsl vert frag hlsl metal cu ipynb matlab cmake Makefile makefile GNUmakefile CMakeLists.txt Rakefile Gemfile Jenkinsfile Podfile Vagrantfile",
    "markup": "html htm xhtml xml xsl xslt xsd svelte vue astro jsp asp aspx cshtml erb haml pug jade ejs hbs mustache twig liquid plist rss atom",
    "css": "css scss sass less styl pcss postcss",
    "image": "png jpg jpeg gif bmp webp avif ico icns tif tiff svg psd ai eps heic raw xcf sketch fig",
    "binary": "exe dll so dylib o obj a lib bin dat class pyc pyo wasm iso dmg msi deb rpm apk app pdf doc docx xls xlsx ppt pptx",
    "json": "json jsonc json5 jsonl ndjson geojson webmanifest map sublime-settings sublime-theme sublime-color-scheme sublime-keymap sublime-mousemap sublime-menu sublime-commands sublime-build sublime-completions sublime-project sublime-workspace sublime-file-icons hidden-color-scheme tsconfig.json package.json",
    "config": "yaml yml toml ini cfg conf config properties env editorconfig desktop service tf tfvars hcl nix sublime-syntax .editorconfig .env .npmrc .prettierrc .eslintrc .babelrc .pylintrc",
    "markdown": "md mdx markdown mdown mkd",
    "shell": "sh bash zsh fish ksh ps1 psm1 psd1 bat cmd awk .bashrc .bash_profile .zshrc .profile",
    "database": "sql sqlite sqlite3 db db3 mdb psql prisma parquet",
    "lock": "lock pem crt cer key pub gpg asc p12 pfx package-lock.json yarn.lock pnpm-lock.yaml Cargo.lock poetry.lock composer.lock Gemfile.lock go.sum",
    "archive": "zip tar gz tgz bz2 xz 7z rar zst jar war sublime-package whl gem",
    "git": "gitignore gitattributes gitmodules gitconfig diff patch .gitignore .gitattributes .gitmodules .gitconfig .gitkeep",
    "audio": "mp3 wav flac ogg oga m4a aac aiff opus mid midi",
    "video": "mp4 mkv mov avi webm m4v wmv flv mpg mpeg",
    "font": "ttf otf woff woff2 eot",
    "docker": "Dockerfile dockerfile dockerignore .dockerignore docker-compose.yml docker-compose.yaml compose.yml compose.yaml",
    "license": "LICENSE LICENCE COPYING LICENSE.txt LICENSE.md NOTICE",
}


def dump(name, o):
    # Sublime Text rejects colour schemes whose globals, variables or rule values are not strings.
    if name.endswith("color-scheme"):
        for section in (o["variables"], o["globals"], *o["rules"]):
            bad = [k for k, v in section.items() if not isinstance(v, str)]
            if bad:
                sys.exit(f"{name}: these values must be strings: {bad}")
    with open(f"{P}/{name}", "w", encoding="utf-8") as f:
        json.dump(o, f, indent="\t")
        f.write("\n")


dump(
    f"{N}.sublime-file-icons", {"icons": {e: f"goticus_{k}" for k, es in M.items() for e in es.split()}}
)


# ---------- theme ----------
def fade(t, s=4.0):
    return {"target": t, "speed": s, "interpolation": "smoothstep"}


var = {**V, "black": K}
var = {("gt_" + k): v for k, v in var.items()}
c = {k: f"var(gt_{k})" for k in [*V, "black"]}
B = c["black"]
O = {
    x: B
    for x in "dark_bg medium_dark_bg medium_bg light_bg tabset_dark_bg tabset_medium_dark_bg tabset_medium_bg tabset_light_bg tool_tip_bg radio_back checkbox_back".split()
}
O.update(
    {
        x: "transparent"
        for x in "tabset_dark_tint_mod tabset_medium_dark_tint_mod tabset_medium_tint_mod tabset_light_tint_mod file_tab_angled_unselected_dark_tint file_tab_angled_unselected_medium_dark_tint file_tab_angled_unselected_medium_tint file_tab_angled_unselected_light_tint file_tab_selected_dark_tint file_tab_selected_medium_dark_tint file_tab_selected_medium_tint file_tab_selected_light_tint file_tab_angled_unselected_label_shadow file_tab_angled_unselected_medium_label_shadow file_tab_angled_unselected_light_label_shadow auto_complete_bg_dark_tint auto_complete_bg_light_tint auto_complete_selected_row_dark_tint auto_complete_selected_row_light_tint auto_complete_detail_pane_dark_tint auto_complete_detail_pane_light_tint".split()
    }
)
O.update(
    {
        x: ""
        for x in "sheet_dark_modifier sheet_medium_dark_modifier sheet_medium_modifier sheet_light_modifier text_widget_dark_modifier text_widget_light_modifier".split()
    }
)
O.update(
    {
        x: c["dim"]
        for x in "file_tab_angled_unselected_label_color file_tab_angled_unselected_medium_label_color file_tab_angled_unselected_light_label_color file_tab_unselected_label_color file_tab_unselected_light_label_color radio_border-unselected checkbox_border-unselected".split()
    }
)
O.update(
    {
        x: c["red"]
        for x in "icon_tint icon_light_tint radio_selected radio_border-selected checkbox_selected checkbox_border-selected kind_name_label_border_color adaptive_dividers".split()
    }
)
O.update(
    {
        "file_tab_selected_label_color": c["bright"],
        "file_tab_selected_light_label_color": c["bright"],
        "checkbox-disabled": c["faint"],
        "tool_tip_fg": c["text"],
        "link_fg": c["salmon"],
        "viewport_always_visible_color": "color(#FF1F1F a(0.22))",
        "viewport_hide_show_color": "color(#FF1F1F a(0.28))",
        "auto_complete_text_dark_tint": c["bright"],
        "auto_complete_text_light_tint": c["bright"],
        "auto_complete_detail_panel_mono_dark_bg": B,
        "auto_complete_detail_panel_mono_light_bg": B,
        "vcs_modified": c["amber"],
        "vcs_missing": c["deep"],
        "vcs_staged": c["salmon"],
        "vcs_added": c["pale"],
        "vcs_deleted": c["deep"],
        "vcs_unmerged": c["bright"],
        "tabset_button_opacity": fade(0.8),
        "tabset_new_tab_button_opacity": fade(0.7),
        "tabset_button_hover_opacity": fade(1.0),
        "icon_opacity": fade(0.75, 5.0),
        "icon_hover_opacity": fade(1.0, 5.0),
    }
)
KIND = dict(
    function="salmon",
    keyword="red",
    markup="coral",
    namespace="amber",
    navigation="bright",
    snippet="pale",
    type="coral",
    variable="text",
)
KC = dict(
    redish="red",
    orangish="coral",
    yellowish="amber",
    greenish="pale",
    cyanish="bright",
    bluish="salmon",
    purplish="dim",
    pinkish="text",
    dark="faint",
    light="pale",
)
for k, x in KIND.items():
    O[f"kind_{k}_color"] = c[x]
var.update(O)
R = []


def r(cls, parents=None, attrs=None, settings=None, **p):
    d = {"class": cls}
    if attrs:
        d["attributes"] = attrs.split()
    if settings:
        d["settings"] = settings
    if parents:
        d["parents"] = [
            {"class": a.split(":")[0], **({"attributes": a.split(":")[1].split(",")} if ":" in a else {})}
            for a in parents.split()
        ]
    for k, v in p.items():
        d[k.replace("__", ".")] = v
    R.append(d)


def bg(cls, **k):
    r(cls, layer0__tint=B, layer0__opacity=1.0, **k)


def border(cls, t="outline", tint="red", op=1.0, m=2, L=1, **k):
    r(
        cls,
        **{
            f"layer{L}.texture": A(t),
            f"layer{L}.inner_margin": m,
            f"layer{L}.draw_center": False,
            f"layer{L}.tint": c[tint],
            f"layer{L}.opacity": op,
        },
        **k,
    )


# title bar
r("title_bar", settings=["themed_title_bar"], bg=K, fg=V["text"], style="dark")
# sidebar
bg("sidebar_container", content_margin=[0, 0, 1, 0])
r(
    "sidebar_container",
    layer1__texture=A("line_right"),
    layer1__inner_margin=[0, 0, 1, 0],
    layer1__draw_center=False,
    layer1__tint=c["line"],
    layer1__opacity=1.0,
)
r(
    "sidebar_container",
    settings=["sidebar_on_right"],
    content_margin=[1, 0, 0, 0],
    layer1__texture=A("line_left"),
    layer1__inner_margin=[1, 0, 0, 0],
)
r("sidebar_tree", dark_content=True)


def row(cls, sel="selected", hover=None):
    r(
        cls,
        layer0__texture=A("outline"),
        layer0__inner_margin=[4, 2, 2, 2],
        layer0__draw_center=False,
        layer0__tint=c["line"],
        layer0__opacity=0.0,
    )
    if hover:
        r(cls, attrs=hover, layer0__opacity=1.0)
    r(cls, attrs=sel, layer0__texture=A("row_selected"), layer0__tint=c["red"], layer0__opacity=1.0)


row("tree_row", hover="selectable hover")
r("tree_row", attrs="selected !highlighted", layer0__tint=c["faint"])
r("tree_row", attrs="highlighted", layer0__tint=c["red"], layer0__opacity=1.0)
r("sidebar_heading", fg=c["red"], shadow_color="transparent")
r("sidebar_label", fg=c["text"])
r("sidebar_label", "tree_row:hover", fg=c["salmon"])
r("sidebar_label", "tree_row:selected", fg=c["bright"])
r("sidebar_label", "file_system_entry:ignored", fg=c["mute"], color=c["mute"])
r("disclosure_button_control", layer0__tint=c["red"], layer0__opacity=fade(0.8))
r("disclosure_button_control", attrs="hover", layer0__opacity=fade(1.0))
for cl in (
    "close_button",
    "annotation_close_button",
    "panel_close_button",
    "dropdown_button_control",
    "sidebar_button_control",
    "fold_button_control",
):
    extra = (
        {"layer0.texture": "Theme - Default/common/open_file_close.png", "content_margin": [8, 8]}
        if cl.startswith("ann")
        else {}
    )
    r(cl, layer0__tint=c["red"], layer0__opacity=fade(0.8), **extra)
    r(cl, attrs="hover", layer0__tint=c["bright"], layer0__opacity=fade(1.0))
for a, x in (("added", "pale"), ("modified", "amber"), ("deleted", "deep")):
    r("close_button", attrs=a + " !hover", layer0__tint=c[x])


# folders: opaque black body + red outline
def fold(cls, fill, out, **k):
    r(
        cls,
        layer0__texture=A(fill),
        layer0__tint=B,
        layer0__opacity=1.0,
        layer1__texture=out,
        layer1__tint=c["red"],
        layer1__opacity=1.0,
        **k,
    )


fold("icon_folder", "folder_fill", A("folder_outline"), content_margin=[9, 8])
r(
    "icon_folder",
    "tree_row:expanded",
    layer0__texture=A("folder_open_fill"),
    layer1__texture=A("folder_open_outline"),
)
fold(
    "icon_folder_loading",
    "folder_fill",
    {"keyframes": [A(f"folder_loading_{i}") for i in range(1, 9)], "loop": True, "frame_time": 0.09},
    content_margin=[9, 8],
)
fold("icon_folder_dup", "folder_fill", A("folder_link_outline"), content_margin=[9, 8])
r("icon_file_type", layer0__tint=c["red"], layer0__opacity=1.0, content_margin=[9, 8])
r("icon_file_type", "file_system_entry:ignored", layer0__opacity=0.5)
r("vcs_status_badge", "file_system_entry:untracked", layer0__tint=c["dim"])
# tabs
S = lambda *a: {"file_tab_style": list(a)}
r("tabset_control", layer0__tint=B, layer0__opacity=1.0)
r("tab_control", layer3__tint=c["red"], layer0__tint=B)
r("tab_control", attrs="!selected", settings=S("", "rounded", "square"), layer1__opacity=0.0)
r(
    "tab_control",
    attrs="selected",
    settings=S("", "rounded"),
    layer3__texture=A("tab_rounded_outline"),
    layer3__inner_margin=[12, 0, 12, 0],
    layer3__opacity=1.0,
)
r(
    "tab_control",
    attrs="selected",
    settings=S("square"),
    layer3__texture=A("tab_square_outline"),
    layer3__inner_margin=[2, 2, 2, 0],
    layer3__opacity=1.0,
)
r(
    "tab_control",
    attrs="selected",
    settings=S("angled"),
    layer3__texture="Theme - Default/common/tab_border.png",
    layer3__opacity=1.0,
)
r("tab_control", attrs="selected !highlighted", layer3__tint=c["faint"])
r("tab_control", attrs="added", layer2__tint=c["pale"])
r("tab_control", attrs="deleted", layer2__tint=c["deep"])
r("tab_label", fg=c["dim"], shadow_color="transparent", opacity=1.0)
r("tab_label", "tab_control:hover", fg=c["salmon"])
r("tab_label", "tab_control:selected", fg=c["bright"])
r("tab_close_button", layer0__tint=c["red"])
r("tab_close_button", "tab_control:dirty", layer0__tint=c["amber"], layer0__opacity=1.0)
r("tab_close_button", "tab_control:added", layer0__tint=c["pale"])
r("tab_close_button", "tab_control:deleted", layer0__tint=c["deep"])
r("tab_close_button", attrs="hover", layer0__tint=c["bright"], layer0__opacity=1.0)
for b in (
    "scroll_tabs_left_button",
    "scroll_tabs_right_button",
    "new_tab_button",
    "show_tabs_dropdown_button",
):
    r(b, layer0__tint=c["red"])
    r(b, attrs="hover", layer0__tint=c["bright"])
r("sheet_contents", background_modifier="")
r("grid_layout_control", border_color=c["line"], border_size=1)
r("minimap_control", viewport_color="var(viewport_always_visible_color)")
r("text_area_control", background_modifier="")
# overlays, quick panel, popups
bg("overlay_control")
border("overlay_control")
bg("quick_panel", dark_content=True)
row("quick_panel_row")
row("mini_quick_panel_row")
r(
    "quick_panel_label",
    fg=c["text"],
    match_fg=c["bright"],
    selected_fg=c["salmon"],
    selected_match_fg=c["pale"],
)
r("quick_panel_label hint", fg=c["dim"], selected_fg=c["salmon"])
r(
    "quick_panel_label key_binding",
    fg=c["dim"],
    match_fg=c["bright"],
    selected_fg=c["salmon"],
    selected_match_fg=c["pale"],
)
r(
    "quick_panel_path_label",
    fg=c["dim"],
    match_fg=c["salmon"],
    selected_fg=c["text"],
    selected_match_fg=c["bright"],
)
r(
    "quick_panel_detail_label",
    color=c["dim"],
    link_color=c["salmon"],
    monospace_color=c["text"],
    monospace_background_color=B,
)
bg("popup_control", content_margin=1)
border("popup_control")
r("auto_complete", layer0__tint=B, tint_modifier="transparent")
row("table_row")
r("auto_complete_hint", color=c["dim"], opacity=1.0)
bg("auto_complete_detail_pane")
r(
    "auto_complete_detail_pane",
    tint_modifier="transparent",
    layer1__texture=A("line_top"),
    layer1__inner_margin=[0, 1, 0, 0],
    layer1__draw_center=False,
    layer1__tint=c["line"],
    layer1__opacity=1.0,
)
r("auto_complete_kind_name_label", color=c["text"], border_color=c["red"])
r(
    "auto_complete_details",
    color=c["text"],
    link_color=c["salmon"],
    monospace_color=c["bright"],
    monospace_background_color=B,
)
r("kind_container", layer0__tint=B, layer0__opacity=0.0, layer1__opacity=0.0)
r("kind_label", color=c["text"])
for k, x in {**KIND, **{"color_" + a: b for a, b in KC.items()}}.items():
    r(f"kind_container kind_{k}", layer0__tint=B, layer0__opacity=0.0, layer1__tint=c[x], layer1__opacity=0.0)
    r("kind_label", f"kind_container_kind_{k}", color=c[x])
    R[-1]["parents"][0]["class"] = f"kind_container kind_{k}"


# panels, dialogs, status bar
def topline(cls, **k):
    r(
        cls,
        layer1__texture=A("line_top"),
        layer1__inner_margin=[0, 1, 0, 0],
        layer1__draw_center=False,
        layer1__tint=c["line"],
        layer1__opacity=1.0,
        **k,
    )


bg("panel_control")
topline("panel_control", content_margin=[2, 3, 2, 2])
bg("switch_project_panel_cancel_container")
bg("dialog")
r("progress_bar_control", layer0__tint=B, layer0__opacity=1.0)
border("progress_bar_control", tint="faint")
r("progress_gauge_control", layer0__tint=c["red"], layer0__opacity=1.0)
bg("status_bar")
topline("status_bar", content_margin=[8, 1, 8, 0])
r("label_control", fg=c["text"], shadow_color="transparent")
r("title_label_control", fg=c["red"])
r("label_control", "button_control", fg=c["bright"])
r("label_control", "status_bar", fg=c["text"])
r("link_label", fg=c["salmon"])
r("vcs_branch_icon", layer0__tint=c["red"])
r("vcs_changes_annotation", color=c["bright"], border_color=c["red"])
bg("tool_tip_control")
border("tool_tip_control")
r("tool_tip_label_control", fg=c["text"])
# scroll bars
r("scroll_bar_control", layer0__tint=B, tint_modifier="transparent")
r("scroll_corner_control", layer0__tint=B)
r("scroll_track_control", layer0__tint=c["red"], layer0__opacity=0.0)
r("puck_control", layer0__tint=c["red"], layer0__opacity=fade(0.55, 5.0))
r("puck_control", "scroll_bar_control:hover scroll_track_control", layer0__opacity=fade(1.0, 5.0))
# inputs & buttons
border("text_line_control", "outline_round", "dim", m=4)
r("button_control", layer0__tint=B, layer0__opacity=1.0)
border("button_control", "outline_round", "red", fade(0.75), 4)
r("button_control", attrs="hover", layer1__tint=c["bright"], layer1__opacity=fade(1.0))
r("button_control", attrs="pressed", layer0__tint=c["line"])
r("button_control", attrs="disabled", layer0__opacity=1.0, layer1__tint=c["faint"], layer1__opacity=0.7)
r(
    "icon_button_control",
    layer0__texture=A("outline_round"),
    layer0__inner_margin=4,
    layer0__draw_center=False,
    layer0__tint=c["red"],
    layer0__opacity=0.0,
)
r("icon_button_control", attrs="selected", layer0__opacity=1.0)
for (
    i
) in (
    "regex case whole_word wrap in_selection highlight preserve_case context use_buffer use_gitignore".split()
):
    r("icon_" + i, layer0__tint=c["red"])
    r("icon_" + i, "icon_button_control:selected", layer0__tint=c["bright"], layer0__opacity=1.0)
dump(f"{N}.sublime-theme", {"extends": "Adaptive.sublime-theme", "variables": var, "rules": R})

# ---------- color schemes ----------
sv = {
    "black": K,
    **V,
    "comment": "#B85050",
    "string": "#FFBDB3",
    "keyword": "#FF1A1A",
    "param": "#FF7070",
    "punct": "#E05050",
}
u = lambda x: f"var({x})"
css = "html,body{background-color:#000000;color:#FF4040;} a{color:#FF9E8F;} code,pre{background-color:#000000;color:#FFC9C2;}"
G = {
    "background": u("black"),
    "foreground": u("text"),
    "accent": u("red"),
    "invisibles": u("line"),
    "caret": u("red"),
    "block_caret": "color(var(red) a(0.45))",
    "block_caret_border": u("red"),
    "line_highlight": "#160000",
    "misspelling": u("amber"),
    "fold_marker": u("bright"),
    "minimap_border": u("red"),
    "gutter": u("black"),
    "gutter_foreground": u("mute"),
    "gutter_foreground_highlight": u("text"),
    "line_diff_width": "3",
    "line_diff_added": u("pale"),
    "line_diff_modified": u("amber"),
    "line_diff_deleted": u("deep"),
    "selection": "#5C0000",
    "selection_border": u("red"),
    "selection_border_width": "1",
    "inactive_selection": "#330000",
    "inactive_selection_border": u("faint"),
    "selection_corner_style": "round",
    "selection_corner_radius": "2",
    "highlight": u("salmon"),
    "find_highlight": u("red"),
    "find_highlight_foreground": u("black"),
    "scroll_highlight": u("red"),
    "scroll_selected_highlight": u("bright"),
    "rulers": u("line"),
    "guide": "#3D0808",
    "active_guide": u("red"),
    "stack_guide": u("line"),
    "brackets_options": "underline",
    "brackets_foreground": u("bright"),
    "bracket_contents_options": "underline",
    "bracket_contents_foreground": u("red"),
    "tags_options": "stippled_underline",
    "tags_foreground": u("bright"),
    "shadow": "color(var(black) a(0.0))",
    "popup_css": css,
    "phantom_css": css,
    "sheet_css": css,
}
rules = []


def s(n, sc, fg=None, st=None, **k):
    d = {"name": n, "scope": sc}
    if fg:
        d["foreground"] = u(fg)
    if st is not None:
        d["font_style"] = st
    d.update(k)
    rules.append(d)


s("Comments", "comment, punctuation.definition.comment", "comment", "italic")
s(
    "Doc tags",
    "comment keyword, comment storage, comment variable, comment entity.name.tag",
    "param",
    "italic",
)
s("Punctuation", "punctuation, meta.brace", "punct")
s("Operators", "keyword.operator", "red")
s("Keywords", "keyword, storage.modifier, keyword.control, keyword.declaration", "keyword", "bold")
s("Word operators", "keyword.operator", "red", "")
s("Storage types", "storage.type, support.type", "coral")
s("Strings", "string, punctuation.definition.string, meta.string", "string")
s(
    "Mapping keys",
    "meta.mapping.key string, meta.mapping.key.json string, entity.name.tag.yaml, meta.mapping.key.toml",
    "text",
)
s("Interpolation", "meta.interpolation, meta.template.expression, string source", "text")
s("Escapes", "constant.character.escape, constant.other.placeholder", "pale")
s("Regexp", "string.regexp, constant.other.character-class", "amber")
s("Numbers", "constant.numeric", "amber")
s(
    "Constants",
    "constant.language, constant.other, support.constant, variable.other.constant, constant.character - constant.character.escape",
    "amber",
)
s(
    "Functions",
    "entity.name.function, variable.function, support.function, meta.function-call variable.function",
    "salmon",
)
s("Decorators", "meta.annotation, variable.annotation, punctuation.definition.annotation", "coral", "italic")
s(
    "Classes",
    "entity.name.class, entity.name.struct, entity.name.enum, entity.name.interface, entity.name.trait, entity.name.type, entity.name.union, entity.name.impl, support.class",
    "coral",
    "bold",
)
s("Inherited", "entity.other.inherited-class", "coral", "italic")
s("Namespaces", "entity.name.namespace, entity.name.module, meta.path, support.module", "bright")
s("Preprocessor", "meta.preprocessor, keyword.control.import, keyword.control.directive", "deep", "bold")
s("Variables", "variable, variable.other", "text")
s("Members", "variable.other.member, meta.property.object", "param")
s("Parameters", "variable.parameter", "param", "italic")
s("Self/this", "variable.language", "red", "italic")
s("Labels", "entity.name.label", "bright")
s("Tags", "entity.name.tag, punctuation.definition.tag", "red")
s("Attributes", "entity.other.attribute-name", "salmon", "italic")
s("CSS properties", "support.type.property-name, meta.property-name", "salmon")
s(
    "CSS classes & ids",
    "entity.other.attribute-name.class.css, entity.other.attribute-name.id.css, entity.other.attribute-name.class.scss",
    "coral",
    "",
)
s("CSS units", "keyword.other.unit", "coral", "")
s("Heading", "markup.heading, entity.name.section", "red", "bold")
s("Bold", "markup.bold", "bright", "bold")
s("Italic", "markup.italic", "salmon", "italic")
s("Underline", "markup.underline", "salmon", "underline")
s("Raw", "markup.raw", "string")
s("Quote", "markup.quote", "comment", "italic")
s("List bullets", "markup.list punctuation.definition, punctuation.definition.list_item", "red")
s("Links", "markup.underline.link, string.other.link", "amber", "underline")
s("Diff header", "meta.diff, meta.diff.header, meta.diff.range", "coral")
s("Inserted", "markup.inserted, markup.inserted punctuation", "pale")
s("Deleted", "markup.deleted, markup.deleted punctuation", "deep")
s("Changed", "markup.changed", "amber")
s("Find in Files name", "entity.name.filename", "bright", "bold")
s("Find in Files line", "constant.numeric.line-number.find-in-files", "dim")
s("Find in Files match", "constant.numeric.line-number.match.find-in-files", "bright")
s("Errors", "markup.error, message.error", "red", "bold")
s("Warnings", "markup.warning", "amber")
s("Info", "markup.info", "salmon")
s("Invalid", "invalid, invalid.illegal", "pale", background="#8A0000")
s("Deprecated", "invalid.deprecated", "bright", "stippled_underline", background=K)
dump(f"{N}.sublime-color-scheme", {"name": N, "variables": sv, "globals": G, "rules": rules})
wg = {
    k: G[k]
    for k in (
        "background",
        "foreground",
        "caret",
        "invisibles",
        "selection",
        "selection_border",
        "selection_border_width",
        "inactive_selection",
        "inactive_selection_border",
        "brackets_options",
        "brackets_foreground",
        "accent",
    )
}
wg["line_highlight"] = "transparent"
dump(
    f"Widget - {N}.hidden-color-scheme",
    {"name": f"{N} Widgets", "variables": sv, "globals": wg, "rules": rules[:14]},
)
dump(
    f"Widget - {N}.sublime-settings",
    {
        "color_scheme": f"Widget - {N}.hidden-color-scheme",
        "draw_shadows": False,
        "caret_extra_top": 1,
        "caret_extra_bottom": 1,
    },
)
open(P + "/README.md", "w", encoding="utf-8").write(f"""# {N}
Pure black and red theme for Sublime Text 4 (written for build 4215).

## Install
1. In Sublime Text, choose Preferences > Browse Packages, then go up one folder and open `Installed Packages`.
2. Put `{N}.sublime-package` there. Keep the file name exactly as it is, because the image paths depend on it.
3. Restart Sublime Text.
4. Open Preferences > Settings and add:

```json
"theme": "{N}.sublime-theme",
"color_scheme": "{N}.sublime-color-scheme"
```

## Change colours
Create `Packages/User/{N}.sublime-theme`:

```json
{{ "variables": {{ "gt_red": "#FF0000", "gt_text": "#FF3030" }}, "rules": [] }}
```

Editor colours work the same way in `Packages/User/{N}.sublime-color-scheme`
(for example `"variables": {{ "red": "#FF0000" }}`).
""")
z = f"{ROOT}/{N}.sublime-package"
if os.path.exists(z):
    os.remove(z)
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
    for d, _, fs in os.walk(P):
        for x in sorted(fs):
            f.write(os.path.join(d, x), os.path.relpath(os.path.join(d, x), P).replace(os.sep, "/"))
print(len(R), "rules", len(rules), "scopes", os.path.getsize(z) // 1024, "KB")
