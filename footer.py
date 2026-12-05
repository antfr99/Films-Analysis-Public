"""
footer.py — the bottom of the page: the small print (copyright, notice, contact) and the
"More Apps by Antonio" button. Nothing is tracked or stored.
"""
from __future__ import annotations

import html

import streamlit as st

PROFILE_URL = "https://share.streamlit.io/user/antfr99"
ACCENT = "#8b5cf6"
COPYRIGHT = ("© 2026 Antonio Friguglietti. The app's own text is shared under Creative Commons BY-NC 4.0: "
             "free to share and adapt with credit, not for commercial use.")
NOTICE = ("An independent, non-commercial project, not affiliated with or endorsed by any company, product or "
          "person it names; names and trademarks belong to their owners. For learning and reflection only — "
          "not financial, legal, medical or other professional advice. Parts were written with an AI model and "
          "can be wrong or out of date: check the sources. Contact: mythoughtsaime@gmail.com")


def show() -> None:
    """Call once, right after st.set_page_config."""
    with st.container(key="aa_footer_box"):
        _small_print()
        _pill()


def _small_print() -> None:
    """The small print. show() runs at the top of the script, so CSS moves it to the end of the page."""
    lines = [COPYRIGHT, NOTICE]
    st.markdown(
        """
<style>
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > :has(.aa-foot),
.block-container > div > div > :has(.aa-foot) { order:99999; margin-top:2.5rem; }
.aa-foot { font-size:11px; line-height:1.5; text-align:center; opacity:.6; padding:.6rem 0 .2rem;
  border-top:1px solid rgba(128,128,128,.25); }
.aa-foot p { margin:0 0 .25rem 0 !important; font-size:11px !important; }
@media print { .aa-foot { display:none; } }
</style>
<div class="aa-foot">""" + "".join(f"<p>{html.escape(x)}</p>" for x in lines) + "</div>",
        unsafe_allow_html=True,
    )


def _pill() -> None:
    """The "More Apps by Antonio" button, bottom left, linking to the Streamlit profile."""
    st.markdown(
        f"""
<style>
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > :has(.aa-pill) {{ order:99999; }}
div[data-testid="stElementContainer"]:has(.aa-pill),
div.element-container:has(.aa-pill) {{ position:absolute !important; height:0 !important;
  width:0 !important; margin:0 !important; padding:0 !important; }}
.aa-pill {{ position:fixed; left:16px; bottom:14px; z-index:999995; font-size:12.5px;
  font-weight:600; padding:6px 12px; border-radius:999px; text-decoration:none !important;
  color:#fff !important; background:rgba(20,16,32,.88); border:1px solid {ACCENT};
  box-shadow:0 2px 10px rgba(0,0,0,.35); backdrop-filter:blur(4px); }}
.aa-pill:hover {{ background:{ACCENT}; }}
@media print {{ .aa-pill {{ display:none; }} }}
</style>
<a class="aa-pill" href="{PROFILE_URL}" target="_blank" rel="noopener">More Apps by Antonio ↗</a>
""",
        unsafe_allow_html=True,
    )
