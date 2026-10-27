from typing import List

from definitions.misc.world2.KillroyRunUpgrade import KillroyRunUpgrade
from repositories.master.Repository import Repository


# Native label transcription from bundled assets/graphics/1x/font-544.png,
# font-544.fnt BMFont glyph ID54 rectangle x14,y941,w338,h167 in
# ../idleon-efficiency/assets/distBuild/static/game/lib/default.pak.
RUN_UPGRADE_NAMES = (
    "+1 second timer",
    "+Talent Drops",
    "+1% bonus skulls",
    "+Faster Respawn",
    "+Dungeon Drops",
    "+Pearl Drops",
)


class KillroyRunUpgradeRepo(Repository[KillroyRunUpgrade]):
    @classmethod
    def getCategory(cls) -> str:
        return "Worlds/2"

    @classmethod
    def getSections(cls) -> List[str]:
        return []

    @classmethod
    def generateRepo(cls) -> None:
        for index, name in enumerate(RUN_UPGRADE_NAMES):
            toAdd = KillroyRunUpgrade(id=index, name=name)
            cls.add(f"{index}", toAdd)
            cls.addList(toAdd)
