from datetime import date

project = "Groupe 05 — Production de sel NaCl"
author = "ESSARRAR Soukaina ; MAJJOUD Majda"
copyright = f"{date.today().year}, {author}"
release = "Version de travail"

language = "fr"
extensions = [
    "sphinx.ext.mathjax",
    "sphinx.ext.githubpages",
]
templates_path = ["_templates"]
exclude_patterns = [
    "_build",
    "Thumbs.db",
    ".DS_Store",
    "02_procede_pfd.rst",
    "03_modelisation.rst",
    "04_dwsim.rst",
    "05_python.rst",
    "07_resultats.rst",
    "08_optimisation.rst",
    "09_conclusion.rst",
    "10_references.rst",
    "11_reproductibilite.rst",
]

html_theme = "alabaster"
html_title = "Étude d'une unité de production de sel NaCl"
html_static_path = ["_static"]
html_css_files = ["custom.css"]
html_theme_options = {
    "fixed_sidebar": True,
    "page_width": "1180px",
    "sidebar_width": "270px",
}
nitpicky = True
numfig = True
