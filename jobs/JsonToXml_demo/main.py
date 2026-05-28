"""
Process: JsonToXml_demo
Source: Boomi
Converts a JSON invoice payload into XML offline.
Inputs: embedded JSON invoice string
Outputs: XML printed to stdout

This module reads an invoice payload from the ``INPUT_JSON`` environment
variable, converts the parsed JSON structure into a simple XML document, and
prints the resulting XML to standard output. Logging is configured from the
``LOG_LEVEL`` environment variable.
"""

import json
import logging
import os
import sys
from typing import Any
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
    """Configure application logging for console output.

    The logging level is derived from the module-level ``LOG_LEVEL``
    environment setting. If the configured value does not map to a valid
    ``logging`` level name, ``logging.INFO`` is used as a fallback.

    The configured log format includes timestamp, severity, logger name, and
    message text.
    """
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    )


def build_invoice_xml(invoice_data: dict[str, Any]) -> str:
    """Build an XML invoice document from parsed invoice data.

    The function maps top-level invoice fields into XML elements and converts
    each entry in ``lineItems`` into a repeated ``Line`` element under the
    ``Lines`` container. Missing values are rendered as empty strings.

    Args:
        invoice_data: Parsed invoice payload represented as a dictionary. The
            expected keys include ``invoiceId``, ``customerName``,
            ``invoiceTotal``, ``currency``, and ``lineItems``.

    Returns:
        A Unicode XML string representing the invoice.
    """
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
    """Execute the end-to-end JSON-to-XML demo workflow.

    The workflow logs each major processing step, parses the module-level
    ``INPUT_JSON`` string into a Python dictionary, transforms the parsed data
    into XML, prints the XML to standard output, and flushes stdout to ensure
    immediate emission.

    Raises:
        Exception: Re-raises any exception encountered during JSON parsing,
            XML generation, or output handling after logging the failure.
    """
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