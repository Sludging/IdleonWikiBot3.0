import json
import os
from pathlib import Path
import tempfile
import unittest

from helpers.CodeReader import IdleonReader
from repositories.misc.world7.LegendTalentMetadataRepo import LegendTalentMetadataRepo
from repositories.misc.world7.LegendTalentRepo import LegendTalentsRepo


# Native LegendTalent_MaxLV expression with every compiler binding renamed.
CAP_SOURCE = '''
if ("LegendTalent_MaxLV" == featureKey)
    return (
        (cachedState = Runtime.engine.getGameAttribute("DNSM")),
        (newCap = ValueDecoder.asNumber(Runtime.engine.getGameAttribute("CustomLists").h.LegendTalents[0 | talentSlot][1])),
        (cachedState.h.LgdTalDN = newCap),
        CollectionOps.contains(["4", "17"], "" + talentSlot)
            ? ((cachedState = Runtime.engine.getGameAttribute("DNSM")),
               (newCap = Math.floor(TalentFunctions._customBlock_ResearchStuff("Grid_Bonus", 241, 1)
                   + ValueDecoder.asNumber(Runtime.engine.getGameAttribute("DNSM").h.LgdTalDN))),
               (cachedState.h.LgdTalDN = newCap))
            : CollectionOps.contains( [ '8', '22', '45' ], '' + talentSlot ) &&
              ((cachedState = Runtime.engine.getGameAttribute('DNSM')),
               (newCap = Math.floor(CapFunctions._customBlock_ResearchStuff( 'Grid_Bonus', 307, 1 )
                   + ValueDecoder.asNumber(Runtime.engine.getGameAttribute('DNSM').h.LgdTalDN))),
               (cachedState.h.LgdTalDN = newCap)),
        CollectionOps.contains("22 9".split(" "), "" + talentSlot) &&
            1 == MenagerieFunctions._customBlock_MenagerieStuff("UnlockOwned", 52, 0) &&
            ((cachedState = Runtime.engine.getGameAttribute("DNSM")),
             (newCap = Math.floor(7 + ValueDecoder.asNumber(Runtime.engine.getGameAttribute("DNSM").h.LgdTalDN))),
             (cachedState.h.LgdTalDN = newCap)),
        CollectionOps.contains( [ '45', '4' ], '' + talentSlot ) &&
            1 == MenagerieFunctions._customBlock_MenagerieStuff( 'UnlockOwned', 53, 0 ) &&
            ((cachedState = Runtime.engine.getGameAttribute("DNSM")),
             (newCap = Math.floor(11 + ValueDecoder.asNumber(Runtime.engine.getGameAttribute("DNSM").h.LgdTalDN))),
             (cachedState.h.LgdTalDN = newCap)),
        Runtime.engine.getGameAttribute("DNSM").h.LgdTalDN
    );
'''

# Keep the unlock guard and both name writes inside the same native UI expression.
ACTIVATION_SOURCE = '''
if (127 == Runtime.engine.getGameAttribute("MenuType2")) {
    if (
        (0 == this._UIinventory16On[79] &&
            1 == MenagerieFunctions._customBlock_MenagerieStuff( 'UnlockOwned', 62, 0 ) &&
            ((Runtime.engine.getGameAttribute("CustomLists").h.LegendTalents[44][0] = "Future_Hero"),
             (Runtime.engine.getGameAttribute('CustomLists').h.LegendTalents[47][0] = 'Second_Hero')),
        1 == this._UIinventory16On[80].length)
    ) {
        for (renderSlot = 0; renderSlot < 3; renderSlot++) {}
    }
}
'''

TALENT_SOURCE = '''
(Definitions.LegendTalents = function () {
    return [
        "filler 2 13 filler First_bonus First_description".split(" "),
        "Named_Talent 4 19 filler Named_bonus Named_description".split(" "),
        "filler 6 31 filler Last_bonus Last_description".split(" "),
    ];
}),
'''


class LegendTalentExportTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        previous_cwd = Path.cwd()
        self.addCleanup(os.chdir, previous_cwd)
        os.chdir(directory.name)
        Path("codefiles").mkdir()
        self.repo_state = {}
        for repository in (LegendTalentMetadataRepo, LegendTalentsRepo):
            names = ("codeReader", "sections", "repository", "listRepository", "log")
            self.repo_state[repository] = {
                name: repository.__dict__[name]
                for name in names
                if name in repository.__dict__
            }
        self.addCleanup(self.restore_repositories)

    def restore_repositories(self):
        for repository, previous in self.repo_state.items():
            for name in ("codeReader", "sections", "repository", "listRepository", "log"):
                if name in repository.__dict__:
                    delattr(repository, name)
            for name, value in previous.items():
                setattr(repository, name, value)

    def initialise(self, repository, source):
        # Every fixture uses the public reader while bypassing only its repo's version cache.
        repository.codeReader = None
        Path("codefiles/idleonfixture.txt").write_text(source, encoding="utf-8")
        reader = IdleonReader("fixture", steam=True)
        repository.initialise(reader.codeReader, log=False)

    def read_export(self, kind, repository):
        path = Path("exported") / kind / "Worlds/7" / f"{repository.__name__}.json"
        return json.loads(path.read_text(encoding="utf-8"))

    def test_exports_source_relationships_with_renamed_bindings(self):
        self.initialise(LegendTalentMetadataRepo, CAP_SOURCE + ACTIVATION_SOURCE)

        expected = {
            "researchCapSources": [
                {"researchGridIndex": 241, "talentIndices": [4, 17]},
                {"researchGridIndex": 307, "talentIndices": [8, 22, 45]},
            ],
            "menagerieCapSources": [
                {"menagerieUnlockIndex": 52, "talentIndices": [22, 9], "capIncrement": 7},
                {"menagerieUnlockIndex": 53, "talentIndices": [45, 4], "capIncrement": 11},
            ],
            "activations": [
                {"talentIndex": 44, "menagerieUnlockIndex": 62, "canonicalName": "Future Hero"},
                {"talentIndex": 47, "menagerieUnlockIndex": 62, "canonicalName": "Second Hero"},
            ],
        }
        self.assertEqual(self.read_export("repo", LegendTalentMetadataRepo), {"metadata": expected})
        self.assertEqual(self.read_export("list", LegendTalentMetadataRepo), [expected])

    def test_rejects_missing_or_unsupported_relationships_without_partial_export(self):
        mutations = {
            "missing cap section": ACTIVATION_SOURCE,
            "missing activation section": CAP_SOURCE,
            "research membership without a grid bonus": CAP_SOURCE.replace(
                "'Grid_Bonus', 307, 1", "'Mystery_Bonus', 307, 1"
            ) + ACTIVATION_SOURCE,
            "nonadditive Menagerie cap relationship": CAP_SOURCE.replace(
                "Math.floor(11 +", "Math.floor(11 *"
            ) + ACTIVATION_SOURCE,
        }
        for description, source in mutations.items():
            with self.subTest(description=description):
                with self.assertRaises(ValueError):
                    self.initialise(LegendTalentMetadataRepo, source)
                self.assertFalse(Path("exported/repo/Worlds/7/LegendTalentMetadataRepo.json").exists())
                self.assertFalse(Path("exported/list/Worlds/7/LegendTalentMetadataRepo.json").exists())

    def test_duplicate_filler_names_keep_distinct_stable_ids(self):
        self.initialise(LegendTalentsRepo, TALENT_SOURCE)

        records = self.read_export("repo", LegendTalentsRepo)
        ordered = self.read_export("list", LegendTalentsRepo)
        self.assertEqual(list(records), ["0", "1", "2"])
        self.assertEqual([record["talentIndex"] for record in ordered], [0, 1, 2])
        self.assertEqual(ordered, [records["0"], records["1"], records["2"]])
        self.assertEqual(records["0"]["name"], "filler")
        self.assertEqual(records["2"]["name"], "filler")
        self.assertEqual(records["0"]["bonusValue"], 13)
        self.assertEqual(records["2"]["bonusValue"], 31)


if __name__ == "__main__":
    unittest.main()
