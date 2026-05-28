"""Process: XmlToJson_demo
Source: Boomi
Converts embedded shipment notification XML into a JSON array.
Inputs: embedded XML string
Outputs: JSON printed to stdout

This module demonstrates a simple XML-to-JSON transformation flow modeled after
an integration process. It parses a hard-coded XML payload containing shipment
notifications, maps each ``Shipment`` element into a Python dictionary, and
prints the resulting JSON array to standard output.

Environment Variables:
    LOG_LEVEL: Logging level used to configure the root logger. Defaults to
        ``"INFO"``.
"""

import json
import logging
import os
from lxml import etree

logger = logging.getLogger(__name__)

# Environment reads grouped at top per runtime convention.
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")


def xml_to_json_demo() -> None:
    """Run the XML-to-JSON demo process.

    This function configures logging, loads a hard-coded XML shipment
    notification payload, parses the XML into an element tree, extracts all
    ``Shipment`` elements, maps each shipment into a JSON-serializable
    dictionary, and prints the final JSON array to standard output.

    The function logs major processing stages and re-raises any exception after
    logging it.

    Raises:
        Exception: Re-raises any exception encountered during XML parsing,
            transformation, or output generation.
    """
    logging.basicConfig(level=getattr(logging, LOG_LEVEL.upper(), logging.INFO))

    try:
        logger.info("Starting process XmlToJson_demo")

        # Boomi shape: Start [start]
        input_xml = """<ShipmentNotifications>
  <Shipment>
    <ShipmentId>SHP-88901</ShipmentId>
    <OrderId>ORD-2024-0042</OrderId>
    <CarrierCode>FEDEX</CarrierCode>
    <TrackingNumber>7489203847561</TrackingNumber>
    <Status>IN_TRANSIT</Status>
    <EstimatedDelivery>2024-12-20</EstimatedDelivery>
  </Shipment>
  <Shipment>
    <ShipmentId>SHP-88902</ShipmentId>
    <OrderId>ORD-2024-0043</OrderId>
    <CarrierCode>UPS</CarrierCode>
    <TrackingNumber>1Z999AA10123456784</TrackingNumber>
    <Status>DELIVERED</Status>
    <EstimatedDelivery>2024-12-18</EstimatedDelivery>
  </Shipment>
</ShipmentNotifications>"""

        logger.info("Parsing XML input and splitting on Shipment elements")

        # Boomi shape: Parse XML string to element tree [dataProcess]
        root = etree.fromstring(input_xml.encode("utf-8"))
        shipment_elements = root.findall(".//Shipment")

        logger.info("Mapping Shipment elements to JSON objects")

        # Boomi shape: Convert each Shipment element to JSON object [map]
        shipments_json = []
        for shipment in shipment_elements:
            # Explicit field mapping from source XML tags to target JSON property names.
            shipment_record = {
                "shipmentId": shipment.findtext("ShipmentId"),
                "orderId": shipment.findtext("OrderId"),
                "carrierCode": shipment.findtext("CarrierCode"),
                "trackingNumber": shipment.findtext("TrackingNumber"),
                "status": shipment.findtext("Status"),
                "estimatedDelivery": shipment.findtext("EstimatedDelivery"),
            }
            shipments_json.append(shipment_record)

        logger.info("Printing JSON output")

        # Boomi shape: Print JSON array to stdout [stop]
        print(json.dumps(shipments_json, indent=2))

        logger.info("Completed process XmlToJson_demo")

    except Exception as exc:
        logger.error("Process XmlToJson_demo failed", exc_info=exc)
        raise


def XmlToJson_demo() -> None:
    """Invoke the canonical XML-to-JSON demo entry point.

    This wrapper preserves the original process-style naming convention while
    delegating execution to :func:`xml_to_json_demo`.
    """
    xml_to_json_demo()


if __name__ == "__main__":
    xml_to_json_demo()