# Examples

Sample data files for demonstrating the Data Processing Toolkit.

## Files

- `sample_sales.csv` — Sales data with 20 orders (includes duplicates, missing values, whitespace issues)
- `sample_products.csv` — Product catalog with 8 items

## Quick Start

### Clean messy data

```bash
# Remove duplicates and strip whitespace
dpt clean examples/sample_sales.csv -o cleaned_sales.csv

# Handle missing values by dropping rows
dpt clean examples/sample_sales.csv --missing drop -o cleaned_sales.csv

# Fill missing values with a default
dpt clean examples/sample_sales.csv --missing fill --fill-value "N/A" -o cleaned_sales.csv
```

### Get statistics

```bash
# Print summary to terminal
dpt stats examples/sample_sales.csv

# Export as JSON report
dpt stats examples/sample_sales.csv -o report.json
```

### Merge files

```bash
# Inner join sales with products
dpt merge examples/sample_sales.csv examples/sample_products.csv --on product_id --how inner -o merged.csv

# Left join to keep all sales
dpt merge examples/sample_sales.csv examples/sample_products.csv --on product_id --how left -o merged.csv
```

### Convert formats

```bash
dpt convert examples/sample_sales.csv -o sales.json
dpt convert examples/sample_sales.csv -o sales.xlsx
dpt convert sales.json -o sales_copy.csv
```

### Filter data

```bash
# Filter by exact value
dpt filter examples/sample_sales.csv --column region --condition eq --value North -o north_sales.csv

# Filter by numeric comparison
dpt filter examples/sample_sales.csv --column total --condition gt --value 500 -o big_orders.csv

# Filter by text content
dpt filter examples/sample_sales.csv --column customer_name --condition contains --value son -o results.csv
```

### Split large files

```bash
# Split into chunks of 10 rows each
dpt split examples/sample_sales.csv --rows 10 -o chunks/

# Split by column values
dpt split examples/sample_sales.csv --by-column region -o by_region/
```
