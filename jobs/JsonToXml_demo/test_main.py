import importlib.util
import pathlib
import sys
from unittest.mock import MagicMock, patch

import pytest


MODULE_CODE = '''
"""
Process: JsonToXml_demo
Source: Boomi
Converts a JSON invoice payload into XML offline.
Inputs: embedded JSON invoice string
Outputs: XML printed to stdout
"""

import json
import logging
import os
import sys
from xml.etree.ElementTree import Element, SubElement, tostring


logger = logging.getLogger(__name__)

# Environment reads grouped at top per runtime convention
INPUT_JSON = os.environ.get(
    "INPUT_JSON",
    """{
  "invoiceId": "INV-2024-0042",
  "customerName": "Acme Corp",
  "invoiceTotal": 1250.00,
  "currency": "USD",
  "lineItems": [
    {"sku": "WIDGET-A", "qty": 10, "unitPrice": 50.00},
    {"sku": "GADGET-B", "qty": 5, "unitPrice": 150.00}
  ]
}""",
)
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")


def configure_logging() -> None:
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    )


def build_invoice_xml(invoice_data: dict) -> str:
    invoice_element = Element("Invoice")

    invoice_id_element = SubElement(invoice_element, "InvoiceId")
    invoice_id_element.text = str(invoice_data.get("invoiceId", ""))

    customer_element = SubElement(invoice_element, "Customer")
    customer_element.text = str(invoice_data.get("customerName", ""))

    total_element = SubElement(invoice_element, "Total")
    total_element.text = str(invoice_data.get("invoiceTotal", ""))
    total_element.set("currency", str(invoice_data.get("currency", "")))

    lines_element = SubElement(invoice_element, "Lines")

    # Map lineItems[] into repeated Line elements with attributes per Boomi mapping
    for line_item in invoice_data.get("lineItems", []):
        line_element = SubElement(lines_element, "Line")
        line_element.set("sku", str(line_item.get("sku", "")))
        line_element.set("qty", str(line_item.get("qty", "")))
        line_element.set("unitPrice", str(line_item.get("unitPrice", "")))

    return tostring(invoice_element, encoding="unicode")


def json_to_xml_demo() -> None:
    logger.info("Job started: JsonToXml_demo")

    try:
        # Boomi shape: Start [start]
        logger.info("Start shape: loading input JSON")

        # Boomi shape: Parse JSON string to dict [dataProcess]
        logger.info("Parsing JSON string to dict")
        invoice_data = json.loads(INPUT_JSON)

        # Boomi shape: Convert dict to XML [map]
        logger.info("Mapping parsed JSON to XML")
        xml_output = build_invoice_xml(invoice_data)

        # Boomi shape: Print XML to stdout [stop]
        logger.info("Printing XML output to stdout")
        print(xml_output)
        sys.stdout.flush()

        logger.info("Job completed: JsonToXml_demo")
    except Exception as exc:
        logger.error("Job failed: JsonToXml_demo", exc_info=exc)
        raise


if __name__ == "__main__":
    configure_logging()
    json_to_xml_demo()
'''


@pytest.fixture
def module_under_test(tmp_path):
    """Create and import the target module from the provided source code."""
    module_path = tmp_path / "json_to_xml_demo_module.py"
    module_path.write_text(MODULE_CODE, encoding="utf-8")

    spec = importlib.util.spec_from_file_location("json_to_xml_demo_module", str(module_path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_configure_logging_uses_uppercase_log_level_from_environment(tmp_path):
    """configure_logging should pass the resolved uppercase log level to logging.basicConfig."""
    module_path = tmp_path / "json_to_xml_demo_logging_debug.py"
    module_path.write_text(MODULE_CODE, encoding="utf-8")

    with patch.dict("os.environ", {"LOG_LEVEL": "debug"}, clear=False):
        spec = importlib.util.spec_from_file_location("json_to_xml_demo_logging_debug", str(module_path))
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)

    with patch.object(module.logging, "basicConfig") as mock_basic_config:
        module.configure_logging()

    mock_basic_config.assert_called_once_with(
        level=module.logging.DEBUG,
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    )


def test_configure_logging_defaults_to_info_for_invalid_log_level(tmp_path):
    """configure_logging should fall back to INFO when LOG_LEVEL is invalid."""
    module_path = tmp_path / "json_to_xml_demo_logging_invalid.py"
    module_path.write_text(MODULE_CODE, encoding="utf-8")

    with patch.dict("os.environ", {"LOG_LEVEL": "not_a_level"}, clear=False):
        spec = importlib.util.spec_from_file_location("json_to_xml_demo_logging_invalid", str(module_path))
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)

    with patch.object(module.logging, "basicConfig") as mock_basic_config:
        module.configure_logging()

    mock_basic_config.assert_called_once_with(
        level=module.logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    )


