import gettext
import json
import os
from functools import lru_cache
from pathlib import Path

DOMAIN = "msgram"
LOCALE_DIR = Path(__file__).resolve().parent / "locale"
CONFIG_FILENAME = "config.json"
LANGUAGE_NAMES = {"en": "English", "pt_BR": "Português (Brasil)"}


def N_(message: str) -> str:
    return message


def _env(var: str) -> str:
    return os.environ.get(var, "").strip()


def _is_c_locale(value: str) -> bool:
    return value.split(".")[0].split("@")[0].upper() in ("C", "POSIX")


def _with_fallback(languages: list[str]) -> tuple[str, ...]:
    return (*(lang.replace("-", "_") for lang in languages if lang), "en")


def available_languages() -> tuple[str, ...]:
    catalogs = sorted(
        {
            path.parent.parent.name
            for suffix in ("mo", "po")
            for path in LOCALE_DIR.glob(f"*/LC_MESSAGES/{DOMAIN}.{suffix}")
        }
    )
    return ("en", *catalogs)


def normalize_language(value: str | None) -> str | None:
    if not value:
        return None
    wanted = value.strip().split(".")[0].replace("-", "_").lower()
    languages = available_languages()
    exact = [lang for lang in languages if lang.lower() == wanted]
    if exact:
        return exact[0]
    by_base = [lang for lang in languages if lang.split("_")[0].lower() == wanted]
    return by_base[0] if len(by_base) == 1 else None


def config_dir() -> Path:
    if os.name == "nt" and _env("APPDATA"):
        return Path(_env("APPDATA")) / "msgram"
    base = _env("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "msgram"


def config_file() -> Path:
    return config_dir() / CONFIG_FILENAME


def _read_config(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


@lru_cache(maxsize=8)
def _saved_language_at(path: str, mtime: float) -> str | None:
    return normalize_language(_read_config(Path(path)).get("language"))


def saved_language() -> str | None:
    path = config_file()
    try:
        mtime = path.stat().st_mtime
    except OSError:
        return None
    return _saved_language_at(str(path), mtime)


def _write_config(data: dict) -> Path:
    path = config_file()
    if data:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    elif path.exists():
        path.unlink()
    _saved_language_at.cache_clear()
    return path


def save_language(language: str) -> Path:
    data = _read_config(config_file())
    data["language"] = language
    return _write_config(data)


def reset_language() -> Path:
    data = _read_config(config_file())
    data.pop("language", None)
    return _write_config(data)


def _system_languages() -> tuple[str, ...]:
    locale = next(
        (_env(var) for var in ("LC_ALL", "LC_MESSAGES", "LANG") if _env(var)), ""
    )
    if not locale or _is_c_locale(locale):
        return ("en",)
    language_list = _env("LANGUAGE")
    if language_list:
        return _with_fallback(language_list.split(":"))
    return _with_fallback([locale])


def language_source() -> str:
    override = _env("MSGRAM_LANG")
    if override:
        return "env"
    if saved_language():
        return "saved"
    return "system" if _system_languages() != ("en",) else "default"


def _get_languages() -> tuple[str, ...]:
    override = _env("MSGRAM_LANG")
    if override:
        return ("en",) if _is_c_locale(override) else _with_fallback([override])
    saved = saved_language()
    if saved:
        return _with_fallback([saved])
    return _system_languages()


@lru_cache(maxsize=8)
def _load_translation(languages: tuple[str, ...]) -> gettext.NullTranslations:
    return gettext.translation(
        DOMAIN,
        localedir=str(LOCALE_DIR),
        languages=list(languages),
        fallback=True,
    )


def _translation() -> gettext.NullTranslations:
    return _load_translation(_get_languages())


def _(message: str) -> str:
    """Translate a message using the active CLI language."""
    return _translation().gettext(message)


def ngettext(singular: str, plural: str, n: int) -> str:
    return _translation().ngettext(singular, plural, n)


def current_language() -> str:
    return _translation().info().get("language", "en")


def format_decimal(value: float, digits: int = 2) -> str:
    text = f"{value:.{digits}f}"
    return text.replace(".", ",") if current_language().startswith("pt") else text
