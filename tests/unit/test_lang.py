import json

import pytest
from babel.messages import pofile

from src.cli import i18n
from src.cli.argparse_i18n import ARGPARSE_MESSAGES
from src.cli.commands.cmd_lang import command_lang
from src.cli.parsers import create_parser
from tests.unit.cli_output import normalize_cli_output

PT_PO = i18n.LOCALE_DIR / "pt_BR" / "LC_MESSAGES" / f"{i18n.DOMAIN}.po"


@pytest.fixture
def no_env_language(monkeypatch):
    for var in ("MSGRAM_LANG", "LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
        monkeypatch.delenv(var, raising=False)


def run_lang(capsys, **args):
    command_lang({"language": None, "reset": False, **args})
    return normalize_cli_output(capsys.readouterr().out)


@pytest.mark.parametrize(
    "value, expected",
    [
        ("pt_BR", "pt_BR"),
        ("pt-BR", "pt_BR"),
        ("pt_br", "pt_BR"),
        ("pt", "pt_BR"),
        ("pt_BR.UTF-8", "pt_BR"),
        ("en", "en"),
        ("EN", "en"),
        ("en_US", None),
        ("fr", None),
        ("", None),
        (None, None),
    ],
)
def test_normalize_language(value, expected):
    assert i18n.normalize_language(value) == expected


def test_config_file_follows_xdg_config_home(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    assert i18n.config_file() == tmp_path / "msgram" / "config.json"


def test_saved_language_is_used_without_repeating_it(no_env_language):
    i18n.save_language("pt_BR")
    assert i18n._("Extract supported metrics") == "Extrai métricas suportadas"
    assert i18n.language_source() == "saved"


def test_saved_language_wins_over_system_locale(no_env_language, monkeypatch):
    monkeypatch.setenv("LANG", "pt_BR.UTF-8")
    i18n.save_language("en")
    assert i18n._("Extract supported metrics") == "Extract supported metrics"


def test_msgram_lang_wins_over_saved_language(no_env_language, monkeypatch):
    i18n.save_language("pt_BR")
    monkeypatch.setenv("MSGRAM_LANG", "en")
    assert i18n._("Extract supported metrics") == "Extract supported metrics"
    assert i18n.language_source() == "env"


def test_reset_removes_the_saved_language(no_env_language):
    i18n.save_language("pt_BR")
    i18n.reset_language()
    assert not i18n.config_file().exists()
    assert i18n.saved_language() is None
    assert i18n.language_source() == "default"


def test_reset_keeps_other_settings(no_env_language):
    i18n.config_file().parent.mkdir(parents=True)
    i18n.config_file().write_text(json.dumps({"language": "pt_BR", "other": 1}))
    i18n.reset_language()
    assert json.loads(i18n.config_file().read_text()) == {"other": 1}


@pytest.mark.parametrize("content", ["{not json", '["pt_BR"]', '{"language": "fr"}'])
def test_invalid_config_is_ignored(no_env_language, content):
    i18n.config_file().parent.mkdir(parents=True)
    i18n.config_file().write_text(content)
    assert i18n.saved_language() is None
    assert i18n._("Extract supported metrics") == "Extract supported metrics"


def test_lang_command_saves_and_answers_in_the_new_language(no_env_language, capsys):
    output = run_lang(capsys, language="pt")

    assert "Idioma do msgram definido como pt_BR (Português (Brasil))." in output
    assert json.loads(i18n.config_file().read_text()) == {"language": "pt_BR"}


def test_lang_command_shows_current_language_and_source(no_env_language, capsys):
    run_lang(capsys, language="pt_BR")
    output = run_lang(capsys)

    assert "Idioma atual: pt_BR (Português (Brasil)), salvo em" in output
    assert "Disponíveis: en, pt_BR" in output


def test_lang_command_reset(no_env_language, capsys):
    run_lang(capsys, language="pt_BR")
    output = run_lang(capsys, reset=True)

    assert "Language back to automatic (system locale)." in output
    assert not i18n.config_file().exists()


def test_lang_command_rejects_unsupported_language(no_env_language, capsys):
    with pytest.raises(SystemExit) as exit_info:
        run_lang(capsys, language="fr")

    assert exit_info.value.code == 1
    output = normalize_cli_output(capsys.readouterr().out)
    assert "Unsupported language: fr. Available: en, pt_BR" in output
    assert not i18n.config_file().exists()


def test_lang_command_warns_when_msgram_lang_overrides(
    no_env_language, monkeypatch, capsys
):
    monkeypatch.setenv("MSGRAM_LANG", "en")
    output = run_lang(capsys, language="pt_BR")

    assert "MSGRAM_LANG=en is set in this terminal" in output


def test_lang_subcommand_is_parsed():
    args = create_parser().parse_args(["lang", "pt_BR"])
    assert (args.command, args.language, args.reset) == ("lang", "pt_BR", False)

    args = create_parser().parse_args(["lang", "--reset"])
    assert (args.language, args.reset) == (None, True)


def test_argparse_texts_follow_the_language(monkeypatch, capsys):
    monkeypatch.setenv("MSGRAM_LANG", "pt_BR")
    help_text = create_parser().format_help()
    assert help_text.startswith("uso: msgram")
    assert "opções:" in help_text
    assert "mostra esta mensagem de ajuda e sai" in help_text

    with pytest.raises(SystemExit):
        create_parser().parse_args(["calculate", "--nao-existe"])
    output = normalize_cli_output(capsys.readouterr().out)
    assert "argumentos não reconhecidos: --nao-existe" in output


def test_pt_br_catalog_is_complete():
    with PT_PO.open("rb") as po_file:
        catalog = pofile.read_po(po_file, locale="pt_BR")

    untranslated = [
        message.id
        for message in catalog
        if message.id
        and (
            message.fuzzy
            or not all(
                message.string
                if isinstance(message.string, tuple)
                else [message.string]
            )
        )
    ]
    assert untranslated == []
    assert all(catalog.get(message) is not None for message in ARGPARSE_MESSAGES)


@pytest.mark.parametrize("catalog", ["msgram.mo", "msgram.po"])
def test_available_languages_finds_installed_or_source_catalog(
    monkeypatch, tmp_path, catalog
):
    messages = tmp_path / "pt_BR" / "LC_MESSAGES"
    messages.mkdir(parents=True)
    (messages / catalog).write_bytes(b"")
    (tmp_path / "fr" / "LC_MESSAGES").mkdir(parents=True)
    monkeypatch.setattr(i18n, "LOCALE_DIR", tmp_path)
    assert i18n.available_languages() == ("en", "pt_BR")