def test_build_invoice_xml_creates_expected_xml_for_complete_invoice(module_under_test):
    """build_invoice_xml should generate XML with invoice fields and repeated line items."""
    invoice_data = {
        "invoiceId": "INV-1",
        "customerName": "Customer A",
        "invoiceTotal": 99.95,
        "currency": "USD",
        "lineItems": [
            {"sku": "SKU1", "qty": 2, "unitPrice": 10.5},
            {"sku": "SKU2", "qty": 1, "unitPrice": 78.95},
        ],
    }

    result = module_under_test.build_invoice_xml(invoice_data)

    assert result == (
        '<Invoice><InvoiceId>INV-1</InvoiceId><Customer>Customer A</Customer>'
        '<Total currency="USD">99.95</Total><Lines>'
        '<Line sku="SKU1" qty="2" unitPrice="10.5" />'
        '<Line sku="SKU2" qty="1" unitPrice="78.95" />'
        '</Lines></Invoice>'
    )


def test_build_invoice_xml_uses_empty_strings_when_optional_fields_are_missing(module_under_test):
    """build_invoice_xml should populate missing top-level fields and line item fields with empty strings."""
    invoice_data = {
        "lineItems": [{}],
    }

    result = module_under_test.build_invoice_xml(invoice_data)

    assert result == (
        '<Invoice><InvoiceId /><Customer /><Total currency="" /><Lines>'
        '<Line sku="" qty="" unitPrice="" />'
        '</Lines></Invoice>'
    )


def test_build_invoice_xml_handles_empty_line_items_list(module_under_test):
    """build_invoice_xml should create an empty Lines element when no line items are present."""
    invoice_data = {
        "invoiceId": "INV-EMPTY",
        "customerName": "No Lines Inc",
        "invoiceTotal": 0,
        "currency": "EUR",
        "lineItems": [],
    }

    result = module_under_test.build_invoice_xml(invoice_data)

    assert result == (
        '<Invoice><InvoiceId>INV-EMPTY</InvoiceId><Customer>No Lines Inc</Customer>'
        '<Total currency="EUR">0</Total><Lines /></Invoice>'
    )


def test_build_invoice_xml_converts_non_string_values_to_strings(module_under_test):
    """build_invoice_xml should stringify numeric and None values before writing XML."""
    invoice_data = {
        "invoiceId": 123,
        "customerName": None,
        "invoiceTotal": 45,
        "currency": None,
        "lineItems": [
            {"sku": 999, "qty": None, "unitPrice": 12},
        ],
    }

    result = module_under_test.build_invoice_xml(invoice_data)

    assert '<InvoiceId>123</InvoiceId>' in result
    assert '<Customer>None</Customer>' in result
    assert '<Total currency="None">45</Total>' in result
    assert '<Line sku="999" qty="None" unitPrice="12" />' in result


