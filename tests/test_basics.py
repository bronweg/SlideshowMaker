import json

from conftest import REPO_ROOT


def test_imports_placement():
    import placement

    assert callable(placement.create_slideshow)


def test_imports_slideshow_maker(monkeypatch):
    # config_log reads ./logging.conf relative to the working directory.
    monkeypatch.chdir(REPO_ROOT)
    import SlideshowMaker

    assert SlideshowMaker.SlideshowCreator


def test_locales_same_keys():
    keys = {
        path.stem: set(json.loads(path.read_text(encoding="utf-8")))
        for path in (REPO_ROOT / "locales").glob("*.json")
        if path.stem != "language_codes"
    }
    assert set(keys) == {"en", "he", "ru"}
    for lang, lang_keys in keys.items():
        assert lang_keys == keys["en"], f"{lang} differs from en"
