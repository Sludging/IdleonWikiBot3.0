import os
from pathlib import Path
import tempfile
import unittest

from definitions.itemdef.StampDescription import StampDescription
from definitions.itemdef.specifictypes.StampItem import StampItem
from repositories.item.ItemDetailRepo import ItemDetailRepo
from repositories.item.StampDescriptionRepo import StampDescriptionRepo


STAMP_DATA = "BaseMinEff,add,2,0,10,EquipmentToolsHatchet1,1,2,35000,1.4,{},{{}}_Mining_Efficiency,0"


def item_source(name, slot):
    return f'''
        ((t = new l()).h.displayName = "Cool_Diggy_Tool|Stamp"),
        (t.h.sellPrice = 1000),
        (t.h.typeGen = "aStamp"),
        (t.h.ID = 1009),
        (t.h.Type = "STAMP"),
        (t.h.lvReqToCraft = "0"),
        ((t = new l()).h.desc_line1 = "{STAMP_DATA.format(slot)}"),
        (t.h.desc_line2 = "Café_\\\"quoted\\\"_\\\\_雪\\nline\\rnext"),
        (t.h.desc_line3 = ""),
        (t.h.desc_line4 = "Filler"),
        (t.h.desc_line5 = "Filler"),
        (t.h.desc_line6 = "Filler"),
        (t.h.desc_line7 = "Filler"),
        (t.h.desc_line8 = "Filler"),
        P.addNewQuest("{name}", e),
    '''


class FixtureReader:
    version = "item-escape-fixture"

    def __init__(self, source):
        self.source = source

    def getSection(self, name):
        return self.source if name == "Items0" else ""


class ItemStringEscapeTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        previous_cwd = Path.cwd()
        self.addCleanup(os.chdir, previous_cwd)
        os.chdir(directory.name)

        names = ("codeReader", "sections", "repository", "listRepository", "log")
        self.repo_state = {
            repo: {name: repo.__dict__[name] for name in names if name in repo.__dict__}
            for repo in (ItemDetailRepo, StampDescriptionRepo)
        }
        self.addCleanup(self.restore_repositories)
        ItemDetailRepo.codeReader = None
        StampDescriptionRepo.repository = {
            "Skills Stamp": StampDescription(descriptions=["Mining bonus"] * 10)
        }
        source = "".join(item_source(name, slot) for name, slot in (
            ("StampB10", r"\t1"),
            ("PlainSlot", "1"),
            ("NewlineSlot", r"\n1"),
            ("UnicodeTabSlot", r"\u00091"),
        ))
        ItemDetailRepo.initialise(FixtureReader(source), log=False, export=False)

    def restore_repositories(self):
        for repo, previous in self.repo_state.items():
            for name in ("codeReader", "sections", "repository", "listRepository", "log"):
                if name in repo.__dict__:
                    delattr(repo, name)
            for name, value in previous.items():
                setattr(repo, name, value)

    def test_stamp_numeric_slot_accepts_decoded_whitespace_and_plain_integer(self):
        for name in ("StampB10", "PlainSlot", "NewlineSlot", "UnicodeTabSlot"):
            with self.subTest(item=name):
                item = ItemDetailRepo.get(name)
                stamp = StampItem.fromItemDetails(item)
                self.assertEqual(stamp.stampData.i10, 1)
                self.assertEqual(stamp.stampData.upgradeText, "{} Mining Efficiency")
                self.assertEqual(stamp.bonus, "Mining bonus")
                self.assertEqual(item.ID, 1009)
                self.assertEqual(item.sellPrice, 1000)

    def test_quoted_text_preserves_unicode_escapes_and_empty_string(self):
        item = ItemDetailRepo.get("StampB10")
        self.assertEqual(item.displayName, "Cool Diggy Tool Stamp")
        self.assertEqual(item.desc_line2, 'Café "quoted" \\ 雪\nline\rnext')
        self.assertEqual(item.desc_line3, "")
        self.assertEqual(item.desc_line4, "Filler")


if __name__ == "__main__":
    unittest.main()
