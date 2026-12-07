import csv
import json
import logging
import re
import sys
from pathlib import Path

from anytree import Node, RenderTree

from staticfiles import DEFAULT_PRE_CONFIG as pre_config

from src.cli.i18n import _
from src.cli.jsonReader import open_json_file, read_multiple_files
from src.cli.resources.characteristic import calculate_characteristics
from src.cli.resources.measure import (
    calculate_measures,
    get_measures_without_source_data,
    is_legacy_sonar_extraction,
)
from src.cli.resources.tsqmi import calculate_tsqmi
from src.cli.resources.weights import print_weight_errors, validate_weights
from src.cli.resources.subcharacteristic import calculate_subcharacteristics
from src.cli.utils import (
    clear_console,
    color_tag,
    print_error,
    print_info,
    print_output,
    print_panel,
    print_rule,
    print_success,
    generate_table,
    console,
    print_warn,
    make_progress_bar,
)
from rich.columns import Columns
from rich.panel import Panel
from rich.align import Align
from src.cli.exceptions import exceptions
from src.config.settings import DEFAULT_CONFIG_PATH, FILE_CONFIG
from src.cli.resources.perf_eff_measure import calculate_perf_eff_measures

logger = logging.getLogger("msgram")


def read_config_file(config_path):
    try:
        return open_json_file(config_path / FILE_CONFIG)
    except exceptions.MeasureSoftGramCLIException as e:
        print_error(
            _("Error reading msgram.json config file in {path}: {error}\n").format(
                path=config_path, error=e
            )
        )
        print_rule()
        exit(1)


# calculate_sonar
# calculate_github


def warn_measures_without_source_data(skipped_by_file, warnings):
    """Avisa uma vez as medidas que ficaram sem dados da fonte em todos os arquivos."""
    if not skipped_by_file:
        return
    common = set(skipped_by_file[0]).intersection(*skipped_by_file[1:])
    by_source = {}
    for measure_key, source_name in skipped_by_file[0].items():
        if measure_key in common:
            by_source.setdefault(source_name, []).append(measure_key)
    for source_name, measure_keys in by_source.items():
        message = _(
            "No {source} metrics in the extracted files. These configured "
            "measures were not calculated: {measures}"
        ).format(source=source_name, measures=", ".join(measure_keys))
        print_warn(message)
        warnings.append(message)


def _calculate_file(json_data, file_name, config, warnings, skipped_by_file):
    if file_name.startswith("perf-eff_"):
        return calculate_perf_eff_measures(file_name[len("perf-eff_") :], json_data)
    if file_name.startswith("github_"):
        file_name = file_name[len("github_") :]
    skipped_by_file.append(get_measures_without_source_data(json_data, config))
    return calculate_all(json_data, file_name, config, warnings)


def _calculate_directory(extracted_path, config, warnings, skipped_by_file):
    files = list(extracted_path.glob("*.metrics"))
    if not files:
        print_warn(_("No metrics files found in {path}").format(path=extracted_path))
        return [], False

    data_calculated = []
    with make_progress_bar() as progress_bar:
        task_calc = progress_bar.add_task(_("Calculating metrics: "), total=len(files))
        for file, file_name in read_multiple_files(extracted_path, "metrics"):
            data_calculated.append(
                _calculate_file(file, file_name, config, warnings, skipped_by_file)
            )
            progress_bar.advance(task_calc)
    return data_calculated, True


def _calculate_single_file(extracted_path, config, warnings, skipped_by_file):
    try:
        json_data = open_json_file(extracted_path)
    except exceptions.MeasureSoftGramCLIException as e:
        print_error(
            _("Error calculating {path}: {error}\n").format(
                path=extracted_path, error=e
            )
        )
        return [], False
    return [
        _calculate_file(
            json_data, extracted_path.name, config, warnings, skipped_by_file
        )
    ], True


def calculate_metrics(extracted_path, config):
    """Calcula os arquivos extraídos. Retorna (resultados, sucesso, avisos)."""
    warnings = []
    skipped_by_file = []

    if not extracted_path.is_file():
        data_calculated, success = _calculate_directory(
            extracted_path, config, warnings, skipped_by_file
        )
    else:
        data_calculated, success = _calculate_single_file(
            extracted_path, config, warnings, skipped_by_file
        )

    if not success:
        return data_calculated, False, warnings

    warn_measures_without_source_data(skipped_by_file, warnings)
    return data_calculated, True, warnings


