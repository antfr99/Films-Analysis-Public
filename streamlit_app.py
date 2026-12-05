"""
Film Analysis — 36 books about film by Claude, an AI model made by Anthropic, as a Streamlit app.

One page with no sidebar: the title in a framed box, then the covers in a grid, six to a row (three on
a phone), No. 01 first and the newest book in the bottom-right corner. Each cover opens the book's page:
its cover, title, author, a short description, its downloads (AZW3 and EPUB) and the films it covers.
Under the grid, like the line about the Tintin film book on the back of an album, one line leads to
Claude's book about stories of minds like its own: "Also in the series, a book about two centuries of
stories that imagined minds like Claude's: REHEARSALS." Its page lists its parts. ?book=<key> opens a book's page
directly.

The books, their covers, editions and film lists are in books/: books/books.json lists the grid's books
in order ("grid") and the book the line leads to ("also").

Run:  streamlit run streamlit_app.py
"""
from __future__ import annotations

import html
import io
import json
import time
from dataclasses import dataclass, field
from pathlib import Path

import streamlit as st

ICON = "📚"   # the browser tab's icon
st.set_page_config(page_title="Film Analysis", page_icon=ICON, layout="centered", initial_sidebar_state="collapsed")

import footer  # noqa: E402  (the small print and the "More Apps by Antonio" button)
footer.show()

ROOT = Path(__file__).resolve().parent
BOOKS_DIR = ROOT / "books"
RAW_URL = "https://github.com/antfr99/Films-Analysis-Public/raw/main/books/"
AZW3_HELP = "AZW3 — for e-readers and reading apps that open AZW3 files."
EPUB_HELP = "EPUB — opens in most e-readers and reading apps."

INK, DIM, MUTED, GOLD = "#F5F5F5", "#C8C8C8", "#8A8A8A", "#E8C66A"
GRID_COLS, PHONE_COLS = 6, 3  # covers to a row on the library page, on a wide screen and on a phone

