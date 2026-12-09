import tempfile
import unittest
from pathlib import Path
from csvcheck import inspect_csv


class CSVCheckTests(unittest.TestCase):
    def check(self, content, **options):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'data.csv'
            path.write_text(content, encoding='utf-8')
            return inspect_csv(path, **options)

    def test_clean(self):
        r = self.check('id,name\n1,A\n2,B\n', key='id')
        self.assertEqual(r['rows'], 2)
        self.assertEqual(r['duplicate_keys'], 0)
        self.assertEqual(r['missing_by_column'], {'id': 0, 'name': 0})

    def test_dirty(self):
        r = self.check('id,name\n1,A\n1,A\n1,B\n2,\n, C\n3\n', key='id')
        self.assertEqual(r['rows'], 6)
        self.assertEqual(r['duplicate_rows'], 1)
        self.assertEqual(r['duplicate_keys'], 2)
        self.assertEqual(r['missing_keys'], 1)
        self.assertEqual(r['malformed_rows'], 1)
        self.assertEqual(r['missing_by_column']['name'], 1)

    def test_semicolon_and_bom(self):
        r = self.check('\ufeffid;name\n1;"A;B"\n', delimiter=';', key='id')
        self.assertEqual(r['valid_width_rows'], 1)

    def test_duplicate_headers(self):
        with self.assertRaises(ValueError):
            self.check('id,id\n1,2\n')

    def test_unknown_key(self):
        with self.assertRaises(ValueError):
            self.check('id\n1\n', key='name')

    def test_header_only(self):
        self.assertEqual(self.check('id,name\n')['rows'], 0)

    def test_multiline_field(self):
        self.assertEqual(self.check('id,note\n1,"a\nb"\n')['rows'], 1)


if __name__ == '__main__':
    unittest.main()
