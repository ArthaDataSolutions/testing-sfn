# JsonToXml_demo Module Reference

## Purpose

`JsonToXml_demo` is a small offline transformation script that converts a JSON invoice payload into XML and writes the result to standard output. It is structured to mirror a simple Boomi-style process flow:

1. Start
2. Load input JSON
3. Parse JSON into a Python dictionary
4. Map the dictionary into XML
5. Print XML to stdout

The module is intended for demonstration, local execution, and test validation of the JSON-to-XML transformation path.

## Data Flow

### Input
The module reads invoice JSON from the `INPUT_JSON` environment variable. If the variable is not set, it uses an embedded default invoice payload.

### Processing Steps
1. `configure_logging()` initializes root logging using `LOG_LEVEL`.
2. `json_to_xml_demo()` logs the start of the job.
3. The `INPUT_JSON` string is parsed with `json.loads()`.
4. `build_invoice_xml()` maps the parsed dictionary into an XML structure.
5. The XML string is printed to stdout and flushed.
6. Any exception is logged and re-raised.

### Output
A single XML string is emitted to standard output. For the default payload, the output is structurally similar to:

```xml
<Invoice>
  <InvoiceId>INV-2024-0042</InvoiceId>
  <Customer>Acme Corp</Customer>
  <Total currency="USD">1250.0</Total>
  <Lines>
    <Line sku="WIDGET-A" qty="10" unitPrice="50.0" />
    <Line sku="GADGET-B" qty="5" unitPrice="150.0" />
  </Lines>
</Invoice>
```

Note that the actual output is generated as a compact XML string without pretty-print formatting.

## Function Reference

| Function | Signature | Description |
|---|---|---|
| `configure_logging` | `() -> None` | Configures root logging using the `LOG_LEVEL` environment variable and a standard console format. |
| `build_invoice_xml` | `(invoice_data: dict[str, Any]) -> str` | Converts a parsed invoice dictionary into an XML string. |
| `json_to_xml_demo` | `() -> None` | Runs the full demo workflow: parse JSON, transform to XML, print output, and log progress. |

## XML Mapping Rules

The transformation applies the following field mappings:

| JSON Field | XML Output |
|---|---|
| `invoiceId` | `<InvoiceId>` text |
| `customerName` | `<Customer>` text |
| `invoiceTotal` | `<Total>` text |
| `currency` | `currency` attribute on `<Total>` |
| `lineItems[]` | Repeated `<Line>` elements under `<Lines>` |
| `lineItems[].sku` | `sku` attribute on `<Line>` |
| `lineItems[].qty` | `qty` attribute on `<Line>` |
| `lineItems[].unitPrice` | `unitPrice` attribute on `<Line>` |

Missing values are converted to empty strings.

## Configuration and Environment Variables

| Variable | Default | Description |
|---|---|---|
| `INPUT_JSON` | Embedded sample invoice JSON | Source JSON payload to parse and transform. |
| `LOG_LEVEL` | `INFO` | Logging verbosity level passed to `logging.basicConfig()`. |

### Notes
- `LOG_LEVEL` is resolved with `getattr(logging, LOG_LEVEL.upper(), logging.INFO)`.
- Invalid JSON in `INPUT_JSON` will cause `json.loads()` to raise an exception.
- The module prints invoice data directly to stdout, which may be undesirable for sensitive production payloads.

## Usage Example

### Run with defaults

```bash
python json_to_xml_demo.py
```

### Run with custom environment input

```bash
export LOG_LEVEL=DEBUG
export INPUT_JSON='{
  "invoiceId": "INV-1001",
  "customerName": "Example Industries",
  "invoiceTotal": 299.99,
  "currency": "USD",
  "lineItems": [
    {"sku": "PART-1", "qty": 2, "unitPrice": 99.99},
    {"sku": "PART-2", "qty": 1, "unitPrice": 100.01}
  ]
}'
python json_to_xml_demo.py
```

### Programmatic use

```python
from json_to_xml_demo import build_invoice_xml

invoice = {
    "invoiceId": "INV-1001",
    "customerName": "Example Industries",
    "invoiceTotal": 299.99,
    "currency": "USD",
    "lineItems": [
        {"sku": "PART-1", "qty": 2, "unitPrice": 99.99},
        {"sku": "PART-2", "qty": 1, "unitPrice": 100.01},
    ],
}

xml_output = build_invoice_xml(invoice)
print(xml_output)
```

## Error Handling

`json_to_xml_demo()` wraps the workflow in a `try`/`except` block:

- Logs a failure message with exception context.
- Re-raises the original exception.

This behavior supports testability and ensures callers can still detect failures.

## Testing Considerations

Based on the provided test context, the module is designed to support validation of:

- Logging configuration behavior
- XML transformation correctness
- End-to-end execution success path
- Exception logging and propagation

## Operational Considerations

- No schema validation is performed on the input JSON.
- `lineItems` is assumed to be iterable and contain dictionaries.
- Output is not pretty-printed.
- The module uses only Python standard library dependencies.
