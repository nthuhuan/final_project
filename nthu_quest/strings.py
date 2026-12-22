"""Load editable display text independently of game/map/save identifiers."""
import json
from pathlib import Path


TEXT_FILE = Path(__file__).resolve().parents[1] / "game-text.json"


class TextCatalog:
    def __init__(self, path=TEXT_FILE):
        self.path = Path(path)
        try:
            with self.path.open(encoding="utf-8-sig") as source:
                data = json.load(source)
            self.labels = data["labels"]
            sections = data["text"]
            if not isinstance(self.labels, dict) or not isinstance(sections, dict):
                raise ValueError("labels and text must be objects")
            self.messages = {}
            for section, entries in sections.items():
                if not isinstance(entries, dict):
                    raise ValueError(f"text.{section} must be an object")
                for key, value in entries.items():
                    if not isinstance(value, str):
                        raise ValueError(f"text.{section}.{key} must be a string")
                    self.messages[f"{section}.{key}"] = value
            if not all(isinstance(value, str) for value in self.labels.values()):
                raise ValueError("all labels must be strings")
        except (OSError, ValueError, KeyError, TypeError) as error:
            raise ValueError(f"Cannot load display text {self.path}: {error}") from error

    def label(self, value):
        value = str(value)
        return self.labels.get(value, value)

    def text(self, key, **values):
        try:
            template = self.messages[key]
        except KeyError as error:
            raise KeyError(f"Missing display text {key!r} in {self.path}") from error
        if not values:
            return template
        # Localize stable identifiers only at the presentation boundary.
        values = {name: self.label(value) if isinstance(value, str) else value
                  for name, value in values.items()}
        try:
            return template.format_map(values)
        except (KeyError, ValueError, IndexError, AttributeError) as error:
            raise ValueError(f"Invalid display text {key!r} in {self.path}: {error}") from error


_catalog = TextCatalog()


def tr(key, **values):
    """Read a message, optionally substituting named {parameters}."""
    return _catalog.text(key, **values)


def label(value):
    """Display a stable map/form identifier without changing its stored value."""
    return _catalog.label(value)
