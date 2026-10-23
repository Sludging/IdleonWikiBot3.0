import json
import os
from pathlib import Path
import tempfile
import unittest

from helpers.CodeReader import IdleonReader
from repositories.misc.world6.SummonEssenceRepo import SummonEssenceRepo
from repositories.misc.world6.SummonUpgradeRepo import SummonUpgradeRepo


# Native upgrade fields, including duplicate names: relationship IDs index the list,
# not the name-keyed dictionary. The highest linked ID is the last list entry.
UPGRADE_SOURCE = "(UpgradeDefinitions.SummonUPG = function () {\nreturn [\n" + ",\n".join(
    '    "427 171 {colour} {name} 10 1.12 5 0 9999 -1 1 '
    '+{{%_Essence_generated_per_hour".split(" ")'.format(
        colour=index % 8,
        name="Unit_Health" if index in (1, 23) else f"Essence_Upgrade_{index}",
    )
    for index in range(32)
) + "\n];\n}),\n"

# All compiler bindings differ from the game source. The role IDs intentionally
# differ too, and unrelated SummUpgBonus calls surround the relevant factors.
UNLOCK_SOURCE = '''
'SummRockUnlocked'   ==   requestKey
    ? 0 == unlockColour ||
      (1 == unlockColour && 1 <= Decoder.asNumber(Runtime.engine.getGameAttribute("Summon")[0][12])) ||
      (2 == unlockColour && 1 <= Decoder.asNumber(Runtime.engine.getGameAttribute( 'Summon' )[ 0 ][ 14 ])) ||
      (3 == unlockColour && 1 <= Decoder.asNumber(Runtime.engine.getGameAttribute("Summon")[0][15])) ||
      (4 == unlockColour && 1 <= Decoder.asNumber(Runtime.engine.getGameAttribute("Summon")[0][16])) ||
      (5 == unlockColour && 1 <= Decoder.asNumber(Runtime.engine.getGameAttribute("Summon")[0][17])) ||
      (6 == unlockColour && 1 <= Decoder.asNumber(Runtime.engine.getGameAttribute("Summon")[0][18])) ||
      (7 == unlockColour && 1 == CaveFunctions._customBlock_Spelunk('DoWeHaveLoreN1', 31, 0))
        ? 1 : 0
    : "EnemyDMG" == requestKey ? 0
'''

