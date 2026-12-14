import unittest
from types import SimpleNamespace

from helpers.CodeReader import IdleonReader
from repositories.misc.DailyGiftCodeRepo import DailyGiftCodeRepo
from repositories.misc.DailyGiftMetadataRepo import DailyGiftMetadataRepo
from repositories.misc.DailyGiftPlushieRepo import DailyGiftPlushieRepo
from repositories.misc.DailyGiftSetRepo import DailyGiftSetRepo
from repositories.misc.OreMunchRepo import OreMunchRepo
from repositories.misc.ResourceFundInfoRepo import ResourceFundInfoRepo
from repositories.misc.ResourceFundRepo import ResourceFundRepo
from repositories.misc.RiftRepo import RiftRepo
from repositories.misc.world7.MenagerieMissionRepo import MenagerieMissionRepo


def _makeCodeReader(version: str, sections: dict[str, str]):
	return SimpleNamespace(
		version=version,
		getSection=lambda name: sections.get(name),
	)


class MiningExpansion126RepoTests(unittest.TestCase):
	@classmethod
	def setUpClass(cls) -> None:
		cls.reader = IdleonReader("1.26", steam=True).codeReader

	def test_ore_munch_repo_parses_all_35_upgrades_and_metadata(self) -> None:
		OreMunchRepo.initialise(self.reader, log=False, export=False)
		items = OreMunchRepo.itemsList()
		self.assertEqual(len(items), 35)

		first = items[0]
		self.assertEqual(first.index, 0)
		self.assertEqual(first.muncherIndex, 0)
		self.assertEqual(first.upgradeIndex, 0)
		self.assertEqual(first.name, "Sparkie Bites")
		self.assertEqual(first.costItem, "Ore1")
		self.assertEqual(first.baseCost, 100)
		self.assertEqual(first.costScale, 1.15)
		self.assertEqual(first.bonusPerLevel, 5)
		self.assertEqual(first.rankRequired, 0)

		# Upgrade 3 of muncher 0 switches to Ore2 and requires rank 15
		m0u3 = items[3]
		self.assertEqual(m0u3.costItem, "Ore2")
		self.assertEqual(m0u3.rankRequired, 15)

		# Rank schedule across all 5 upgrade slots of every muncher
		for m in range(7):
			self.assertEqual([items[5 * m + u].rankRequired for u in range(5)], [0, 0, 5, 15, 25])
			self.assertEqual(
				[items[5 * m + u].costItem for u in range(5)],
				[f"Ore{2 * m + 1}", f"Ore{2 * m + 1}", f"Ore{2 * m + 1}", f"Ore{2 * m + 2}", f"Ore{2 * m + 2}"],
			)

		# Placeholder slots preserve value 0 and placeholder description
		placeholders = [u for u in items if u.description == "Munch munch munch... hmmm?"]
		self.assertEqual(len(placeholders), 7)
		self.assertTrue(all(u.bonusPerLevel == 0 for u in placeholders))

	def test_resource_fund_and_info_repos(self) -> None:
		ResourceFundInfoRepo.initialise(self.reader, log=False, export=False)
		ResourceFundRepo.initialise(self.reader, log=False, export=False)

		info = ResourceFundInfoRepo.get("0")
		self.assertIsNotNone(info)
		self.assertEqual(len(info.tabs), 5)
		self.assertEqual(len(info.costTiers), 10)
		self.assertEqual(info.costTiers[0], 10)
		self.assertEqual(info.costTiers[9], 1000000000)
		self.assertEqual(info.tabs[0].bonusDescriptions[0], "+{ Base Mining Efficiency")
		self.assertEqual(info.tabs[4].bonusDescriptions[0], "+{ Base Damage")

		tabs = ResourceFundRepo.itemsList()
		self.assertEqual([len(tab.entries) for tab in tabs], [240, 9, 15, 10, 72])

		copperEntry = tabs[0].entries[0]
		self.assertEqual(copperEntry.name, "Starting Copper Investment")
		self.assertEqual(copperEntry.item, "Copper")
		self.assertEqual(copperEntry.costTier, 0)
		self.assertEqual(copperEntry.costQuantity, 10)
		self.assertEqual(copperEntry.bonusIndex, 0)
		self.assertEqual(copperEntry.bonusValue, 10)

		# Last Mining entry uses Ore14 tier 9 (1,000,000,000)
		lastMining = tabs[0].entries[-1]
		self.assertEqual(lastMining.item, "Ore14")
		self.assertEqual(lastMining.costTier, 9)
		self.assertEqual(lastMining.costQuantity, 1000000000)

	def test_daily_gift_sets_plushies_codes_and_metadata(self) -> None:
		DailyGiftSetRepo.initialise(self.reader, log=False, export=False)
		DailyGiftPlushieRepo.initialise(self.reader, log=False, export=False)
		DailyGiftCodeRepo.initialise(self.reader, log=False, export=False)
		DailyGiftMetadataRepo.initialise(self.reader, log=False, export=False)

		sets = DailyGiftSetRepo.itemsList()
		self.assertEqual(len(sets), 2)
		self.assertEqual(len(sets[0].rewards), 9)
		self.assertEqual(sets[0].rewards[0], "Plushie4")
		self.assertEqual(sets[0].rewards[1], "EquipmentNametag45")
		self.assertEqual(
			[(b.label, b.formatType, b.colourThresholdBase) for b in sets[0].bonuses],
			[
				("Mining Efficiency", "pct", 1000),
				("Mining EXP Gain", "multi", 500),
				("Ore Carry Cap", "base", 100),
				("Mining AFK Rate", "pct", 25),
			],
		)

		plushies = DailyGiftPlushieRepo.itemsList()
		self.assertEqual(len(plushies), 5)
		mushie = plushies[0]
		self.assertEqual((mushie.setIndex, mushie.name, mushie.rarity), (0, "Mushie", 3))
		self.assertEqual(len(mushie.tiers), 3)
		self.assertFalse(mushie.tiers[0].isDaily)
		self.assertEqual((mushie.tiers[0].bonusIndex, mushie.tiers[0].amount), (0, 200))
		self.assertTrue(mushie.tiers[2].isDaily)
		self.assertEqual((mushie.tiers[2].bonusIndex, mushie.tiers[2].amount), (0, 100))

		moonmoon = plushies[4]
		self.assertEqual(moonmoon.name, "Moonmoon")
		self.assertEqual(moonmoon.tiers[2].template, "All Mining Plushies give 2x Daily Bonus")
		self.assertIsNone(moonmoon.tiers[2].bonusIndex)
		self.assertIsNone(moonmoon.tiers[2].amount)
		self.assertFalse(moonmoon.tiers[2].isDaily)

		codes = DailyGiftCodeRepo.itemsList()
		self.assertEqual(len(codes), 5)
		self.assertEqual(codes[1].code, "DIGDUGWOW")
		self.assertEqual(codes[1].description, "5 Mining Gifts")

		metadata = DailyGiftMetadataRepo.get("0")
		self.assertIsNotNone(metadata)
		self.assertEqual(metadata.setsAvailable, 1)
		self.assertEqual(metadata.plushieMaxLevel, 2)
		self.assertEqual(metadata.plushieLevelRequirements, [1, 2, 3, 4, 2, 3])
		self.assertEqual(metadata.rewardQuantities, [1, 5, 20])
		self.assertEqual(len(metadata.baseRewardOdds), 9)
		self.assertAlmostEqual(sum(metadata.baseRewardOdds), 1.0)
		self.assertEqual(metadata.tabTypes, list(range(12)))

	def test_rift_repo_includes_126_celestial_skulls_milestone(self) -> None:
		RiftRepo.initialise(self.reader, log=False, export=False)
		rift = RiftRepo.get("0")
		self.assertIsNotNone(rift)
		self.assertEqual(len(rift.milestones), 14)
		self.assertEqual(rift.milestones[12].bonus, "Celestial_Skulls")
		self.assertEqual(rift.milestones[13].bonus, "Rift_Guy")
		self.assertEqual([t.challengeIndex for t in rift.taskOrder[65:70]], [0, 4, 3, 6, 14])

	def test_menagerie_mission_repo_handles_short_labels_and_rejects_misaligned_core_rows(self) -> None:
		MenagerieMissionRepo.initialise(self.reader, log=False, export=False)
		missions = MenagerieMissionRepo.itemsList()
		self.assertEqual(len(missions), 34)
		self.assertEqual(missions[33].description, "Claim { Celestial Skulls from the Rift")
		self.assertEqual(missions[33].label, "")
		self.assertEqual(missions[33].initialRequirement, 10)
		self.assertEqual(missions[33].requirementIncrement, 15)

		# Core rows [52:55] mismatch must still raise
		filler = ", ".join(['"x".split(" ")'] * 52)
		badCore = f'return [{filler}, "a b".split(" "), "1".split(" "), "10 20".split(" "), "L1".split(" ")];'
		with self.assertRaises(ValueError):
			MenagerieMissionRepo.initialise(_makeCodeReader("bad-core", {"Research": badCore}), log=False, export=False)

		# Labels row [55] longer than core rows must raise
		tooManyLabels = f'return [{filler}, "a".split(" "), "1".split(" "), "10".split(" "), "L1 L2".split(" ")];'
		with self.assertRaises(ValueError):
			MenagerieMissionRepo.initialise(_makeCodeReader("bad-labels", {"Research": tooManyLabels}), log=False, export=False)


if __name__ == "__main__":
	unittest.main()
