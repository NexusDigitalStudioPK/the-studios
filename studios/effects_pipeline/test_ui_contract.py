from __future__ import annotations

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

UI = Path(__file__).with_name("ui")


class _Ids(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for key, value in attrs:
            if key == "id" and value:
                self.ids.append(value)


class EffectsUiContractTests(unittest.TestCase):
    def test_html_ids_are_unique(self) -> None:
        parser = _Ids()
        parser.feed((UI / "index.html").read_text(encoding="utf-8"))
        duplicates = sorted({value for value in parser.ids if parser.ids.count(value) > 1})
        self.assertFalse(duplicates, f"Duplicate UI element IDs: {duplicates}")

    def test_javascript_dom_references_exist_in_html(self) -> None:
        parser = _Ids()
        parser.feed((UI / "index.html").read_text(encoding="utf-8"))
        available = set(parser.ids)
        referenced: set[str] = set()
        for path in (UI / "main.js", UI / "ui.js"):
            source = path.read_text(encoding="utf-8")
            referenced.update(re.findall(r"(?:\$|byId)\(['\"]([A-Za-z][\w-]*)['\"]\)", source))
        missing = sorted(referenced - available)
        self.assertFalse(missing, f"JavaScript references missing HTML IDs: {missing}")

    def test_entry_module_dependencies_exist(self) -> None:
        source = (UI / "main.js").read_text(encoding="utf-8")
        imports = re.findall(r"from\s+['\"]\.\/([^'\"]+)['\"]", source)
        missing = [name for name in imports if not (UI / name).is_file()]
        self.assertFalse(missing, f"Missing JavaScript modules: {missing}")

    def test_entry_page_loads_one_module_entrypoint(self) -> None:
        html = (UI / "index.html").read_text(encoding="utf-8")
        self.assertIn('<script type="module" src="main.js"></script>', html)
        self.assertNotIn('src="sfx.js"', html)
        self.assertNotIn('src="state.js"', html)


if __name__ == "__main__":
    unittest.main()