GENERATION_SOURCE = '''
    : 'SummRockEssGen'  ==  requestKey
        ? ((storedState = Runtime.engine.getGameAttribute("DNSM")),
           (commonEssence = (1 + SummonFunctions._customBlock_Summoning("SummUpgBonus", 22, 0) / 100) *
               (1 + SummonFunctions._customBlock_Summoning("SummUpgBonus", 31, 0) *
                    Decoder.asNumber(Runtime.engine.getGameAttribute("OptionsListAccount")[319]) / 100)),
           (storedState.h.SumAllEss = commonEssence),
           0 == SummonFunctions._customBlock_Summoning("SummRockUnlocked", colourSlot, 0)
             ? 0
             : 0 == colourSlot
               ? 10 * Decoder.asNumber(Runtime.engine.getGameAttribute("DNSM").h.SumAllEss) *
                 (1 + SummonFunctions._customBlock_Summoning("SummUpgBonus", 19, 0) / 100) *
                 (1 + (SummonFunctions._customBlock_Summoning("SummUpgBonus", 24, 0) * Decoder.asNumber(Runtime.engine.getGameAttribute("Lv0")[18])) / 100) *
                 (1 + SummonFunctions._customBlock_Summoning("SummUpgBonus", 20, 0) / 100) *
                 (1 + (SummonFunctions._customBlock_Summoning("SummVictories", 0, 0) * SummonFunctions._customBlock_Summoning("SummUpgBonus", 0, 0)) / 100) *
                 (1 + SummonFunctions._customBlock_Summoning("VaultUpgBonus", 21, 0) / 100)
               : 1 == colourSlot
                 ? 10 * Decoder.asNumber(Runtime.engine.getGameAttribute("DNSM").h.SumAllEss) *
                   (1 + (SummonFunctions._customBlock_Summoning( 'SummUpgBonus', 25, 0 ) * Decoder.asNumber(Runtime.engine.getGameAttribute( 'Lv0' )[ 18 ])) / 100) *
                   (1 + SummonFunctions._customBlock_Summoning("SummUpgBonus", 12, 0) / 100) *
                   (1 + (SummonFunctions._customBlock_Summoning( 'SummVictories', 1, 0 ) * SummonFunctions._customBlock_Summoning( 'SummUpgBonus', 2, 0 )) / 100)
                 : 2 == colourSlot
                   ? 10 * Decoder.asNumber(Runtime.engine.getGameAttribute("DNSM").h.SumAllEss) *
                     (1 + (SummonFunctions._customBlock_Summoning("SummUpgBonus", 26, 0) * Decoder.asNumber(Runtime.engine.getGameAttribute("Lv0")[18])) / 100) *
                     (1 + (SummonFunctions._customBlock_Summoning("SummVictories", 2, 0) * SummonFunctions._customBlock_Summoning("SummUpgBonus", 3, 0)) / 100) *
                     (1 + SummonFunctions._customBlock_Summoning("SummUpgBonus", 14, 0) / 100)
                   : 3 == colourSlot
                     ? 10 * Decoder.asNumber(Runtime.engine.getGameAttribute("DNSM").h.SumAllEss) *
                       (1 + (SummonFunctions._customBlock_Summoning("SummUpgBonus", 27, 0) * Decoder.asNumber(Runtime.engine.getGameAttribute("Lv0")[18])) / 100) *
                       (1 + (SummonFunctions._customBlock_Summoning("SummVictories", 3, 0) * SummonFunctions._customBlock_Summoning("SummUpgBonus", 5, 0)) / 100) *
                       (1 + SummonFunctions._customBlock_Summoning("SummUpgBonus", 15, 0) / 100)
                     : 4 == colourSlot
                       ? 10 * Decoder.asNumber(Runtime.engine.getGameAttribute("DNSM").h.SumAllEss) *
                         (1 + (SummonFunctions._customBlock_Summoning("SummUpgBonus", 28, 0) * Decoder.asNumber(Runtime.engine.getGameAttribute("Lv0")[18])) / 100) *
                         (1 + (SummonFunctions._customBlock_Summoning("SummVictories", 4, 0) * SummonFunctions._customBlock_Summoning("SummUpgBonus", 6, 0)) / 100) *
                         (1 + SummonFunctions._customBlock_Summoning("SummUpgBonus", 16, 0) / 100)
                       : 5 == colourSlot
                         ? 10 * Decoder.asNumber(Runtime.engine.getGameAttribute("DNSM").h.SumAllEss) *
                           (1 + (SummonFunctions._customBlock_Summoning("SummUpgBonus", 29, 0) * Decoder.asNumber(Runtime.engine.getGameAttribute("Lv0")[18])) / 100) *
                           (1 + (SummonFunctions._customBlock_Summoning("SummVictories", 5, 0) * SummonFunctions._customBlock_Summoning("SummUpgBonus", 8, 0)) / 100) *
                           (1 + SummonFunctions._customBlock_Summoning("SummUpgBonus", 17, 0) / 100)
                         : 6 == colourSlot
                           ? 10 * Decoder.asNumber(Runtime.engine.getGameAttribute("DNSM").h.SumAllEss) *
                             (1 + (SummonFunctions._customBlock_Summoning("SummUpgBonus", 30, 0) * Decoder.asNumber(Runtime.engine.getGameAttribute("Lv0")[18])) / 100) *
                             (1 + (SummonFunctions._customBlock_Summoning("SummVictories", 6, 0) * SummonFunctions._customBlock_Summoning("SummUpgBonus", 9, 0)) / 100) *
                             (1 + SummonFunctions._customBlock_Summoning("SummUpgBonus", 18, 0) / 100)
                           : 7 == colourSlot && 1 == CaveFunctions._customBlock_Spelunk('DoWeHaveLoreN1', 31, 0)
                             ? 10 * Decoder.asNumber(Runtime.engine.getGameAttribute("DNSM").h.SumAllEss) *
                               (1 + (SummonFunctions._customBlock_Summoning("SummUpgBonus", 31, 0) * Decoder.asNumber(Runtime.engine.getGameAttribute("Lv0")[18])) / 100) *
                               (1 + (SummonFunctions._customBlock_Summoning("SummVictories", 7, 0) * SummonFunctions._customBlock_Summoning("SummUpgBonus", 10, 0)) / 100) *
                               (1 + SummonFunctions._customBlock_Summoning("VaultUpgBonus", 21, 0) / 100)
                             : 0)
        : 'UnitTypeDraw' == requestKey ? 0 : 0
'''


class SummonEssenceExportTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(directory.name)
        Path("codefiles").mkdir()
        self.repository_state = {}
        for repository in (SummonEssenceRepo, SummonUpgradeRepo):
            self.repository_state[repository] = {
                name: repository.__dict__[name]
                for name in ("codeReader", "sections", "repository", "listRepository", "log")
                if name in repository.__dict__
            }
        self.addCleanup(self.restore_repositories)

    def restore_repositories(self):
        for repository, previous in self.repository_state.items():
            for name in ("codeReader", "sections", "repository", "listRepository", "log"):
                if name in repository.__dict__:
                    delattr(repository, name)
            for name, value in previous.items():
                setattr(repository, name, value)

    def fixture_source(self, generation=GENERATION_SOURCE, unlocks=UNLOCK_SOURCE):
        return (
            UPGRADE_SOURCE
            + "(SummonFunctions._customBlock_Summoning = function (requestKey, colourSlot, unlockColour, unusedAmount) {\nreturn "
            + unlocks
            + generation
            + ";\n});\n"
        )

    def initialise(self, source):
        # Reset only the version caches; both repos still use their public pipeline.
        for repository in (SummonEssenceRepo, SummonUpgradeRepo):
            repository.codeReader = None
        Path("codefiles/idleonfixture.txt").write_text(source, encoding="utf-8")
        reader = IdleonReader("fixture", steam=True)
        SummonEssenceRepo.initialise(reader.codeReader, log=False)

    def read_export(self, kind):
        path = Path("exported") / kind / "Worlds/6/SummonEssenceRepo.json"
        return json.loads(path.read_text(encoding="utf-8"))

    def assert_no_essence_export(self):
        for kind in ("repo", "list"):
            self.assertFalse((Path("exported") / kind / "Worlds/6/SummonEssenceRepo.json").exists())
        self.assertFalse(Path("exported/ts/data/SummonEssenceRepo.ts").exists())

    def test_exports_changed_relationships_despite_renamed_bindings_and_extra_bonuses(self):
        expected = {
            "0": {"colour": 0, "knowledgeUpgradeId": 24, "victoryUpgradeId": 0, "unlockUpgradeId": None},
            "1": {"colour": 1, "knowledgeUpgradeId": 25, "victoryUpgradeId": 2, "unlockUpgradeId": 12},
            "2": {"colour": 2, "knowledgeUpgradeId": 26, "victoryUpgradeId": 3, "unlockUpgradeId": 14},
            "3": {"colour": 3, "knowledgeUpgradeId": 27, "victoryUpgradeId": 5, "unlockUpgradeId": 15},
            "4": {"colour": 4, "knowledgeUpgradeId": 28, "victoryUpgradeId": 6, "unlockUpgradeId": 16},
            "5": {"colour": 5, "knowledgeUpgradeId": 29, "victoryUpgradeId": 8, "unlockUpgradeId": 17},
            "6": {"colour": 6, "knowledgeUpgradeId": 30, "victoryUpgradeId": 9, "unlockUpgradeId": 18},
            "7": {"colour": 7, "knowledgeUpgradeId": 31, "victoryUpgradeId": 10, "unlockUpgradeId": None},
        }
        source = self.fixture_source()
        renamed_source = source
        for old, new in (
            ("UpgradeDefinitions", "TableFactory"),
            ("SummonFunctions", "EntirelyDifferentSummoning"),
            ("CaveFunctions", "EntirelyDifferentCave"),
            ("Runtime", "GameHost"),
            ("Decoder", "NumericCast"),
            ("requestKey", "$feature"),
            ("colourSlot", "$colour"),
            ("unlockColour", "$unlock"),
            ("storedState", "cacheObject"),
            ("commonEssence", "allEssence"),
            ("unusedAmount", "unusedParameter"),
        ):
            renamed_source = renamed_source.replace(old, new)
        for description, fixture in (("renamed bindings", source), ("second binding set", renamed_source)):
            with self.subTest(description=description):
                self.initialise(fixture)
                records = self.read_export("repo")
                self.assertEqual(records, expected)
                self.assertEqual(list(records), ["0", "1", "2", "3", "4", "5", "6", "7"])
                self.assertEqual(self.read_export("list"), list(expected.values()))
                self.assertIsNone(SummonEssenceRepo.get("0").unlockUpgradeId)
                self.assertIsNone(SummonEssenceRepo.get("7").unlockUpgradeId)
                self.assertEqual(SummonEssenceRepo.get("0").victoryUpgradeId, 0)
                self.assertTrue(Path("exported/ts/data/SummonEssenceRepo.ts").exists())

    def test_unlock_ids_and_absence_follow_source_predicates_not_fixed_colours(self):
        unlocks = UNLOCK_SOURCE.replace(
            '? 0 == unlockColour ||',
            '? (0 == unlockColour && 1 <= Decoder.asNumber(Runtime.engine.getGameAttribute("Summon")[0][11])) ||',
        ).replace(
            '(1 == unlockColour && 1 <= Decoder.asNumber(Runtime.engine.getGameAttribute("Summon")[0][12]))',
            "(1 == unlockColour && 1 == CaveFunctions._customBlock_Spelunk('DoWeHaveLoreN1', 31, 0))",
        ).replace(
            "(7 == unlockColour && 1 == CaveFunctions._customBlock_Spelunk('DoWeHaveLoreN1', 31, 0))",
            '(7 == unlockColour && 1 <= Decoder.asNumber(Runtime.engine.getGameAttribute("Summon")[0][23]))',
        )
        self.initialise(self.fixture_source(unlocks=unlocks))

        expected_unlocks = [11, None, 14, 15, 16, 17, 18, 23]
        ordered = self.read_export("list")
        self.assertEqual([record["unlockUpgradeId"] for record in ordered], expected_unlocks)
        self.assertEqual(
            [self.read_export("repo")[str(colour)]["unlockUpgradeId"] for colour in range(8)],
            expected_unlocks,
        )

    def test_rejects_missing_or_malformed_required_links_without_partial_exports(self):
        mutations = {
            "missing generation section": self.fixture_source().replace("SummRockEssGen", "OtherEssenceKind"),
            "missing unlock section": self.fixture_source().replace("SummRockUnlocked", "OtherUnlockKind"),
            "missing knowledge upgrade": self.fixture_source(generation=GENERATION_SOURCE.replace(
                '"SummUpgBonus", 24, 0', '"OtherUpgBonus", 24, 0'
            )),
            "knowledge not multiplied by summoning level": self.fixture_source(generation=GENERATION_SOURCE.replace(
                '24, 0) * Decoder.asNumber', '24, 0) + Decoder.asNumber'
            )),
            "wrong level array index": self.fixture_source(generation=GENERATION_SOURCE.replace(
                'getGameAttribute("Lv0")[18]', 'getGameAttribute("Lv0")[17]'
            )),
            "missing victory relationship": self.fixture_source(generation=GENERATION_SOURCE.replace(
                '"SummVictories", 7, 0', '"OtherVictories", 7, 0'
            )),
            "victory colour differs from generation branch": self.fixture_source(generation=GENERATION_SOURCE.replace(
                '"SummVictories", 0, 0', '"SummVictories", 1, 0'
            )),
            "missing unlock colour predicate": self.fixture_source(unlocks=UNLOCK_SOURCE.replace(
                '      (1 == unlockColour && 1 <= Decoder.asNumber(Runtime.engine.getGameAttribute("Summon")[0][12])) ||\n',
                '',
            )),
            "duplicate generation colour": self.fixture_source(generation=GENERATION_SOURCE.replace(
                ': 6 == colourSlot', ': 5 == colourSlot'
            )),
            "broken generation expression": self.fixture_source(generation=GENERATION_SOURCE.replace(
                '"SummUpgBonus", 24, 0)', '"SummUpgBonus", 24, 0'
            )),
        }
        for description, source in mutations.items():
            with self.subTest(description=description):
                with self.assertRaises(ValueError):
                    self.initialise(source)
                self.assert_no_essence_export()

    def test_rejects_ambiguous_required_links_without_partial_exports(self):
        knowledge = '(1 + (SummonFunctions._customBlock_Summoning("SummUpgBonus", 24, 0) * Decoder.asNumber(Runtime.engine.getGameAttribute("Lv0")[18])) / 100)'
        victory = '(1 + (SummonFunctions._customBlock_Summoning("SummVictories", 0, 0) * SummonFunctions._customBlock_Summoning("SummUpgBonus", 0, 0)) / 100)'
        unlock = '(1 == unlockColour && 1 <= Decoder.asNumber(Runtime.engine.getGameAttribute("Summon")[0][12]))'
        mutations = {
            "two knowledge bonuses": self.fixture_source(generation=GENERATION_SOURCE.replace(
                knowledge, knowledge + ' * ' + knowledge.replace('24, 0', '23, 0')
            )),
            "two victory bonuses": self.fixture_source(generation=GENERATION_SOURCE.replace(
                victory, victory + ' * ' + victory.replace('"SummUpgBonus", 0, 0', '"SummUpgBonus", 1, 0')
            )),
            "two unlock upgrades": self.fixture_source(unlocks=UNLOCK_SOURCE.replace(
                unlock, unlock + ' || ' + unlock.replace('[12]', '[11]')
            )),
            "knowledge link reused by two colours": self.fixture_source(generation=GENERATION_SOURCE.replace(
                "'SummUpgBonus', 25, 0", "'SummUpgBonus', 24, 0"
            )),
        }
        for description, source in mutations.items():
            with self.subTest(description=description):
                with self.assertRaises(ValueError):
                    self.initialise(source)
                self.assert_no_essence_export()

    def test_rejects_out_of_range_links_for_every_upgrade_role(self):
        mutations = {
            "knowledge": self.fixture_source(generation=GENERATION_SOURCE.replace(
                '"SummUpgBonus", 24, 0', '"SummUpgBonus", 32, 0'
            )),
            "victory": self.fixture_source(generation=GENERATION_SOURCE.replace(
                '"SummUpgBonus", 0, 0', '"SummUpgBonus", 32, 0'
            )),
            "unlock": self.fixture_source(unlocks=UNLOCK_SOURCE.replace('[0][12]', '[0][32]')),
        }
        for role, source in mutations.items():
            with self.subTest(role=role):
                with self.assertRaises(ValueError):
                    self.initialise(source)
                self.assert_no_essence_export()


if __name__ == "__main__":
    unittest.main()