CSS = f"""
<style>
.stApp, [data-testid="stHeader"] {{ background:#000; }}
.block-container {{ max-width:880px; padding-top:3.4rem; }}
/* No sidebar: there is nothing to filter. Both the panel and the
   arrow that would open it are hidden, so no empty sidebar can be opened. */
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
[data-testid="stSidebarCollapseButton"], [data-testid="collapsedControl"] {{ display:none !important; }}
.lab-kick {{ font-size:.72rem; letter-spacing:.18em; text-transform:uppercase; color:{MUTED}; }}
.lab-meta {{ color:{MUTED}; font-size:.85rem; }}
.lab-note {{ color:{MUTED}; font-size:.84rem; line-height:1.55; }}
button[kind="primary"] p, [data-testid="stBaseButton-primary"] p {{ color:#000 !important; font-weight:600; }}
.lab-card-title {{ font-family:Georgia,"Iowan Old Style",Palatino,serif; font-style:italic; font-size:1.45rem;
  color:{INK}; margin:.1rem 0 .15rem; line-height:1.2; }}
.lab-blurb {{ font-family:Georgia,serif; color:{DIM}; font-size:.98rem; line-height:1.55; margin:.5rem 0 .8rem; }}
.lab-films {{ font-family:Georgia,serif; color:{DIM}; font-size:.95rem; line-height:1.6; margin:.2rem 0 .2rem 1.2rem; }}
.lab-films .ch {{ color:{MUTED}; }}
/* The library page: the covers in a grid inside a framed board, after the back cover of a Tintin album. */
.st-key-lab_board {{ border:1px solid #3A3A3A; background:#0B0B0B; padding:14px; border-radius:3px; }}
.lab-panel {{ border:1px solid #5A5A5A; background:#151515; text-align:center;
  padding:1.1rem .8rem .95rem; margin-bottom:12px; }}
.lab-panel-title {{ font-family:"Helvetica Neue",Helvetica,Arial,sans-serif; font-size:2.35rem; font-weight:400;
  letter-spacing:.01em; text-transform:uppercase; color:{INK}; line-height:1.1; }}
.lab-panel-by {{ font-family:"Helvetica Neue",Helvetica,Arial,sans-serif; font-size:1.1rem; font-weight:700;
  color:{INK}; margin-top:.35rem; }}
.lab-panel-by span {{ text-transform:uppercase; }}
.st-key-lab_grid {{ display:grid !important; grid-template-columns:repeat({GRID_COLS}, minmax(0, 1fr)); gap:10px; }}
[class*="st-key-lab_cell_"] {{ position:relative; border:1px solid #2E2E2E; background:#151515;
  transition:transform .12s ease, border-color .12s ease; }}
[class*="st-key-lab_cell_"]:hover {{ transform:translateY(-2px); border-color:{GOLD}; }}
[class*="st-key-lab_cell_"]:has(button:focus-visible) {{ outline:2px solid {GOLD}; outline-offset:2px; }}
[class*="st-key-lab_cell_"] img {{ display:block; width:100%; height:auto; border-radius:0; }}
[class*="st-key-lab_cell_"] [data-testid="stElementToolbar"] {{ display:none; }}
/* The whole cover is the button: an invisible one laid over it, labelled with the title for screen readers.
   Streamlit's element wrappers are position:relative, so the wrapper itself is the thing laid over the cover. */
[class*="st-key-lab_cell_"] > .stElementContainer:has(.stButton) {{ position:absolute !important; inset:0;
  width:auto !important; z-index:2; margin:0; }}
[class*="st-key-lab_cell_"] .stButton, [class*="st-key-lab_cell_"] .stButton button {{ width:100%; height:100%; }}
[class*="st-key-lab_cell_"] .stButton button {{ opacity:0; cursor:pointer; }}
/* The line at the bottom of the board, like the one about the Tintin film book on the back of an album: the
   one way in to the book that isn't on the grid. A text-only button, so it opens the page as a cover does. */
.st-key-lab_also {{ margin-top:12px; padding-top:10px; border-top:1px solid #2E2E2E; }}
.st-key-lab_also button {{ width:100%; min-height:0; padding:.15rem .3rem; justify-content:center; }}
.st-key-lab_also button p {{ font-family:"Helvetica Neue",Helvetica,Arial,sans-serif; color:{DIM}; font-size:.9rem;
  letter-spacing:.02em; line-height:1.5; text-align:center; white-space:normal; }}
.st-key-lab_also button strong {{ color:{INK}; font-weight:700; }}
.st-key-lab_also button:hover p, .st-key-lab_also button:hover strong {{ color:{GOLD}; }}
.lab-cover-missing {{ aspect-ratio:5/8; display:flex; align-items:center; justify-content:center; padding:.5rem;
  text-align:center; font-family:Georgia,serif; font-style:italic; color:{DIM}; font-size:.85rem; }}
@media (max-width: 640px) {{
  .st-key-lab_grid {{ grid-template-columns:repeat({PHONE_COLS}, minmax(0, 1fr)); gap:8px; }}
  .st-key-lab_board {{ padding:10px; }}
  .lab-panel-title {{ font-size:1.55rem; }}
  .lab-panel-by {{ font-size:.95rem; }}
}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════
# 1.  The library
# ══════════════════════════════════════════════════════════════════

AUTHOR = "by Claude, an AI model made by Anthropic"  # every book's author line, as on the books themselves


@dataclass
class Book:
    key: str          # used in ?book= links
    title: str
    byline: str
    blurb: str
    folder: str
    stem: str
    noun: str = "films"   # what the page calls the works the book covers: films, versions or works
    films: list = field(default_factory=list)   # (title, year, director, chapter title), in the book's order
    subject: str = "Films"   # shown above the title on the book's page
    parts: list = field(default_factory=list)   # (part, what's in it), for a book that isn't about films

    @property
    def cover(self) -> Path:
        return BOOKS_DIR / self.folder / "cover.jpg"

    def file(self, ext: str) -> Path:
        return BOOKS_DIR / self.folder / f"{self.stem}.{ext}"

    def url(self, ext: str) -> str:
        return f"{RAW_URL}{self.folder}/{self.stem}.{ext}"


_DATA = json.loads((BOOKS_DIR / "books.json").read_text("utf-8"))
# In grid order: No. 01 first, the newest book last (bottom-right corner).
LIBRARY = [Book(**b) for b in _DATA["grid"]]
# The book the line under the grid leads to (Rehearsals): not on the grid, but it has its own page.
ALSO = Book(**_DATA["also"]) if _DATA.get("also") else None
ALSO_LINE = "Also in the series, a book about two centuries of stories that imagined minds like Claude's: **{title}**."
BOOKS = {b.key: b for b in LIBRARY + ([ALSO] if ALSO else [])}
HOME = "_home"
NUMBERS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten",
           11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen", 16: "sixteen"}


@st.cache_data(show_spinner=False)
def cover_thumb(path: str) -> bytes:
    """A small copy of a cover for the library grid (the covers are 1600 × 2560); a book's page shows the full one."""
    from PIL import Image
    with Image.open(path) as im:
        im = im.convert("RGB")
        im.thumbnail((400, 640))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=82, optimize=True)
    return buf.getvalue()


