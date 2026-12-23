# labelpress: service reference

The labelpress service renders shipping labels and sends them to printers in depots and shops. It is owned by the Fulfilment team.

## Error codes

### LBP-3002 template missing

No template exists for the carrier and label size. Upload one with the template tool or pick another size.

### LBP-3010 barcode checksum wrong

The tracking number fails its check digit. The number was typed by hand somewhere. Generate it again.

### LBP-3016 printer offline

The printer has not polled for 5 minutes. Check power and network at the depot.

### LBP-3040 reprint limit reached

The same label was printed 4 times. A supervisor must approve another copy.

### LBP-4102 render refused

The parcel record lacks a field that the template needs. The message lists the field. Fill it in and retry.

### LBP-4120 render slow

Rendering took more than 10 seconds. Usually a large customs attachment. Render the label without it.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `label.max_reprints` | 4 | Copies allowed before a supervisor must approve |
| `label.width_mm` | 100 | Default label width |
| `label.printer_poll_s` | 15 | How often a printer asks for work |
| `label.keep_rendered_h` | 72 | How long rendered files stay in storage |
| `label.dpi` | 203 | Print resolution for thermal printers |