def command_calculate(args):
    try:
        output_format: str = args["output_format"]
        # input_format: str = args["input_format"]
        config_path = args["config_path"]
        extracted_path = args["extracted_path"]

    except KeyError as e:
        logger.error(f"KeyError: args[{e}] - non-existent parameters")
        print_error(
            _("KeyError: args[{error}] - non-existent parameters").format(error=e)
        )
        exit(1)

    clear_console()
    print_rule(_("Calculate"))
    print_info(_("> Reading config file:"))

    config = read_config_file(config_path)
    weight_errors = validate_weights(config)
    if weight_errors:
        # DOC#302: pesos inválidos impedem o cálculo
        print_weight_errors(weight_errors, config_path / FILE_CONFIG)
        print_rule()
        sys.exit(1)

    print_info(_("\n> Reading extracted files:"))

    data_calculated, success, warnings = calculate_metrics(extracted_path, config)

    if not success:
        # nada foi calculado (sem .metrics ou arquivo inválido); o motivo já foi impresso
        print_rule()
        sys.exit(1)

    if warnings:
        print_warn(
            _("\nCalculations finished with {count} warning(s), see above.").format(
                count=len(warnings)
            )
        )
    else:
        print_success(_("\nAll calculations performed successfully!"))

    show_results(output_format, data_calculated, config_path, config)
    print_rule()

    print_panel(
        title=_("Done"),
        menssage=_(
            "> See the publications for more information: \n"
            "https://dl.acm.org/doi/10.1145/3239235.3267438 \n"
            "https://dl.acm.org/doi/10.1145/3422392.3422450 \n"
        ),
    )


def calculate_all(json_data, file_name, config, warnings: list | None = None):
    if is_legacy_sonar_extraction(json_data):
        message = _(
            "{file} does not record the component types (FIL, UTS, TRK). "
            "Run msgram extract again to calculate the per-file measures like the Service does."
        ).format(file=file_name)
        print_warn(message)
        if warnings is not None:
            warnings.append(message)
    data_measures, _unused = calculate_measures(json_data, config, warnings)
    data_subcharacteristics, _unused = calculate_subcharacteristics(
        config, data_measures["measures"]
    )
    data_characteristics, _unused = (
        calculate_characteristics(config, data_subcharacteristics["subcharacteristics"])
        if data_subcharacteristics["subcharacteristics"]
        else ([], [])
    )
    data_tsqmi, _unused = (
        calculate_tsqmi(config, data_characteristics["characteristics"])
        if data_characteristics
        else ([], [])
    )

    version_match = re.search(r"\d{1,2}-\d{1,2}-\d{4}-\d{1,2}-\d{1,2}", file_name)
    version = version_match[0] if version_match else ""
    if version:
        repository = file_name.split(version)[0][:-1]
    else:
        repository = file_name.replace("-extracted.metrics", "")

    return {
        "repository": [{"key": "repository", "value": repository}],
        "version": [{"key": "version", "value": version}] if version else [],
        "measures": data_measures["measures"] if data_measures else [],
        "subcharacteristics": (
            data_subcharacteristics["subcharacteristics"]
            if data_subcharacteristics
            else []
        ),
        "characteristics": (
            data_characteristics["characteristics"] if data_characteristics else []
        ),
        "tsqmi": data_tsqmi["tsqmi"] if data_tsqmi else [],
    }


def show_results(output_format, data_calculated, config_path, config=None):

    if len(data_calculated) == 0:
        print_warn(
            _(
                "WARNING: No extracted file read so no {output_format} was generated!"
            ).format(output_format=output_format)
        )
        return

    if output_format == "tabular":
        show_tabulate(data_calculated[0])

    elif output_format == "raw":
        print_output(data_calculated[0])

    elif output_format == "tree":
        show_tree(data_calculated[0], config or pre_config)

    elif output_format == "csv":
        print_info(_("Exporting CSV..."))
        export_csv(data_calculated, config_path)

    elif output_format == "json":
        print_info(_("Exporting JSON..."))
        export_json(data_calculated, config_path)


