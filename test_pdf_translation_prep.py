import unittest

from pdf_translation_prep import build_rows, count_words, segment_text


class SegmentTextTests(unittest.TestCase):
    def test_splits_sentences_and_collapses_whitespace(self):
        text = "Hello   world.\nHow are you?  Fine!"
        self.assertEqual(
            segment_text(text),
            ["Hello world.", "How are you?", "Fine!"],
        )

    def test_cjk_punctuation(self):
        self.assertEqual(segment_text("你好。今天天气很好！"), ["你好。", "今天天气很好！"])

    def test_empty_text(self):
        self.assertEqual(segment_text("  \n "), [])


class CountWordsTests(unittest.TestCase):
    def test_latin_words(self):
        self.assertEqual(count_words("Kraków is a beautiful city."), 5)

    def test_cjk_characters(self):
        self.assertEqual(count_words("你好世界"), 4)


class BuildRowsTests(unittest.TestCase):
    def test_rows_track_pages_and_ids(self):
        rows = build_rows(["First page. Two sentences.", "Second page."])
        self.assertEqual([row["segment_id"] for row in rows], [1, 2, 3])
        self.assertEqual([row["page"] for row in rows], [1, 1, 2])
        self.assertTrue(all(row["target_text"] == "" for row in rows))


if __name__ == "__main__":
    unittest.main()
