import subprocess

import pytest

LANGUAGE_VARS = ("MSGRAM_LANG", "LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG")


@pytest.fixture
def run(tmp_path, msgram_env):
    base = {k: v for k, v in msgram_env.items() if k not in LANGUAGE_VARS}
    base.update(XDG_CONFIG_HOME=str(tmp_path / "xdg"), LOG="error")

    def _run(*args, **language):
        result = subprocess.run(
            ["msgram", "--theme", "light", *map(str, args)],
            cwd=tmp_path,
            env={**base, **language},
            capture_output=True,
            text=True,
            timeout=120,
        )
        output = result.stdout + result.stderr
        assert "Traceback" not in output, output
        return result, output

    return _run


def assert_portuguese_help(output):
    assert output.lstrip().startswith("uso: msgram"), output
    assert "usage:" not in output
    assert "show this help message and exit" not in output
    assert "mostra esta mensagem de ajuda e sai" in output


def assert_english_help(output):
    assert output.lstrip().startswith("usage: msgram"), output
    assert "uso:" not in output
    assert "show this help message and exit" in output


@pytest.mark.us("US37.01-CA3")
@pytest.mark.parametrize(
    "language",
    [{"MSGRAM_LANG": "pt_BR"}, {"LANG": "pt_BR.UTF-8"}, {"LC_ALL": "pt_BR.UTF-8"}],
    ids=["MSGRAM_LANG", "LANG", "LC_ALL"],
)
def test_ajuda_em_portugues_pela_configuracao_do_terminal(run, language):
    result, output = run("--help", **language)
    assert result.returncode == 0
    assert_portuguese_help(output)


@pytest.mark.us("US37.01-CA3")
def test_erro_de_comando_em_portugues(run):
    result, output = run("calculate", "--xx", MSGRAM_LANG="pt_BR")
    assert result.returncode != 0
    assert "erro: argumentos não reconhecidos: --xx" in output
    assert "unrecognized arguments" not in output


@pytest.mark.us("US37.01-CA3")
def test_erro_da_cli_em_portugues(run, tmp_path):
    missing = tmp_path / "nao-existe"
    _, output = run("calculate", "-ep", missing, "-cp", missing, MSGRAM_LANG="pt_BR")
    assert "O arquivo não foi encontrado" in output
    assert "was not found" not in output


@pytest.mark.us("US37.01-CA3")
def test_sem_configuracao_a_ajuda_fica_em_ingles(run):
    result, output = run("--help")
    assert result.returncode == 0
    assert_english_help(output)


@pytest.mark.us("US37.01-CA3")
def test_idioma_gravado_vale_para_os_proximos_comandos(run):
    result, output = run("lang", "pt_BR")
    assert result.returncode == 0
    assert "pt_BR" in output

    _, output = run("--help")
    assert_portuguese_help(output)

    _, output = run("lang")
    assert "Idioma atual: pt_BR" in output

    _, output = run("--help", MSGRAM_LANG="en")
    assert_english_help(output)

    assert run("lang", "--reset")[0].returncode == 0
    _, output = run("--help")
    assert_english_help(output)


@pytest.mark.us("US37.01-CA5")
@pytest.mark.parametrize(
    "language",
    [{"MSGRAM_LANG": "fr"}, {"LANG": "de_DE.UTF-8"}, {"LANG": "C"}],
    ids=["MSGRAM_LANG-fr", "LANG-de_DE", "LANG-C"],
)
def test_idioma_sem_traducao_cai_no_ingles(run, language):
    result, output = run("--help", **language)
    assert result.returncode == 0
    assert_english_help(output)


@pytest.mark.us("US37.01-CA5")
def test_idioma_sem_traducao_nao_e_gravado(run):
    result, output = run("lang", "fr")
    assert result.returncode == 1
    assert "Unsupported language: fr" in output
    assert "en, pt_BR" in output

    _, output = run("--help")
    assert_english_help(output)


@pytest.mark.us("US37.01-CA5")
@pytest.mark.parametrize(
    "command",
    ["init", "demo", "list", "weights", "extract", "calculate", "norm_diff", "diff"],
)
def test_ajuda_dos_comandos_em_portugues_sem_texto_vazio(run, command):
    result, output = run(command, "--help", MSGRAM_LANG="pt_BR")
    assert result.returncode == 0
    assert output.lstrip().startswith(f"uso: msgram {command}"), output
    assert "show this help message and exit" not in output
    assert "options:" not in output
    assert "opções:" in output
