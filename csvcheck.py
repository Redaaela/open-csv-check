"""Local CSV quality checks, with no third-party dependencies."""
import argparse
import csv
import json
from pathlib import Path


def inspect_csv(path, *, delimiter=',', key=None):
    """Return aggregate quality metrics without exposing cell values."""
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f, delimiter=delimiter, strict=True)
        headers = next(reader, None)
        if not headers:
            raise ValueError('CSV has no header')
        headers = [h.strip() for h in headers]
        if any(not h for h in headers) or len(set(headers)) != len(headers):
            raise ValueError('Headers must be non-empty and unique')
        if key is not None and key not in headers:
            raise ValueError(f'Unknown key column: {key}')
        key_index = headers.index(key) if key is not None else None
        missing = dict.fromkeys(headers, 0)
        seen, seen_keys = set(), set()
        count = malformed = duplicates = duplicate_keys = missing_keys = 0
        for row in reader:
            count += 1
            if len(row) != len(headers):
                malformed += 1
                continue
            normalized = tuple(v.strip() for v in row)
            for h, v in zip(headers, normalized):
                if not v:
                    missing[h] += 1
            if normalized in seen:
                duplicates += 1
            seen.add(normalized)
            if key_index is not None:
                value = normalized[key_index]
                if not value:
                    missing_keys += 1
                elif value in seen_keys:
                    duplicate_keys += 1
                else:
                    seen_keys.add(value)
        return {'rows': count, 'valid_width_rows': count-malformed,
                'malformed_rows': malformed, 'duplicate_rows': duplicates,
                'missing_by_column': missing, 'key_column': key,
                'duplicate_keys': duplicate_keys if key is not None else None,
                'missing_keys': missing_keys if key is not None else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file')
    parser.add_argument('--delimiter', default=',', help='One character, e.g. ;')
    parser.add_argument('--key', help='Column expected to contain unique identifiers')
    args = parser.parse_args()
    try:
        result = inspect_csv(args.file, delimiter=args.delimiter, key=args.key)
    except (OSError, ValueError, csv.Error, TypeError) as exc:
        parser.exit(2, f'Error: {exc}\n')
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(bool(result['malformed_rows'] or result['duplicate_rows'] or
                    result['duplicate_keys'] or result['missing_keys'] or
                    any(result['missing_by_column'].values())))


if __name__ == '__main__':
    raise SystemExit(main())
