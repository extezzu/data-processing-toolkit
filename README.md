# Data Processing Toolkit

A powerful command-line toolkit for processing CSV, Excel, and JSON data files. Clean, merge, convert, analyze, filter, and split your data with simple commands.

## Features

- **Clean** — Remove duplicates, strip whitespace, handle missing values, normalize types
- **Merge** — Join multiple files by a common column (inner/outer/left/right)
- **Convert** — Convert between CSV, Excel (.xlsx), and JSON formats
- **Stats** — Generate summary statistics with formatted terminal output
- **Filter** — Filter rows by column conditions (equals, contains, greater/less than)
- **Split** — Split large files into chunks by row count or column value

## Installation

```bash
git clone https://github.com/extezzu/data-processing-toolkit.git
cd data-processing-toolkit
pip install -e ".[dev]"
```

## Quick Start

```bash
# Clean a messy CSV file
dpt clean data.csv -o cleaned.csv --missing drop

# Get statistics
dpt stats data.csv

# Merge two files
dpt merge sales.csv products.csv --on product_id --how left -o merged.csv

# Convert CSV to Excel
dpt convert data.csv -o data.xlsx

# Filter rows
dpt filter data.csv --column price --condition gt --value 100 -o expensive.csv

# Split into chunks
dpt split large_file.csv --rows 1000 -o chunks/
```

## Commands

### `dpt clean`

Remove duplicates, strip whitespace, and handle missing values.

```bash
dpt clean INPUT_FILE [OPTIONS]

Options:
  -o, --output PATH           Output file path
  --deduplicate/--no-deduplicate  Remove duplicate rows (default: on)
  --strip/--no-strip          Strip whitespace from strings (default: on)
  --missing [drop|fill|mean|median|mode|none]  Missing value strategy
  --fill-value TEXT           Fill value (when --missing=fill)
  --normalize                 Auto-detect and convert column types
```

### `dpt merge`

Merge multiple data files by a common column.

```bash
dpt merge FILE1 FILE2 [FILE3...] [OPTIONS]

Options:
  --on TEXT                   Column to merge on (required)
  --how [inner|outer|left|right]  Join type (default: inner)
  -o, --output PATH          Output file (required)
  --concat                   Concatenate files instead of merging
```

### `dpt convert`

Convert between CSV, Excel, and JSON formats.

```bash
dpt convert INPUT_FILE [OPTIONS]

Options:
  -o, --output PATH          Output file (required)
```

### `dpt stats`

Generate summary statistics for a data file.

```bash
dpt stats INPUT_FILE [OPTIONS]

Options:
  -o, --output PATH          Export report as JSON
```

### `dpt filter`

Filter rows by column conditions.

```bash
dpt filter INPUT_FILE [OPTIONS]

Options:
  --column TEXT               Column to filter on (required)
  --condition [eq|ne|gt|ge|lt|le|contains]  Filter condition (required)
  --value TEXT                Value to filter by (required)
  -o, --output PATH          Output file path
```

### `dpt split`

Split a large file into smaller chunks.

```bash
dpt split INPUT_FILE [OPTIONS]

Options:
  --rows INTEGER              Number of rows per chunk
  --by-column TEXT            Split by unique column values
  -o, --output-dir PATH      Output directory (required)
  --format [csv|xlsx|json]    Output format (default: input format)
```

## Global Options

```bash
dpt [OPTIONS] COMMAND

Options:
  --version          Show version
  -v, --verbose      Enable verbose output
  -q, --quiet        Suppress non-essential output
  --help             Show help message
```

## Supported Formats

| Format | Extension | Read | Write |
|--------|-----------|------|-------|
| CSV    | .csv      | Yes  | Yes   |
| Excel  | .xlsx     | Yes  | Yes   |
| Excel  | .xls      | Yes  | No    |
| JSON   | .json     | Yes  | Yes   |

## Examples

See the [examples](examples/) directory for sample data and usage guides.

## Development

```bash
# Install with dev dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -v

# Run linter
ruff check src/ tests/

# Format code
ruff format src/ tests/
```

## Tech Stack

- [click](https://click.palletsprojects.com/) — CLI framework
- [pandas](https://pandas.pydata.org/) — Data processing
- [openpyxl](https://openpyxl.readthedocs.io/) — Excel file support
- [tqdm](https://tqdm.github.io/) — Progress bars
- [rich](https://rich.readthedocs.io/) — Terminal formatting

## License

MIT License — see [LICENSE](LICENSE) for details.
