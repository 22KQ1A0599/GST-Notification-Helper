
import unittest
from src.chunk_text import split_into_chunks


class TestChunking(unittest.TestCase):

    def test_empty_text(self):
        self.assertEqual(split_into_chunks(""), [])

    def test_single_chunk(self):
        text = "GST notification " * 100
        chunks = split_into_chunks(text)

        self.assertEqual(len(chunks), 1)

    def test_multiple_chunks(self):
        text = "GST notification " * 1000
        chunks = split_into_chunks(text)

        self.assertGreater(len(chunks), 1)

    def test_chunk_overlap(self):
        words = [f"word{i}" for i in range(1000)]
        text = " ".join(words)

        chunks = split_into_chunks(text)

        first_chunk_words = chunks[0].split()
        second_chunk_words = chunks[1].split()

        self.assertEqual(
            first_chunk_words[-150:],
            second_chunk_words[:150]
        )


if __name__ == "__main__":
    unittest.main()
