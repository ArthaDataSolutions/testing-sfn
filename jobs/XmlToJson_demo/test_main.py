import importlib
import json
import sys
from unittest.mock import MagicMock, patch

import pytest


MODULE_NAME = "xml_to_json_demo"


@pytest.fixture
def module_under_test():
    """Import and return the target module under test."""
    if MODULE_NAME in sys.modules:
        return importlib.reload(sys.modules[MODULE_NAME])
    return importlib.import_module(MODULE_NAME)


@pytest.fixture
def sample_shipments():
    """Provide the expected shipment payload represented in the embedded XML."""
    return [
        {
            "shipmentId": "SHP-88901",
            "orderId": "ORD-2024-0042",
            "carrierCode": "FEDEX",
            "trackingNumber": "7489203847561",
            "status": "IN_TRANSIT",
            "estimatedDelivery": "2024-12-20",
        },
        {
            "shipmentId": "SHP-88902",
            "orderId": "ORD-2024-0043",
            "carrierCode": "UPS",
            "trackingNumber": "1Z999AA10123456784",
            "status": "DELIVERED",
            "estimatedDelivery": "2024-12-18",
        },
    ]


def test_xml_to_json_demo_prints_expected_json_output(module_under_test, sample_shipments, capsys):
    """xml_to_json_demo should print the expected JSON array for the embedded XML."""
    module_under_test.xml_to_json_demo()

    captured = capsys.readouterr()
    assert captured.err == ""
    assert json.loads(captured.out) == sample_shipments


@patch(f"{MODULE_NAME}.logging.basicConfig")
def test_xml_to_json_demo_configures_logging_with_default_info_level(mock_basic_config, module_under_test):
    """xml_to_json_demo should configure logging using INFO when LOG_LEVEL is not overridden."""
    with patch.object(module_under_test, "LOG_LEVEL", "INFO"):
        with patch("builtins.print"):
            module_under_test.xml_to_json_demo()

    mock_basic_config.assert_called_once_with(level=module_under_test.logging.INFO)


@patch(f"{MODULE_NAME}.logging.basicConfig")
def test_xml_to_json_demo_falls_back_to_info_for_invalid_log_level(mock_basic_config, module_under_test):
    """xml_to_json_demo should fall back to INFO when LOG_LEVEL is invalid."""
    with patch.object(module_under_test, "LOG_LEVEL", "NOT_A_REAL_LEVEL"):
        with patch("builtins.print"):
            module_under_test.xml_to_json_demo()

    mock_basic_config.assert_called_once_with(level=module_under_test.logging.INFO)


@patch(f"{MODULE_NAME}.logger")
def test_xml_to_json_demo_logs_start_and_completion_messages(mock_logger, module_under_test):
    """xml_to_json_demo should emit key informational log messages during successful execution."""
    with patch("builtins.print"):
        module_under_test.xml_to_json_demo()

    info_messages = [call.args[0] for call in mock_logger.info.call_args_list]
    assert "Starting process XmlToJson_demo" in info_messages
    assert "Parsing XML input and splitting on Shipment elements" in info_messages
    assert "Mapping Shipment elements to JSON objects" in info_messages
    assert "Printing JSON output" in info_messages
    assert "Completed process XmlToJson_demo" in info_messages


@patch(f"{MODULE_NAME}.etree.fromstring")
def test_xml_to_json_demo_handles_no_shipment_elements_by_printing_empty_array(mock_fromstring, module_under_test):
    """xml_to_json_demo should print an empty JSON array when no Shipment elements are found."""
    mock_root = MagicMock()
    mock_root.findall.return_value = []
    mock_fromstring.return_value = mock_root

    with patch("builtins.print") as mock_print:
        module_under_test.xml_to_json_demo()

    mock_print.assert_called_once()
    printed_json = mock_print.call_args.args[0]
    assert json.loads(printed_json) == []


@patch(f"{MODULE_NAME}.etree.fromstring")
def test_xml_to_json_demo_maps_missing_fields_to_null_in_json(mock_fromstring, module_under_test):
    """xml_to_json_demo should serialize missing XML child values as null in the JSON output."""
    mock_shipment = MagicMock()
    values = {
        "ShipmentId": "SHP-10000",
        "OrderId": None,
        "CarrierCode": "DHL",
        "TrackingNumber": None,
        "Status": "PENDING",
        "EstimatedDelivery": None,
    }
    mock_shipment.findtext.side_effect = lambda tag: values[tag]

    mock_root = MagicMock()
    mock_root.findall.return_value = [mock_shipment]
    mock_fromstring.return_value = mock_root

    with patch("builtins.print") as mock_print:
        module_under_test.xml_to_json_demo()

    printed_json = mock_print.call_args.args[0]
    assert json.loads(printed_json) == [
        {
            "shipmentId": "SHP-10000",
            "orderId": None,
            "carrierCode": "DHL",
            "trackingNumber": None,
            "status": "PENDING",
            "estimatedDelivery": None,
        }
    ]


@patch(f"{MODULE_NAME}.logger")
@patch(f"{MODULE_NAME}.etree.fromstring", side_effect=Exception("parse failed"))
def test_xml_to_json_demo_logs_error_and_reraises_when_xml_parsing_fails(mock_fromstring, mock_logger, module_under_test):
    """xml_to_json_demo should log an error and re-raise when XML parsing raises an exception."""
    with pytest.raises(Exception, match="parse failed"):
        module_under_test.xml_to_json_demo()

    mock_logger.error.assert_called_once()
    error_call = mock_logger.error.call_args
    assert error_call.args[0] == "Process XmlToJson_demo failed"
    assert isinstance(error_call.kwargs["exc_info"], Exception)


@patch(f"{MODULE_NAME}.logger")
def test_xml_to_json_demo_logs_error_and_reraises_when_print_fails(mock_logger, module_under_test):
    """xml_to_json_demo should log an error and re-raise when printing the JSON output fails."""
    with patch("builtins.print", side_effect=OSError("stdout unavailable")):
        with pytest.raises(OSError, match="stdout unavailable"):
            module_under_test.xml_to_json_demo()

    mock_logger.error.assert_called_once()
    error_call = mock_logger.error.call_args
    assert error_call.args[0] == "Process XmlToJson_demo failed"
    assert isinstance(error_call.kwargs["exc_info"], OSError)


@patch(f"{MODULE_NAME}.xml_to_json_demo")
def test_XmlToJson_demo_wrapper_delegates_to_xml_to_json_demo(mock_inner, module_under_test):
    """XmlToJson_demo should call the main xml_to_json_demo function exactly once."""
    module_under_test.XmlToJson_demo()

    mock_inner.assert_called_once_with()
