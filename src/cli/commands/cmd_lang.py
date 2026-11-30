import os
import sys
from pathlib import Path

from src.cli.i18n import (
    LANGUAGE_NAMES,
    _,
    available_languages,
    config_file,
    current_language,
    language_source,
    normalize_language,
    reset_language,
    save_language,
)
from src.cli.utils import print_error, print_info, print_success, print_warn


def _display_path(path: Path) -> str:
    home = Path.home()
    try:
        return f"~/{path.relative_to(home)}"
    except ValueError:
        return str(path)


def _label(language: str) -> str:
    name = LANGUAGE_NAMES.get(language)
    return f"{language} ({name})" if name else language


def _warn_env_override(saved: str | None):
    override = os.environ.get("MSGRAM_LANG", "").strip()
    if override and normalize_language(override) != saved:
        print_warn(
            _(
                "MSGRAM_LANG={value} is set in this terminal and takes precedence "
                "over the saved language. Run `unset MSGRAM_LANG` to use it."
            ).format(value=override)
        )


def _show_language():
    language = normalize_language(current_language()) or "en"
    sources = {
        "env": _("from the MSGRAM_LANG variable"),
        "saved": _("saved in {path}").format(path=_display_path(config_file())),
        "system": _("from the system locale"),
        "default": _("default"),
    }
    print_info(
        _("Current language: {language}, {source}").format(
            language=_label(language), source=sources[language_source()]
        )
    )
    print_info(
        _("Available: {languages}").format(languages=", ".join(available_languages()))
    )
    print_info(_("To change it, use: msgram lang <language>"))


def command_lang(args):
    language = args.get("language")

    if args.get("reset"):
        reset_language()
        print_success(_("Language back to automatic (system locale)."))
        _warn_env_override(None)
        return

    if not language:
        _show_language()
        return

    normalized = normalize_language(language)
    if not normalized:
        print_error(
            _("Unsupported language: {language}. Available: {languages}").format(
                language=language, languages=", ".join(available_languages())
            )
        )
        sys.exit(1)

    save_language(normalized)
    print_success(
        _("msgram language set to {language}.").format(language=_label(normalized))
    )
    _warn_env_override(normalized)
