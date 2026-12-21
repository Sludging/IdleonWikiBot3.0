import unittest
from types import SimpleNamespace

from helpers.CodeReader import IdleonReader
from repositories.misc.Number2LetterRepo import Number2LetterRepo


def _makeCodeReader(version: str, sections: dict[str, str]):
	return SimpleNamespace(
		version=version,
		getSection=lambda name: sections.get(name),
	)


class Number2LetterRepoTests(unittest.TestCase):
	@classmethod
	def setUpClass(cls) -> None:
		cls.reader = IdleonReader("1.27", steam=True).codeReader

	def test_number2letter_parses_full_157_char_table_from_127(self) -> None:
		Number2LetterRepo.initialise(self.reader, log=False, export=False)
		entry = Number2LetterRepo.get("0")
		self.assertIsNotNone(entry)
		self.assertEqual(Number2LetterRepo.itemsList(), [entry])

		letters = entry.letters
		self.assertEqual(len(letters), 157)
		self.assertEqual(len(set(letters)), 157)

		expected = {
			0: "_",
			1: "a",
			26: "z",
			27: "A",
			52: "Z",
			53: "肥",
			60: "者",
			61: "箱",
			68: "筍",
			69: "白",
			70: "発",
			71: "癒",
			72: "痛",
			76: "疲",
			156: "蔵",
		}
		for index, glyph in expected.items():
			with self.subTest(index=index):
				self.assertEqual(letters[index], glyph)

	def test_rejects_short_multichar_or_duplicate_rows(self) -> None:
		tooFewRows = 'return ["abcdefgh".split("")];'
		with self.assertRaises(ValueError):
			Number2LetterRepo.initialise(
				_makeCodeReader("n2l-short", {"TournyStuff": tooFewRows}),
				log=False,
				export=False,
			)

		multiCharRow = "return [" + ", ".join(['"Bronze Silver".split(" ")'] * 13) + "];"
		with self.assertRaises(ValueError):
			Number2LetterRepo.initialise(
				_makeCodeReader("n2l-multichar", {"TournyStuff": multiCharRow}),
				log=False,
				export=False,
			)

		duplicateRow = "return [" + ", ".join(['"肥肢肖肋肉職耐者".split("")'] * 13) + "];"
		with self.assertRaises(ValueError):
			Number2LetterRepo.initialise(
				_makeCodeReader("n2l-duplicate", {"TournyStuff": duplicateRow}),
				log=False,
				export=False,
			)


if __name__ == "__main__":
	unittest.main()
