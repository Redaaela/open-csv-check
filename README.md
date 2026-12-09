# Open CSV Check

A lightweight, dependency-free Python command-line tool for validating CSV files locally. This early-stage project checks missing values, duplicate rows, row widths and optional unique identifiers. No external adoption metrics are claimed.

## Usage

Requires Python 3.9 or newer.

```sh
python csvcheck.py examples/sample.csv --key id
python -m unittest discover -s tests -v
```

Exit codes: 0 means no detected issues, 1 means issues detected, 2 means invalid input. Data is processed locally. Reports include column names and aggregate counts. Very large files may require more memory than available.

## Contributing

Open an issue with synthetic examples only. Never share confidential or personal data. Contributions with tests are welcome.

## License

MIT (see LICENSE).
