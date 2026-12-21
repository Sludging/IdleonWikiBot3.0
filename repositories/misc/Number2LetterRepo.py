import string
from typing import List

from definitions.misc.Number2Letter import Number2Letter
from helpers.HelperFunctions import getFromMixedArray
from repositories.master.Repository import Repository


class Number2LetterRepo(Repository[Number2Letter]):
	BASE_LETTERS = ["_", *string.ascii_lowercase, *string.ascii_uppercase]
	EXTENDED_ROW_COUNT = 13

	@classmethod
	def getCategory(cls) -> str:
		return "Misc"

	@classmethod
	def getSections(cls) -> List[str]:
		return ["TournyStuff"]

	@classmethod
	def generateRepo(cls) -> None:
		tournamentData = getFromMixedArray(
			cls.getSection(),
			replaceUnderscores=False,
			respectDelimiter=True,
		)
		if len(tournamentData) < cls.EXTENDED_ROW_COUNT:
			raise ValueError(
				f"Number2LetterRepo: expected at least {cls.EXTENDED_ROW_COUNT} rows in TournyStuff, "
				f"got {len(tournamentData)}"
			)

		extendedLetters: List[str] = []
		for rowIndex in range(cls.EXTENDED_ROW_COUNT):
			row = tournamentData[rowIndex]
			if not row or any(len(glyph) != 1 for glyph in row):
				raise ValueError(
					f"Number2LetterRepo: TournyStuff[{rowIndex}] must contain non-empty single-character glyphs"
				)
			extendedLetters.extend(row)

		letters = cls.BASE_LETTERS + extendedLetters
		if len(set(letters)) != len(letters):
			raise ValueError("Number2LetterRepo: duplicate glyphs detected in Number2Letter charset")

		entry = Number2Letter(letters=letters)
		cls.add("0", entry)
		cls.addList(entry)