def show_tabulate(data_calculated):
    tsqmi = data_calculated["tsqmi"][0]
    characteristics = {c["key"]: c["value"] for c in data_calculated["characteristics"]}
    subcharacteristics = {
        sc["key"]: sc["value"] for sc in data_calculated["subcharacteristics"]
    }
    measures = {m["key"]: m["value"] for m in data_calculated["measures"]}

    # Generates tables without printing them
    t_measures = generate_table(measures, "measures", "measures")
    t_subchar = generate_table(
        subcharacteristics, "subcharacteristics", "subcharacteristics"
    )
    t_char = generate_table(characteristics, "characteristics", "characteristics")

    # Highlight the main TSQMI score
    tsqmi_panel = Panel(
        Align.center(f"[bold cyan]{tsqmi['value']}[/bold cyan]"),
        title=f"[bold]{_('TSQMI Score')}[/bold]",
        border_style="cyan",
        padding=(1, 5),
    )

    console.print("\n")
    console.print(Align.center(tsqmi_panel))
    console.print("\n")

    # Render tables side by side
    columns = Columns([t_char, t_subchar, t_measures], expand=True, equal=True)
    console.print(columns)
    console.print("\n")


def get_obj_by_element(object_list: list, element_key: str, element_to_find):
    return next((obj for obj in object_list if obj[element_key] == element_to_find), {})


def configured_entities(config_entries: list, calculated: list):
    """Yields (config_entry, calculated_entity) for the entries that were calculated,
    following the order of the user's msgram.json and matching by key."""
    for entry in config_entries:
        entity = get_obj_by_element(calculated, "key", entry["key"])
        if entity:
            yield entry, entity


def add_measure_nodes(parent, measures_c, measures):
    tree_muted = color_tag("muted")
    for _entry, measure in configured_entities(measures_c, measures):
        Node(f"{tree_muted}{measure['key']} {measure['value']}", parent=parent)


def add_subcharacteristic_nodes(parent, subchars_c, subcharacteristics, measures):
    tree_accent = color_tag("accent")
    for subchar_c, subchar in configured_entities(subchars_c, subcharacteristics):
        sub_char_tree = Node(
            f"{tree_accent}{subchar['key']} {subchar['value']}", parent=parent
        )
        add_measure_nodes(sub_char_tree, subchar_c["measures"], measures)


def show_tree(data_calculated, config):
    tsqmi = data_calculated["tsqmi"][0]
    tree_success = color_tag("success")
    tree_accent = color_tag("accent")

    print_info(_("Overview - tree:\n\n"))
    tsqmi_tree = Node(f"{tree_success}{tsqmi['key']}: {tsqmi['value']}")

    # Follows the user's msgram.json and matches entities by key, so removed or
    # reordered characteristics are shown as configured.
    for char_c, char in configured_entities(
        config["characteristics"], data_calculated["characteristics"]
    ):
        char_tree = Node(
            f"{tree_accent}{char['key']}: {char['value']}", parent=tsqmi_tree
        )
        add_subcharacteristic_nodes(
            char_tree,
            char_c["subcharacteristics"],
            data_calculated["subcharacteristics"],
            data_calculated["measures"],
        )

    for pre, fill, node in RenderTree(tsqmi_tree):
        print_info(f"{pre}{node.name}")


def export_json(data_calculated: list, file_path: Path = DEFAULT_CONFIG_PATH):
    file_path = file_path.joinpath("calc_msgram.json")
    with open(file_path, "w", encoding="utf-8") as write_file:
        json.dump(
            data_calculated,
            write_file,
            indent=4,
        )
    print_success(
        _("Success: {filename} exported as JSON").format(filename=file_path.name)
    )


def export_csv(data_calculated: list, file_path: Path = Path("DEFAULT_CONFIG_PATH")):
    file_path = file_path.joinpath("calc_msgram.csv")

    with open(file_path, "w", newline="") as csv_file:
        writer = csv.writer(csv_file)

        csv_header = []
        csv_rows = []

        for item in data_calculated:
            if isinstance(item, dict):
                header_column = []
                columns = []

                for _key, value in item.items():
                    for column in value:
                        header_column.append(column["key"])
                        columns.append(column["value"])

                csv_header.extend(header_column)
                csv_rows.append(columns)

        writer.writerow(csv_header)
        writer.writerows(csv_rows)

    print_success(
        _("Success: {filename} exported as CSV").format(filename=file_path.name)
    )
