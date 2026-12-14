import json
import unittest

from definitions.misc.EquipmentSets import EquipmentSets
from helpers.JsonEncoder import CompactJSONEncoder


class EquipmentSetsExportTests(unittest.TestCase):
    def test_serialization_preserves_integer_tool_counts(self):
        for count in (0, 1, 2, 3, 4, 6):
            with self.subTest(toolsRequired=count):
                equipment_set = EquipmentSets(
                    name="Fixture Set",
                    armors=[],
                    tools=[],
                    weapons=[],
                    toolsRequired=str(count),
                    weaponRequired="0",
                    bonusValue="1",
                    description="Fixture bonus",
                    displayOrder="0",
                )

                exported = json.loads(CompactJSONEncoder(indent=4).encode(equipment_set))

                self.assertIs(type(exported["toolsRequired"]), int)
                self.assertEqual(exported["toolsRequired"], count)


if __name__ == "__main__":
    unittest.main()
