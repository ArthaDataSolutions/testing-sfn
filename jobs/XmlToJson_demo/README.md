# XmlToJson_demo Module Reference

## Purpose

`XmlToJson_demo` is a small Python module that demonstrates a Boomi-style integration flow in code. It reads a hard-coded XML payload containing shipment notifications, parses the XML, maps each `Shipment` element into a JSON object, and prints the resulting JSON array to standard output.

The module is intended as a simple transformation example and test target rather than a production-ready XML ingestion component.

## Data Flow

The process follows this sequence:

1. Configure logging from the `LOG_LEVEL` environment variable.
2. Load an embedded XML string representing shipment notifications.
3. Parse the XML string into an element tree using `lxml.etree.fromstring`.
4. Find all `Shipment` elements.
5. Map each shipment's child elements to a JSON-friendly dictionary.
6. Serialize the list of dictionaries with `json.dumps(..., indent=2)`.
7. Print the JSON array to stdout.
8. Log completion or log and re-raise any exception.

## Function Reference

| Function | Signature | Description |
|---|---|---|
| `xml_to_json_demo` | `() -> None` | Main process entry point that parses the embedded XML, transforms shipment records to JSON, and prints the result. |
| `XmlToJson_demo` | `() -> None` | Wrapper function that delegates to `xml_to_json_demo`, preserving the original process-style naming convention. |

## Module-Level Configuration

### Environment Variables

| Variable | Default | Description |
|---|---|---|
| `LOG_LEVEL` | `INFO` | Controls the logging level passed to `logging.basicConfig`. Examples: `DEBUG`, `INFO`, `WARNING`, `ERROR`. |

## Logging Behavior

The module uses a logger created with `logging.getLogger(__name__)` and configures the root logger inside `xml_to_json_demo()` using `logging.basicConfig(...)`.

Logged milestones include:

- Process start
- XML parsing and shipment splitting
- Shipment-to-JSON mapping
- JSON output printing
- Process completion
- Failure logging with exception details

## Input and Output

### Input

The module does not accept runtime input parameters. Instead, it uses a hard-coded XML string embedded in the function.

Example source structure:

- Root: `ShipmentNotifications`
- Repeating element: `Shipment`
- Mapped fields:
  - `ShipmentId`
  - `OrderId`
  - `CarrierCode`
  - `TrackingNumber`
  - `Status`
  - `EstimatedDelivery`

### Output

The module prints a JSON array to stdout. Each shipment becomes an object with these properties:

- `shipmentId`
- `orderId`
- `carrierCode`
- `trackingNumber`
- `status`
- `estimatedDelivery`

Example output:

```json
[
  {
    "shipmentId": "SHP-88901",
    "orderId": "ORD-2024-0042",
    "carrierCode": "FEDEX",
    "trackingNumber": "7489203847561",
    "status": "IN_TRANSIT",
    "estimatedDelivery": "2024-12-20"
  },
  {
    "shipmentId": "SHP-88902",
    "orderId": "ORD-2024-0043",
    "carrierCode": "UPS",
    "trackingNumber": "1Z999AA10123456784",
    "status": "DELIVERED",
    "estimatedDelivery": "2024-12-18"
  }
]
```

## Usage Example

### Run as a script

```bash
python xml_to_json_demo.py
```

### Run with a custom log level

```bash
LOG_LEVEL=DEBUG python xml_to_json_demo.py
```

### Import and call from Python

```python
from xml_to_json_demo import xml_to_json_demo

xml_to_json_demo()
```

Or using the wrapper name:

```python
from xml_to_json_demo import XmlToJson_demo

XmlToJson_demo()
```

## Error Handling

All exceptions are caught in `xml_to_json_demo()`, logged with stack trace information via `logger.error(..., exc_info=exc)`, and then re-raised to the caller.

## Notes and Limitations

- The XML input is hard-coded, so the module is not parameterized for external input.
- XML parsing uses `lxml.etree.fromstring` without an explicitly hardened parser configuration.
- The wrapper function `XmlToJson_demo` intentionally uses non-PEP 8 naming to preserve the original process naming convention.
- The transformation assumes the expected XML structure is present; missing elements will produce `None` values in the output JSON.