def _go(page: str) -> None:
    """Open a book's page, or the library (HOME)."""
    st.session_state["lab_page"] = page


def book_downloads(b: Book, key: str) -> None:
    """The book's two editions; from GitHub if a file isn't beside the app."""
    for ext, label, mime, help_text, kind in (
            ("azw3", "⬇ Download · AZW3", "application/vnd.amazon.ebook", AZW3_HELP, "primary"),
            ("epub", "⬇ Download · EPUB", "application/epub+zip", EPUB_HELP, "secondary")):
        f = b.file(ext)
        if f.exists():
            st.download_button(label, f.read_bytes(), file_name=f.name, mime=mime, key=f"{key}_{ext}",
                               type=kind, width="stretch", help=help_text, on_click="ignore")
        else:
            st.link_button(label, b.url(ext), type=kind, width="stretch", help=help_text)


def contents_html(b: Book) -> str:
    """The films a book covers, with the chapter each one opens; or, for a book that isn't about films, its parts."""
    rows = []
    if b.parts:
        for name, what in b.parts:
            rows.append(f'<li><em>{html.escape(name)}</em> <span class="ch">— {what}</span></li>')
    for title, year, director, chapter_title in ([] if b.parts else b.films):
        extra = f' <span class="ch">· “{html.escape(chapter_title)}”</span>' if chapter_title else ""
        rows.append(f"<li><em>{html.escape(title)}</em> ({html.escape(year)}), {html.escape(director)}{extra}</li>")
    return f'<ol class="lab-films">{"".join(rows)}</ol>'


def contents_label(b: Book) -> str:
    n = len(b.parts or b.films)
    return f"The {NUMBERS.get(n, str(n))} {'parts' if b.parts else b.noun}"


