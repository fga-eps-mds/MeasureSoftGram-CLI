# MeasureSoftGram-CLI

## Badges

[![Code Smells](https://sonarcloud.io/api/project_badges/measure?project=fga-eps-mds_2026.2-MeasureSoftGram-CLI&metric=code_smells)](https://sonarcloud.io/summary/new_code?id=fga-eps-mds_2026.2-MeasureSoftGram-CLI)
[![Maintainability Rating](https://sonarcloud.io/api/project_badges/measure?project=fga-eps-mds_2026.2-MeasureSoftGram-CLI&metric=sqale_rating)](https://sonarcloud.io/summary/new_code?id=fga-eps-mds_2026.2-MeasureSoftGram-CLI)
[![Security Rating](https://sonarcloud.io/api/project_badges/measure?project=fga-eps-mds_2026.2-MeasureSoftGram-CLI&metric=security_rating)](https://sonarcloud.io/summary/new_code?id=fga-eps-mds_2026.2-MeasureSoftGram-CLI)
[![Bugs](https://sonarcloud.io/api/project_badges/measure?project=fga-eps-mds_2026.2-MeasureSoftGram-CLI&metric=bugs)](https://sonarcloud.io/summary/new_code?id=fga-eps-mds_2026.2-MeasureSoftGram-CLI)
[![Vulnerabilities](https://sonarcloud.io/api/project_badges/measure?project=fga-eps-mds_2026.2-MeasureSoftGram-CLI&metric=vulnerabilities)](https://sonarcloud.io/summary/new_code?id=fga-eps-mds_2026.2-MeasureSoftGram-CLI)
[![Duplicated Lines (%)](https://sonarcloud.io/api/project_badges/measure?project=fga-eps-mds_2026.2-MeasureSoftGram-CLI&metric=duplicated_lines_density)](https://sonarcloud.io/summary/new_code?id=fga-eps-mds_2026.2-MeasureSoftGram-CLI)
[![Reliability Rating](https://sonarcloud.io/api/project_badges/measure?project=fga-eps-mds_2026.2-MeasureSoftGram-CLI&metric=reliability_rating)](https://sonarcloud.io/summary/new_code?id=fga-eps-mds_2026.2-MeasureSoftGram-CLI)
[![Quality Gate Status](https://sonarcloud.io/api/project_badges/measure?project=fga-eps-mds_2026.2-MeasureSoftGram-CLI&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=fga-eps-mds_2026.2-MeasureSoftGram-CLI)
[![Technical Debt](https://sonarcloud.io/api/project_badges/measure?project=fga-eps-mds_2026.2-MeasureSoftGram-CLI&metric=sqale_index)](https://sonarcloud.io/summary/new_code?id=fga-eps-mds_2026.2-MeasureSoftGram-CLI)
[![Coverage](https://sonarcloud.io/api/project_badges/measure?project=fga-eps-mds_2026.2-MeasureSoftGram-CLI&metric=coverage)](https://sonarcloud.io/summary/new_code?id=fga-eps-mds_2026.2-MeasureSoftGram-CLI)
[![Lines of Code](https://sonarcloud.io/api/project_badges/measure?project=fga-eps-mds_2026.2-MeasureSoftGram-CLI&metric=ncloc)](https://sonarcloud.io/summary/new_code?id=fga-eps-mds_2026.2-MeasureSoftGram-CLI)
[![Downloads](https://static.pepy.tech/badge/msgram)](https://pepy.tech/project/msgram)
[![Downloads](https://static.pepy.tech/badge/msgram/month)](https://pepy.tech/project/msgram)
[![Downloads](https://static.pepy.tech/badge/msgram/week)](https://pepy.tech/project/msgram)
[![PyPI](https://img.shields.io/pypi/v/msgram.svg)](https://pypi.python.org/pypi/msgram/)

> **Este README resume o componente CLI.** A documentação completa do produto — incluindo o uso
> detalhado da CLI, as políticas de contribuição e o código de conduta — é central e vive no
> [MeasureSoftGram Docs](https://fga-eps-mds.github.io/MeasureSoftGram-Docs/).

## O que é

O **MeasureSoftGram-CLI** (pacote [`msgram`](https://pypi.org/project/msgram/)) é a interface de linha de comando do MeasureSoftGram. É o módulo responsável por configurar o modelo de qualidade, extrair métricas de exports do SonarQube/SonarCloud e do GitHub, e calcular localmente os valores das medidas, subcaracterísticas e características do modelo algébrico.

## Como Executar o Projeto

Requisitos: **Python 3.9 ou superior** (o CI de testes e lint roda em 3.10).

### 1. Criar e ativar o ambiente virtual

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Instalar as dependências

```bash
make install
```

*(Equivale a `pip install -r requirements.txt babel` seguido de `make i18n-compile`: instala o próprio pacote em modo editável — o comando `msgram` fica disponível no terminal — e compila as traduções `.mo`. Sem os `.mo`, que não são versionados, a CLI fica sempre em inglês, sem aviso.)*

### 3. Verificar a instalação

```bash
msgram -h
```

### 4. Ver a CLI funcionando (demo)

Para executar o fluxo completo (init, extract e calculate) sobre o dataset de exemplo que vem dentro do pacote (`src/cli/resources/demo_data/`), sem precisar fornecer dados próprios nem acesso à rede:

```bash
msgram demo
```

O resultado é gerado em `./msgram-demo/`. O dataset é um export real do SonarCloud da própria CLI (25/10/2026) e inclui `sqale_debt_ratio`, então a demo calcula a Dívida Técnica (`technical_debt_ratio`). Ele não tem dados do GitHub: medidas como `team_throughput` e `ci_feedback_time` não são calculadas, e a demo avisa quais são.

Para ver o efeito de uma configuração diferente, edite `./msgram-demo/msgram.json` e rode `msgram demo` de novo (apague o arquivo para voltar à configuração padrão).

### 5. Escolher o idioma

A CLI fala inglês e português do Brasil. Grave o idioma uma vez e ele vale para todos os comandos:

```bash
msgram lang pt_BR    # ou: msgram lang en
msgram lang          # mostra o idioma atual e de onde ele vem
msgram lang --reset  # volta a seguir o idioma do sistema
```

A escolha fica em `~/.config/msgram/config.json` (`$XDG_CONFIG_HOME/msgram/` se definido; `%APPDATA%\msgram\` no Windows). A ordem de prioridade é:

1. `MSGRAM_LANG`, para uma execução pontual: `MSGRAM_LANG=en msgram -h`;
2. o idioma gravado pelo `msgram lang`;
3. o idioma do sistema (`LC_ALL`, `LC_MESSAGES`, `LANG` e `LANGUAGE`; `C`/`POSIX` é inglês);
4. inglês.

### 6. Definir pesos do modelo (AHP)

Em vez de editar porcentagens manualmente no `.msgram/msgram.json`, use `msgram weights` para definir os pesos por comparação par a par (AHP). O comando calcula as prioridades, verifica a razão de consistência (CR ≤ 0,10 nos grupos com 3 ou mais itens) e só grava o campo `weight` depois de uma confirmação final:

```bash
msgram weights                                         # percorre todos os grupos do modelo
msgram weights --group characteristics                 # redefine apenas um grupo
msgram weights -cp ./meu-projeto/.msgram               # usa outro diretório de configuração
```

Exemplo de sessão real (`MSGRAM_LANG=pt_BR`, logo após o `msgram init`), redefinindo o grupo de características:

```text
$ msgram weights --group characteristics
──────────────────────────────── MSGram ────────────────────────────────

[Grupo] Características (3 comparações)
(1/3) reliability × maintainability
  Qual é mais importante? [1] reliability  [2] maintainability  [3] igualmente: 3
(2/3) reliability × functional_suitability
  Qual é mais importante? [1] reliability  [2] functional_suitability  [3] igualmente: 1
  Quanto mais importante? [1] moderadamente  [2] fortemente  [3] muito fortemente  [4] extremamente: 1
(3/3) maintainability × functional_suitability
  Qual é mais importante? [1] maintainability  [2] functional_suitability  [3] igualmente: 1
  Quanto mais importante? [1] moderadamente  [2] fortemente  [3] muito fortemente  [4] extremamente: 1
  ✔ Consistência: CR = 0,00

──────────────────────────────── Resumo ────────────────────────────────

Características (CR 0,00)
  reliability × maintainability: igualmente importantes
  reliability × functional_suitability: reliability é moderadamente mais importante
  maintainability × functional_suitability: maintainability é moderadamente mais importante
                                 antes → depois
  reliability                     34 → 43
  maintainability                 33 → 43
  functional_suitability          33 → 14

ℹ Os demais grupos não foram alterados.
Gravar os novos pesos em .msgram/msgram.json? [s/N]: s
✔ Pesos gravados em .msgram/msgram.json.
```

Sem `--group`, o comando mostra antes um cabeçalho com o total de grupos e comparações do modelo e percorre os grupos como `[Grupo 1/N]`, `[Grupo 2/N]`…

---

## Principais Comandos

### Comandos da CLI

| Comando | Descrição |
|---|---|
| `msgram init` | Cria o arquivo de configuração padrão do modelo (`.msgram/msgram.json`) |
| `msgram list` | Lista os parâmetros da configuração atual |
| `msgram weights` | Define os pesos do modelo por comparação par a par (AHP) |
| `msgram extract` | Extrai as métricas suportadas a partir dos arquivos de análise |
| `msgram calculate` | Calcula os valores das entidades do modelo a partir das métricas extraídas |
| `msgram diff` | Calcula e interpreta a diferença entre os tensores planejado (RP) e desenvolvido (RD) |
| `msgram norm_diff` | Calcula a norma de Frobenius da diferença entre os tensores RP e RD |
| `msgram demo` | Executa o pipeline completo sobre o dataset de exemplo embutido |
| `msgram lang` | Mostra ou grava o idioma das mensagens (`en` ou `pt_BR`) |
| `msgram <comando> -h` | Exibe as opções de um comando específico |

### Alvos do Makefile

| Comando | Descrição |
|---|---|
| `make install` | Instala as dependências, incluindo o próprio pacote em modo editável, e compila as traduções |
| `make test` | Roda testes + lint via `tox` |
| `make lint` | Roda `black` e `flake8` via `tox` |
| `make format` | Formata o código com `black` |
| `make build` | Gera os artefatos de distribuição (sdist + wheel) |
| `make clean` | Remove artefatos de build e caches |
| `make i18n-extract` | Atualiza o `msgram.pot` e os `.po` com as mensagens do código (Python 3.12+, para pegar o `_()` dentro de f-string) |
| `make i18n-compile` | Compila os `.po` em `.mo` |
| `make help` | Lista os alvos disponíveis |

As traduções são feitas no Weblate da [Platform](https://github.com/fga-eps-mds/MeasureSoftGram-Platform#traduções-weblate). A cada push no `develop`, o workflow `i18n.yml` roda o `make i18n-extract` e abre (ou atualiza) o PR `i18n/template` quando há mensagem nova; o Weblate devolve as traduções pelo PR `weblate/translations`.

> 📖 **Flags, valores padrão e o fluxo típico de uso de cada subcomando estão na [Referência da CLI](https://fga-eps-mds.github.io/MeasureSoftGram-Docs/docs/referencia-cli/).**

---

## Como Rodar os Testes

```bash
# Testes + lint via tox
make test

# Apenas os linters
make lint
```

Para rodar um arquivo de teste específico com o pytest:

```bash
pip install pytest pytest-cov pytest-mock
pytest tests/unit/test_calculate.py
```

---

## Documentação

A documentação oficial e completa é central: **[MeasureSoftGram Docs](https://fga-eps-mds.github.io/MeasureSoftGram-Docs/)**. Este repositório guarda apenas o código do componente e um resumo. As páginas mais relevantes para esta CLI:

- [Manual de instalação e uso (2026.2)](https://fga-eps-mds.github.io/2026.2-MeasureSoftGram-DOC/docs/produto/manual-instalacao/) — guia para o usuário final (instalação via PyPI, `init`, `weights`, `extract` e `calculate`)
- [Primeiros passos](https://fga-eps-mds.github.io/MeasureSoftGram-Docs/docs/primeiros-passos/) — tutorial da instalação até o primeiro relatório de qualidade
- [Referência da CLI](https://fga-eps-mds.github.io/MeasureSoftGram-Docs/docs/referencia-cli/) — subcomandos, flags, valores padrão e fluxo típico
- [Como usar](https://fga-eps-mds.github.io/MeasureSoftGram-Docs/docs/como-usar/) — uso da CLI, como subir o sistema completo e problemas comuns
- [Componente CLI](https://fga-eps-mds.github.io/MeasureSoftGram-Docs/docs/componente-cli/) — pré-requisitos, setup a partir do código-fonte, testes e publicação no PyPI
- [Como contribuir](https://fga-eps-mds.github.io/MeasureSoftGram-Docs/docs/como-contribuir/) — fluxo de issue/branch/PR, padrão de commits e Definition of Done

## Informações Adicionais

- **PyPI:** [msgram](https://pypi.org/project/msgram/)
- **Docker Hub:** [Core](https://hub.docker.com/r/measuresoftgram/core) · [Service](https://hub.docker.com/r/measuresoftgram/service)
- **Documentação:** [MeasureSoftGram Docs](https://fga-eps-mds.github.io/MeasureSoftGram-Docs/)
- **Guia de Contribuição:** Veja nosso [Guia de Contribuição](https://fga-eps-mds.github.io/MeasureSoftGram-Docs/docs/como-contribuir) e o arquivo [CONTRIBUTING.md](./CONTRIBUTING.md).
- **Demais repositórios do produto:**
  - [Core](https://github.com/fga-eps-mds/MeasureSoftGram-Core)
  - [Service](https://github.com/fga-eps-mds/MeasureSoftGram-Service)
  - [Front Web](https://github.com/fga-eps-mds/MeasureSoftGram-Front)
  - [Action](https://github.com/fga-eps-mds/MeasureSoftGram-Action)
  - [Parser](https://github.com/fga-eps-mds/MeasureSoftGram-Parser)
  - [Docs](https://github.com/fga-eps-mds/MeasureSoftGram-Docs)

## Contribuição

As políticas de contribuição são as mesmas para todos os repositórios do produto e estão em **[Guia de Contribuição e Padrões](https://fga-eps-mds.github.io/MeasureSoftGram-Docs/docs/como-contribuir)**. Consulte também o [CONTRIBUTING.md](./CONTRIBUTING.md) deste repositório.

## Código de Conduta

Este projeto segue o **[Código de Conduta](https://fga-eps-mds.github.io/MeasureSoftGram-Docs/docs/codigo-de-conduta)** do MeasureSoftGram, único para todos os repositórios. Veja também o [code_of_conduct.md](./code_of_conduct.md).

## Licença

Este projeto é distribuído sob a licença [AGPL-3.0](./LICENSE).
