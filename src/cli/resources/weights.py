"""Validação dos pesos do msgram.json (DOC#302).

Em cada grupo (as características, as subcaracterísticas de uma característica
e as medidas de uma subcaracterística) os pesos devem somar 100.
"""

from core.weights import (
    EXPECTED_SUM,
    MAX_WEIGHT,
    MIN_WEIGHT,
    WeightError,
    WeightErrorKind,
    find_weight_errors,
)

from src.cli.i18n import _
from src.cli.resources.weight_groups import list_groups
from src.cli.utils import print_error, print_output


def _format_number(value) -> str:
    return f"{value:g}"


def _format_value(value) -> str:
    if value is None:
        return _("missing")
    if isinstance(value, str):
        return f'"{value}"'
    return str(value)


def _describe(error: WeightError, group_label: str) -> str:
    if error.kind is WeightErrorKind.INVALID_WEIGHT:
        return _(
            "{group}: the weight of {entity} is {value} "
            "(expected a number between {min} and {max})"
        ).format(
            group=group_label,
            entity=error.entity,
            value=_format_value(error.value),
            min=MIN_WEIGHT,
            max=MAX_WEIGHT,
        )
    if error.kind is WeightErrorKind.EMPTY_GROUP:
        return _("{group}: the group has no entity (expected at least one)").format(
            group=group_label
        )
    return _("{group}: the sum is {total} (expected {expected})").format(
        group=group_label,
        total=_format_number(error.total),
        expected=EXPECTED_SUM,
    )


def validate_weights(config: dict) -> list:
    """Devolve a lista de problemas de peso de todos os grupos do config."""
    labels = {group.path: group.label for group in list_groups(config)}
    return [
        _describe(error, labels[error.group_path])
        for error in find_weight_errors(config)
    ]


def format_weight_errors(errors: list, config_file) -> list:
    """Linhas da mensagem de erro, no formato do protótipo da DOC#302."""
    return (
        [_("Invalid weights in {file}").format(file=config_file)]
        + [f"  • {error}" for error in errors]
        + [_("  Fix the file or use: msgram weights")]
    )


def print_weight_errors(errors: list, config_file) -> None:
    first, *rest = format_weight_errors(errors, config_file)
    print_error(first)
    for line in rest:
        print_output(line, "error")
