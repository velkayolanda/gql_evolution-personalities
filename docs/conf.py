import os
import sys

sys.path.insert(0, os.path.abspath(".."))

project = "gql_personalities"
copyright = "2026, velkayolanda"
author = "velkayolanda"
release = "0.0.1"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "myst_parser",
]

html_theme = "furo"
autosummary_generate = True

# Strawberry a uoishelpers používají rekurzivní lazy type annotations, které způsobují
# RecursionError při Sphinxové introspekci (get_type_hints() → __eq__ rekurze).
# Mockováním se zabráni skutečnému importu těchto balíčků během buildu docs.
autodoc_mock_imports = ["strawberry", "uoishelpers", "sqlalchemy", "asyncpg"]
autodoc_typehints = "none"

# autodoc — zobraz i privátní members, zachovej pořadí v kódu
autodoc_default_options = {
    "members": True,
    "undoc-members": True,
    "show-inheritance": True,
}
autodoc_member_order = "bysource"

# myst_parser — povolí .md soubory vedle .rst
source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}

exclude_patterns = [
    "_build",
    "source",
    # Strawberry lazy annotations způsobují RecursionError v autodoc get_type_hints()
    "api/src.GraphTypeDefinitions*",
]
