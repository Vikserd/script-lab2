import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import folder_size as script


class FolderSizeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.folder = self.base / 'Входящие'
        self.folder.mkdir()
        self.report = self.base / 'Отчёт.txt'
        self.state = self.base / 'previous_size.json'
        patcher = patch.multiple(script, BASE_DIR=self.base,
                                 REPORT_PATH=self.report, STATE_PATH=self.state)
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_check(self):
        return script.main(['Входящие'])

    def report_text(self):
        return self.report.read_text(encoding='utf-8')

    def test_normal(self):
        (self.folder / 'one.txt').write_bytes(b'a' * 1024)
        (self.folder / 'two.txt').write_bytes(b'b' * 512)
        self.assertEqual(self.run_check(), 0)
        self.assertIn('Файлов: 2, занимают 1,5 КБ.', self.report_text())
        self.assertIn('Первая проверка.', self.report_text())
        self.assertRegex(self.report_text(), r'\d{2}\.\d{2}\.\d{4} \d{2}:\d{2} — папка «Входящие»')

    def test_growth_and_warning(self):
        (self.folder / 'one.txt').write_bytes(b'a')
        self.assertEqual(self.run_check(), 0)
        with (self.folder / 'big.bin').open('wb') as f:
            f.truncate(12 * 1024 * 1024)
        self.assertEqual(self.run_check(), 0)
        report = self.report_text()
        self.assertIn('Файлов: 2, занимают 12,0 МБ.', report)
        self.assertIn('папка выросла на 12,0 МБ.', report)
        self.assertIn('Внимание: папка больше 10 МБ', report)
        self.assertEqual(report.count('папка «Входящие»'), 2)

    def test_missing(self):
        self.folder.rmdir()
        self.assertEqual(self.run_check(), 3)
        self.assertIn('Папка не найдена', self.report_text())
        self.assertFalse(self.state.exists())

    def test_hidden_and_subfolder(self):
        (self.folder / '.hidden').write_bytes(b'a' * 100)
        (self.folder / 'subfolder').mkdir()
        (self.folder / 'subfolder' / 'nested.txt').write_bytes(b'a' * 100)
        (self.folder / 'visible.txt').write_bytes(b'abc')
        self.assertEqual(self.run_check(), 0)
        self.assertIn('Файлов: 1, занимают 3 байт.', self.report_text())

    def test_shrink_and_unchanged(self):
        item = self.folder / 'one.txt'
        item.write_bytes(b'a' * 100)
        self.assertEqual(self.run_check(), 0)
        item.write_bytes(b'a' * 20)
        self.assertEqual(self.run_check(), 0)
        self.assertEqual(self.run_check(), 0)
        self.assertIn('уменьшилась на 80 байт.', self.report_text())
        self.assertIn('размер не изменился.', self.report_text())

    def test_exact_limit(self):
        with (self.folder / 'limit.bin').open('wb') as f:
            f.truncate(10 * 1024 * 1024)
        self.assertEqual(self.run_check(), 0)
        self.assertNotIn('Внимание:', self.report_text())

    def test_empty(self):
        self.assertEqual(self.run_check(), 0)
        self.assertIn('Файлов: 0, занимают 0 байт.', self.report_text())


if __name__ == '__main__':
    unittest.main()