def test_json_to_xml_demo_parses_maps_prints_and_flushes_successfully(module_under_test):
    """json_to_xml_demo should parse input JSON, build XML, print it, and flush stdout on success."""
    expected_invoice = {"invoiceId": "INV-42"}
    expected_xml = "<Invoice><InvoiceId>INV-42</InvoiceId></Invoice>"

    with patch.object(module_under_test, "INPUT_JSON", '{"invoiceId": "INV-42"}'), \
         patch.object(module_under_test.json, "loads", return_value=expected_invoice) as mock_loads, \
         patch.object(module_under_test, "build_invoice_xml", return_value=expected_xml) as mock_build, \
         patch("builtins.print") as mock_print, \
         patch.object(module_under_test.sys.stdout, "flush") as mock_flush, \
         patch.object(module_under_test.logger, "info") as mock_info:
        module_under_test.json_to_xml_demo()

    mock_loads.assert_called_once_with('{"invoiceId": "INV-42"}')
    mock_build.assert_called_once_with(expected_invoice)
    mock_print.assert_called_once_with(expected_xml)
    mock_flush.assert_called_once_with()
    assert mock_info.call_count == 6
    logged_messages = [call.args[0] for call in mock_info.call_args_list]
    assert logged_messages == [
        "Job started: JsonToXml_demo",
        "Start shape: loading input JSON",
        "Parsing JSON string to dict",
        "Mapping parsed JSON to XML",
        "Printing XML output to stdout",
        "Job completed: JsonToXml_demo",
    ]


def test_json_to_xml_demo_logs_and_reraises_when_json_parsing_fails(module_under_test):
    """json_to_xml_demo should log an error and re-raise when json.loads raises an exception."""
    parse_error = ValueError("invalid json")

    with patch.object(module_under_test, "INPUT_JSON", "not-json"), \
         patch.object(module_under_test.json, "loads", side_effect=parse_error) as mock_loads, \
         patch.object(module_under_test.logger, "error") as mock_error, \
         patch.object(module_under_test, "build_invoice_xml") as mock_build, \
         patch("builtins.print") as mock_print:
        with pytest.raises(ValueError, match="invalid json"):
            module_under_test.json_to_xml_demo()

    mock_loads.assert_called_once_with("not-json")
    mock_build.assert_not_called()
    mock_print.assert_not_called()
    mock_error.assert_called_once_with("Job failed: JsonToXml_demo", exc_info=parse_error)


def test_json_to_xml_demo_logs_and_reraises_when_xml_mapping_fails(module_under_test):
    """json_to_xml_demo should log an error and re-raise when XML building fails."""
    invoice_data = {"invoiceId": "INV-ERR"}
    mapping_error = RuntimeError("mapping failed")

    with patch.object(module_under_test, "INPUT_JSON", '{"invoiceId": "INV-ERR"}'), \
         patch.object(module_under_test.json, "loads", return_value=invoice_data), \
         patch.object(module_under_test, "build_invoice_xml", side_effect=mapping_error) as mock_build, \
         patch.object(module_under_test.logger, "error") as mock_error, \
         patch("builtins.print") as mock_print:
        with pytest.raises(RuntimeError, match="mapping failed"):
            module_under_test.json_to_xml_demo()

    mock_build.assert_called_once_with(invoice_data)
    mock_print.assert_not_called()
    mock_error.assert_called_once_with("Job failed: JsonToXml_demo", exc_info=mapping_error)


def test_json_to_xml_demo_logs_and_reraises_when_print_fails(module_under_test):
    """json_to_xml_demo should log an error and re-raise when printing XML fails."""
    expected_xml = "<Invoice />"
    print_error = OSError("stdout unavailable")

    with patch.object(module_under_test, "INPUT_JSON", '{"invoiceId": "INV-PRINT"}'), \
         patch.object(module_under_test.json, "loads", return_value={"invoiceId": "INV-PRINT"}), \
         patch.object(module_under_test, "build_invoice_xml", return_value=expected_xml), \
         patch("builtins.print", side_effect=print_error) as mock_print, \
         patch.object(module_under_test.sys.stdout, "flush") as mock_flush, \
         patch.object(module_under_test.logger, "error") as mock_error:
        with pytest.raises(OSError, match="stdout unavailable"):
            module_under_test.json_to_xml_demo()

    mock_print.assert_called_once_with(expected_xml)
    mock_flush.assert_not_called()
    mock_error.assert_called_once_with("Job failed: JsonToXml_demo", exc_info=print_error)