def library_page() -> None:
    # The covers alone, six to a row (three on a phone), like the back of a Tintin album; a cover opens the
    # book's page, where its description, its films and its downloads are.
    with st.container(key="lab_board"):
        st.markdown('<div class="lab-panel"><div class="lab-panel-title">Film Analysis</div>'
                    '<div class="lab-panel-by">by <span>Claude</span></div></div>', unsafe_allow_html=True)
        # The newest book sits in the bottom-right corner: the last row is always full, so any gap goes at the
        # start of the first row instead, by starting the first cover that many columns in.
        if LIBRARY:
            first = f".st-key-lab_grid > :has(.st-key-lab_cell_{LIBRARY[0].key})"  # Streamlit wraps each cell
            st.html(f"<style>{first} {{ grid-column-start:{(-len(LIBRARY)) % GRID_COLS + 1}; }}"
                    f"@media (max-width: 640px) {{ {first} {{ grid-column-start:{(-len(LIBRARY)) % PHONE_COLS + 1}; }} }}"
                    "</style>")
        with st.container(key="lab_grid", gap=None):
            for b in LIBRARY:
                with st.container(key=f"lab_cell_{b.key}", gap=None):
                    if b.cover.exists():
                        st.image(cover_thumb(str(b.cover)), width="stretch", alt=b.title)
                    else:
                        st.markdown(f'<div class="lab-cover-missing">{html.escape(b.title)}</div>',
                                    unsafe_allow_html=True)
                    st.button(b.title, key=f"lab_cover_{b.key}", on_click=_go, args=(b.key,), width="stretch")
        # Under the grid, like the back of a Tintin album ("Also in this series a Tintin film book based on the
        # characters created by Hergé: TINTIN AND THE LAKE OF SHARKS."): the one way in to Rehearsals.
        if ALSO:
            st.button(ALSO_LINE.format(title=ALSO.title.upper()), key="lab_also", on_click=_go, args=(ALSO.key,),
                      type="tertiary", width="stretch")


def book_page(key: str) -> None:
    b = BOOKS[key]
    # With no sidebar, the way back is at the top of the page as well as the bottom.
    st.button("← All books", key="lab_book_back_top", on_click=_go, args=(HOME,), type="tertiary")
    st.markdown(f'<div class="lab-kick">📚 Film Analysis · {html.escape(b.subject)} · book</div>',
                unsafe_allow_html=True)
    c1, c2 = st.columns([2, 3], vertical_alignment="top")
    with c1:
        if b.cover.exists():
            st.image(str(b.cover), width="stretch")
    with c2:
        st.markdown(f'<div class="lab-card-title" style="font-size:1.7rem">{html.escape(b.title)}</div>'
                    f'<div class="lab-meta">{html.escape(b.byline)}</div>'
                    f'<div class="lab-meta">{html.escape(AUTHOR)}</div>'
                    f'<div class="lab-blurb">{b.blurb}</div>', unsafe_allow_html=True)
        book_downloads(b, f"lab_book_{b.key}")
    if b.parts or b.films:
        st.markdown(f"#### {contents_label(b)}")
        st.markdown(contents_html(b), unsafe_allow_html=True)
    st.button("← All books", key="lab_book_back", on_click=_go, args=(HOME,))


# ══════════════════════════════════════════════════════════════════
# 2.  Links and routing
# ══════════════════════════════════════════════════════════════════

def _read_link() -> None:
    """?book=rope opens a book's page; any other link opens the library."""
    if st.session_state.get("_lab_qp_read"):
        return
    st.session_state["_lab_qp_read"] = True
    key = (st.query_params.get("book") or "").strip()
    _go(key if key in BOOKS else HOME)


_read_link()
page = st.session_state.get("lab_page", HOME)
if page != HOME and page not in BOOKS:
    page = HOME
# Keep the address bar on the open book, so a link can be shared.
try:
    if page in BOOKS:
        if st.query_params.get("book") != page:
            st.query_params["book"] = page
    elif "book" in st.query_params:
        del st.query_params["book"]
except Exception:
    pass
if page in BOOKS:
    book_page(page)
else:
    library_page()
# A new page opens at its top. Drawn on every run (a script that appears on only some runs
# isn't reliably run by the browser); it scrolls only when the page changed.
view = page if page in BOOKS else "library"
_jump = st.session_state.get("_lab_last") != view
st.session_state["_lab_last"] = view
st.html(f"<script>/*{view}{time.time()}*/" + (
    "setTimeout(function(){var m=document.querySelector('[data-testid=\\\"stMain\\\"]');"
    "if(m)m.scrollTo(0,0);window.scrollTo(0,0);},60);" if _jump else "") + "</script>",
    unsafe_allow_javascript=True)
