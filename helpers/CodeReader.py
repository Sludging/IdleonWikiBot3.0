import re
from typing import Dict, List, Optional

from helpers.Constants import Constants


class Section:
	def __init__(self, start: str, end: str, sectionName: str, regexStart: bool = False) -> None:
		self.start = start
		self.end = end
		self.between = ""
		self.sectionName = sectionName
		self.regexStart = regexStart


class CodeReader:
	def __init__(self, version: str, steam: bool = False) -> None:
		self.steam = steam
		self.version = version
		self.codeFile = f"./codefiles/idleon{version}.txt"
		self.currentSection: Optional[Section] = None
		self.sections: List[Section] = []
		self.sectionResults: Dict[str, str] = {}
		self.sectionMatchCounts: Dict[str, int] = {}

	def addSection(self, start: str, sectionName: str, end: str = "", regexStart: bool = False) -> None:
		"""

		Args:
			start: The start of the block of code
			sectionName: The name of the section
			end: The end of the block of code, defaults to ""
			regexStart: Treat start as a regular expression instead of a literal

		Returns:

		"""
		if end:
			self.sections.append(Section(start, re.escape(end), sectionName, regexStart))
			return
		if self.steam:
			self.sections.append(Section(start, r"\}\)[),;]", sectionName, regexStart))
			return
		self.sections.append(Section(start, r"\};", sectionName, regexStart))

	def readCode(self) -> None:
		with open(self.codeFile, mode = "r", encoding = 'utf-8') as infile:
			lines = infile.read()
			for section in self.sections:
				start = section.start if section.regexStart else re.escape(section.start)
				regex = re.compile(rf"(?s){start}(?P<section>.*?){section.end}")
				res = list(regex.finditer(lines))
				self.sectionMatchCounts[section.sectionName] = len(res)
				if res:
					self.sectionResults[section.sectionName] = res[0].group("section")
				else:
					self.sectionResults[section.sectionName] = ""

	def getSection(self, sectionName: str) -> Optional[str]:
		return self.sectionResults.get(sectionName)


class IdleonReader:
	def __init__(self, version: str, steam: bool = False) -> None:
		self.steam = steam
		self.version = version
		self.codeReader = CodeReader(version, steam)
		self.readSections()

	def readSections(self):
		# I know this is a jank solution but it works.
		if self.steam:
			self.codeReader.addSection("scripts.MonsterDefinitions", "Enemies", "});")
		else:
			self.codeReader.addSection("scripts.MonsterDefinitions", "Enemies")
		for i in range(Constants.numItemSections):
			suffix = "" if i == 0 else f"{i}"
			self.codeReader.addSection(f'__name__ = "scripts.ItemDefinitions{suffix}"', f"Items{i}",
			                           "addNewItem = function")
		self.codeReader.addSection("__name__ = \"scripts.DialogueDefinitions\"", "Quests", "finishDialogue")
		self.codeReader.addSection("__name__ = \"scripts.DialogueDefinitions2\"", "Quests2", "finishDialogue")
		self.codeReader.addSection("ItemToCraftNAME = function () {", "AnvilItems")
		self.codeReader.addSection("ItemToCraftCostTYPE = function ()", "Recipes")
		self.codeReader.addSection("ItemToCraftEXP = function ()", "RecipeLevel")
		self.codeReader.addSection("SceneNPCquestInfo = function ()", "QuestNames")
		self.codeReader.addSection("MonsterDrops = function ()", "EnemyDropTables")
		self.codeReader.addSection("DropTables = function ()", "DropTables")
		self.codeReader.addSection("AnvilProductionInfo = function", "Production")
		self.codeReader.addSection("ShopNames = function ()", "ShopItems")
		self.codeReader.addSection("ShopQTY = function () ", "ShopQTY")
		self.codeReader.addSection("ShopLocations = function ()", "ShopLocations")
		self.codeReader.addSection("MapDispName = function", "MapNames")
		self.codeReader.addSection("MapAFKtarget = function ()", "MapEnemies")
		self.codeReader.addSection("MapDetails = function ()", "MapPortals")
		self.codeReader.addSection("SceneTransitions = function ()", "SceneTransitions")
		self.codeReader.addSection("MapMulticharReq = function ()", "MapMulticharReq")
		self.codeReader.addSection("NonAFKscreens = function ()", "NonAFKscreens")
		self.codeReader.addSection("PostOfficePossibleOrders = function ()", "PostOffice")
		self.codeReader.addSection("FishToolkitInfo = function ()", "FishToolkit")
		self.codeReader.addSection("AlchemyDescription = function", "Bubbles")
		self.codeReader.addSection("AlchemyVialQTYreq = function ()", "AlchemyVialQTYreq", "}),")
		self.codeReader.addSection("AlchemyVialItems = function ()", "AlchemyVialItems", "}),")
		self.codeReader.addSection("AlchemyVialItemsPCT = function ()", "AlchemyVialItemsPCT", "}),")
		self.codeReader.addSection("TalentOrder = function ()", "TalentOrder")
		self.codeReader.addSection("TalentIconNames = function ()", "TalentNames")
		self.codeReader.addSection("TalentDescriptions = function ()", "TalentData")
		self.codeReader.addSection("ClassNames = function ()", "ClassNames")
		self.codeReader.addSection("ClassFamilyBonuses = function ()", "ClassFamilyBonuses", "}),")
		self.codeReader.addSection("ClassFamilyBonusDISPorder = function ()", "ClassFamilyBonusDISPorder", "}),")
		self.codeReader.addSection("ClassSpecializeSkills = function ()", "ClassSpecializeSkills", "}),")
		self.codeReader.addSection("ClassAccountBonus = function ()", "ClassAccountBonus", "}),")
		self.codeReader.addSection("ClassPromotionChoices = function ()", "ClassPromotionChoices", "}),")
		self.codeReader.addSection("atkMoveMap = new ", "ActiveSkill", "get = function () {")
		self.codeReader.addSection("StatueInfo = function () {", "StatueInfo")
		self.codeReader.addSection("CardStuff = function ()", "CardInfo")
		self.codeReader.addSection("TaskUnlocks = function ()", "TaskUnlocks")
		self.codeReader.addSection("TaskDescriptions = function ()", "TaskDescriptions")
		self.codeReader.addSection("TaskShopDesc = function ()", "TaskShopDesc")
		self.codeReader.addSection("RefineryInfo = function ()", "RefineryCost")
		self.codeReader.addSection("TowerInfo = function () {", "BuildingData")
		self.codeReader.addSection("SaltLicks = function () {", "SaltLicks")
		self.codeReader.addSection("MTXinfo = function () {", "GemShop")
		self.codeReader.addSection("TrappingInfo = function () {", "TrappingInfo")
		self.codeReader.addSection("PrayerInfo = function () {", "PrayerInfo")
		self.codeReader.addSection("ShrineInfo = function () {", "ShrineInfo")
		self.codeReader.addSection("GuildBonuses = function () {", "GuidBonuses")
		self.codeReader.addSection("GuildGPtasks = function ()", "GuildGPtasks", "}),")
		self.codeReader.addSection("BossDetails = function () {", "BossDetails")
		self.codeReader.addSection("DungFlurboShop = function () {", "DungFlurbo")
		self.codeReader.addSection("ArcadeShopInfo = function () {", "ArcadeBonus")
		self.codeReader.addSection("DungEnhanceINFO = function () {", "DungEnhance")
		self.codeReader.addSection("RegAchieves = function () {", "Achieve")
		self.codeReader.addSection("AchieveOrderingz = function ()", "AchieveOrderingz", "}),")
		self.codeReader.addSection("AchSteam2Reg = function ()", "AchSteam2Reg", "}),")
		self.codeReader.addSection("AchBallzBonuses = function ()", "AchBallzBonuses", "}),")
		self.codeReader.addSection("TraitDescriptions = function () {", "DungTraits")
		self.codeReader.addSection("DungPassiveStats = function () {", "DungPassiveI")
		self.codeReader.addSection("DungPassiveStats2 = function () {", "DungPassiveF")
		self.codeReader.addSection("DungKEYCHAINS = function () {", "DungKeychain")
		self.codeReader.addSection("DungItems = function () {", "DungItems")
		self.codeReader.addSection("DungMobs = function () {", "DungEnemies")
		self.codeReader.addSection("DungKEYCHAINS = function () {", "DungKeychain")
		self.codeReader.addSection("UnlockinRNGitems = function () {", "UnlockRNG")
		self.codeReader.addSection("BribeDescriptions = function () {", "Bribes")
		self.codeReader.addSection("PostOffUpgradeInfo = function () {", "PostOfficeUpgrades")
		self.codeReader.addSection("StarSigns = function () {", "StarSigns")
		self.codeReader.addSection("SSignInfoUI = function () {", "SSignInfoUI")
		self.codeReader.addSection("StarQuests = function () {", "Constellations")
		self.codeReader.addSection("PlayerCapacities = function ()", "StorageOrder")
		self.codeReader.addSection("StampDescriptions = function ()", "StampDescriptions")
		self.codeReader.addSection("MealINFO = function ()", "MealInfo")
		self.codeReader.addSection('if ("RankREQcook"', "CookingMasteryRankRequirements", ";")
		self.codeReader.addSection('"Boosts_your_Cooking_Mastery_EXP_gains_by_+{%_per_POW_10', "CookingMasteryDescriptions", '"')
		self.codeReader.addSection('"CookingNewKitchenCoinCost"', "CookingKitchenCosts", '"CookingMealMaxLVlol"')
		self.codeReader.addSection('"RibbonsMaxLV"', "CookingRibbonMaxLevel", ";")
		self.codeReader.addSection('"BookReqTime" ==', "LibraryCharge", '"minBookLv" ==')
		self.codeReader.addSection('"maxBookLv" ==', "LibraryMaximum", '"ConstructHUDhideText" ==')
		self.codeReader.addSection('if ("VIPmembership" ==', "LibraryMembership", ";")
		self.codeReader.addSection('if ("VIPlibbooksowned" ==', "LibraryVipCap", 'if ("filler" ==')
		self.codeReader.addSection(
			r'(?=_customBlock_Labb\("VIPlibbooksowned",\s*"0",\s*0,\s*0\)\s*&&\s*\(this\._GenINFO\[\d+\])',
			"LibraryVipCheckout", "_customBlock_Reg_ach_add_status", regexStart = True,
		)
		self.codeReader.addSection("PetGenes = function ()", "PetGenes")
		self.codeReader.addSection("PetStats = function ()", "PetStats")
		self.codeReader.addSection("TerritoryInfo = function ()", "TerrInfo")
		self.codeReader.addSection("TerritoryINF = function ()", "TerrINF")

		self.codeReader.addSection("PetUpgradeINFO = function ()", "PetUpgrade")
		self.codeReader.addSection("LabMainBonus = function ()", "LabBonus")
		self.codeReader.addSection("LabMainBonusDESC = function ()", "LabDesc")
		self.codeReader.addSection("ChipDesc = function ()", "ChipDesc")
		self.codeReader.addSection("JewelDesc = function ()", "JewelDesc")
		self.codeReader.addSection("ColosseumInfo = function ()", "ColInfo")
		self.codeReader.addSection("ColosseumWaves = function ()", "ColWaves")
		self.codeReader.addSection("FishPools = function ()", "FishPools")
		self.codeReader.addSection("CardSets = function ()", "CardSets")
		self.codeReader.addSection("TrapBoxInfo = function ()", "TrapBox")
		self.codeReader.addSection("RANDOlist = function ()", "RandoList")
		self.codeReader.addSection("RandoListo2 = function ()", "RandoList2")
		self.codeReader.addSection("SigilDesc = function ()", "SigilDesc")
		self.codeReader.addSection("SkullShopDesc = function ()", "SkullShop")
		self.codeReader.addSection("_customEvent_IslandStuff: function () {", "ExpeditionIslandRefresh", '-1 != this._TRIGGEREDtext.indexOf("a")')
		self.codeReader.addSection(
			r'(?=this\._DL1\.push\("Trade_garbage_that_washs_up_each_day_for_items"\))',
			"ExpeditionIslandIdentity", "this._GenINFO.push(0)", regexStart = True,
		)
		self.codeReader.addSection(
			'this._GenINFO.push(a.engine.getGameAttribute("NONdummies")[58])',
			"ExpeditionRewardCosts", "this._GenINFO.push(0)",
		)
		self.codeReader.addSection(
			r'_event_Released: function \(\) \{\s*if \(this\.wrapper\.enabled\) \{\s*if \("zFishingD" == c\.getCurrentSceneName\(\)\) \{',
			"ExpeditionRewardPurchases", '((this._TRIGGEREDtext = "f"), this._customEvent_IslandStuff());',
			regexStart = True,
		)
		self.codeReader.addSection(
			r'(?=this\._DL1\.push\("1_in_100000_chance_for_Trophy_per_hr_of_Nothing_AFK"\))',
			"FractalIslandRewards", "s = this._GenINFO[25].length", regexStart = True,
		)
		self.codeReader.addSection("MapName = function ()", "MapInternal")

		# Ballot rotation constants, isolated from the surrounding initialization and UI events.
		for categoryKey, percentKey, sectionPrefix, multiplierKey in (
			("voteCategories", "votePercent", "BonusBallotRotation", "VotingBonuszMulti"),
			("voteCat2", "votePercent2", "MultiMeritocracyRotation", "MeritocBonuszMulti"),
		):
			self.codeReader.addSection(
				rf'getServerVarLoadList\("{categoryKey}"\)\[3\]\),'
				rf'[^;{{}}]*?getServerVarLoadList\("{percentKey}"\)\[2\]\),\s*'
				r'this\._GenINFO\.push\(\d+\),\s*'
				r'(?:[A-Za-z_$][\w$]*\.runLater\(\s*\d+,\s*'
				r'function\s*\([^)]*\)\s*\{[^{}]*\},\s*this\.actor\s*\),\s*)?'
				r'this\._GenINFO\.push\(this\._GenINFO\[\d+\]\[0\]\),\s*'
				r'(?:\([A-Za-z_$][\w$]*\.engine\.getGameAttribute\("OptionsListAccount"\)'
				r'\[\d+\]\s*=\s*this\._GenINFO\[\d+\]\),\s*)?'
				r'this\._GenINFO\.push\(',
				f"{sectionPrefix}Offset", ")", regexStart = True,
			)
			self.codeReader.addSection(
				r'_customBlock_timeDisp2\(\s*'
				rf'(?=\d+\s*-\s*\([^;{{}}]*?_customBlock_Summoning\("{multiplierKey}")',
				f"{sectionPrefix}Period", ")))", regexStart = True,
			)

		self.codeReader.addSection("CogMatrices = function ()", "CogMatrices")
		self.codeReader.addSection("AtomInfo = function ()", "AtomInfo")
		self.codeReader.addSection("WorshipInfo = function ()", "WorshipInfo", "}),")
		self.codeReader.addSection("WorshipBASEinfos = function ()", "WorshipBASEinfos", "}),")
		self.codeReader.addSection("WorshipNODESnETC = function ()", "WorshipNODESnETC", "}),")
		self.codeReader.addSection("DeathNoteMobs = function ()", "DeathNoteMobs", "}),")
		self.codeReader.addSection("Titans = function ()", "Titans", "}),")
		self.codeReader.addSection("MainQuests = function ()", "MainQuests", "}),")
		self.codeReader.addSection("AccountWideQuests = function ()", "AccountWideQuests", "}),")
		# World 2 Island Expeditions
		self.codeReader.addSection('this._DL1.push("+{,Base_STR"', "ShimmerBonuses", "this._GenINFO.push(this._DL1),")
		self.codeReader.addSection(
			'this._DL1.push(1 + Math.floor(c.asNumber(a.engine.getGameAttribute("OptionsListAccount")[174]) / 12))',
			"ShimmerBonusLevels",
			"this._GenINFO[17] = this._DL1",
		)
		self.codeReader.addSection(
			'this._DL1.push("Get_as_much_total_stats_as_possible',
			"ShimmerChallenges",
			"this._GenINFO.push(this._DL1),",
		)
		self.codeReader.addSection("this._DL1.push(5e4)", "ShimmerChallengeThresholds", "this._GenINFO.push(this._DL1),")

		# World 5
		self.codeReader.addSection("GamingUpgrades = function ()", "GamingUpgrades")
		self.codeReader.addSection("GamingUpg = function ()", "GamingSuperbits")
		self.codeReader.addSection("GamingPalette = function ()", "GamingPalette")
		self.codeReader.addSection("GodsInfo = function ()", "GodsInfo")
		self.codeReader.addSection("DivStyle = function ()", "DivStyle")
		self.codeReader.addSection("GamingBoxes = function ()", "GamingBoxes")
		self.codeReader.addSection('if ("ExtraLuckFromEvo"', "GamingPlantStagePaletteLuck", ";")
		self.codeReader.addSection('"+{%_extra,King_Tokens/hr|', "GamingRatShopUpgrades", '"')
		self.codeReader.addSection("SailingMapPaths = function ()", "SailingMapPaths")
		self.codeReader.addSection("IslandInfo = function ()", "IslandInfo")
		self.codeReader.addSection("IslandInfobox = function ()", "IslandInfobox")
		self.codeReader.addSection("CaptainBonuses = function ()", "CaptainBonuses")
		self.codeReader.addSection("ArtifactInfo = function ()", "ArtifactInfo")
		self.codeReader.addSection("SlabItemSort = function ()", "SlabItemSort")

		self.codeReader.addSection("RiftStuff = function ()", "Rift", "}),")

		self.codeReader.addSection("CompanionDB = function ()", "Companion")

		self.codeReader.addSection("GamingPalette = function ()", "GamingPalette")

		# Weekly Bosses
		self.codeReader.addSection("WeeklyBOSS = function ()", "WeeklyBoss")
		self.codeReader.addSection("WeeklyTASK = function ()", "WeeklyTask")
		self.codeReader.addSection("WeeklyACTION = function ()", "WeeklyAction")
		self.codeReader.addSection("WeeklySHOP = function ()", "WeeklyShop")

		# Equinox
		self.codeReader.addSection("DreamChallenge = function ()", "DreamChallenge")
		self.codeReader.addSection("DreamUpg = function ()", "DreamUpg")

		# Bonus Maps
		self.codeReader.addSection("IDforETCbonus = function ()", "IdEctBonus")
		self.codeReader.addSection("IDforCardBonus = function ()", "IdCardBonus")
		self.codeReader.addSection("IDforCardSETbonus = function ()", "IdCardSetBonus")
		self.codeReader.addSection("TournyStuff = function ()", "TournyStuff", "}),")
		self.codeReader.addSection("TournyRewards = function ()", "TournyRewards", "}),")
		self.codeReader.addSection("RoyalResources = function ()", "RoyalResources", "}),")
		self.codeReader.addSection("MarketExoticInfo = function ()", "MarketExoticInfo", "}),")

		# World 6
		self.codeReader.addSection("SummonUPG = function ()", "SummonUpgrades")
		self.codeReader.addSection(
			r'''["']SummRockEssGen["']\s*==\s*[A-Za-z_$][\w$]*\s*\?''',
			"SummonEssenceGeneration", "UnitTypeDraw", regexStart = True,
		)
		self.codeReader.addSection(
			r'''["']SummRockUnlocked["']\s*==\s*[A-Za-z_$][\w$]*\s*\?''',
			"SummonEssenceUnlocks", "EnemyDMG", regexStart = True,
		)
		self.codeReader.addSection(
			r'''["']EnemyDMG["']\s*==\s*[A-Za-z_$][\w$]*\s*\?''',
			"SummonStoneBossDamage", "EnemyHP", regexStart = True,
		)
		self.codeReader.addSection(
			r'''["']EnemyHP["']\s*==\s*[A-Za-z_$][\w$]*\s*\?''',
			"SummonStoneBossHp", "OpponentDifficulty", regexStart = True,
		)
		self.codeReader.addSection("NinjaUpg = function ()", "NinjaUpgrades")
		self.codeReader.addSection("JadeUpg = function ()", "JadeUpgrades")
		self.codeReader.addSection("MarketInfo = function ()", "MarketInfo")
		self.codeReader.addSection("SeedInfo = function ()", "SeedInfo")
		self.codeReader.addSection("SummonEnemies = function ()", "SummonEnemies")
		self.codeReader.addSection("SummonUnits = function ()", "SummonUnits")
		self.codeReader.addSection("NjEQ = function ()", "NinjaItems")
		self.codeReader.addSection("NinjaInfo = function ()", "NinjaInfo")
		self.codeReader.addSection("ZenithMarket = function ()", "ZenithMarket")

		# World 7
		self.codeReader.addSection("ArmoryUpg = function ()", "ArmoryUpg")
		self.codeReader.addSection("RG_KillReq = function ()", "RG_KillReq")
		self.codeReader.addSection("OrbletMarket = function ()", "OrbletMarket", "}),")
		self.codeReader.addSection("MineheadUPG = function ()", "MineheadUpgrades")
		# Upgrade schedules are embedded in Minehead's UI description logic.
		self.codeReader.addSection('"RESEARCH_LV_"', "MineheadUpgradeDescriptions", '"Numbahs" ==')
		# Research
		self.codeReader.addSection("JellyUPG = function ()", "JellyOperatorUpgrades")
		self.codeReader.addSection("_customBlock_IsXYmouseWithinBounds(0, 133, 47, 442)", "JellyCellNames", '"MainAtkCD",')
		self.codeReader.addSection('"OrganelleSPD", 0, 99)', "JellyCellPassives", '"PASSIVE;"')
		self.codeReader.addSection('"MainAtkCD" ==', "JellyCellCooldownCoefficients", '"UnitSumAtkCD" ==')
		self.codeReader.addSection('"MainAtkDMG" ==', "JellyCellDamageCoefficients", '"UnitSumAtk" ==')
		self.codeReader.addSection('_customBlock_JellyOperation("FEVERunlocked", 0, 0))', "JellyFeverDisplay", '_customBlock_JellyOperation("ROIDunlocked", 0, 0)')
		self.codeReader.addSection('"SlotUnlocked" ==', "JellyBoardUnlocks", '"SlotPurchasesLeft" ==')
		self.codeReader.addSection('"BossHP" ==', "JellyInitialObstructionHp", ";")
		self.codeReader.addSection('_customBlock_JellyOperation("SlotUnlocked", Math.round', "JellyBoardPlacement", "if (1 ==")
		self.codeReader.addSection("ResGridSquares = function ()", "ResearchGridBonus")
		self.codeReader.addSection("SushiUPG = function ()", "SushiUpgrades")
		self.codeReader.addSection("Occurrences = function ()", "ResearchObservations")
		self.codeReader.addSection('"PostyNotesOwned" ==', "ResearchPostyNoteUnlock", ";")
		self.codeReader.addSection('"MaxRoll" ==', "ResearchMaxRoll", ";")
		self.codeReader.addSection('"MinRoll" ==', "ResearchMinRoll", ";")
		self.codeReader.addSection('"RollsPerDay" ==', "ResearchRollsPerDay", ";")
		self.codeReader.addSection('"Kalei_MultiBase" ==', "ResearchKaleidoscopeAdjacentBoost", ";")
		self.codeReader.addSection('"CanRotateShapes" ==', "ResearchShapeRotationUnlock", ";")
		self.codeReader.addSection("_customBlock_IsXYmouseWithinBounds(547, 602, 395, 447)", "ResearchShapeRotationClockwise", "_customBlock_IsXYmouseWithinBounds(136, 191, 395, 447)")
		self.codeReader.addSection("_customBlock_IsXYmouseWithinBounds(136, 191, 395, 447)", "ResearchShapeRotationCounterclockwise", 'this._TRIGGEREDtext = "cb"')
		# The Button
		self.codeReader.addSection('"Button_BonusPerTime"', "ButtonBonuses", ";")
		self.codeReader.addSection("ButtonTasks = function ()", "ButtonTasks")
		self.codeReader.addSection("Research = function ()", "Research")
		self.codeReader.addSection('"CostExponent" ==', "MenagerieBonusCostExponent", ";")
		# Menagerie side jellyfish
		self.codeReader.addSection('"SideJellyUnlocked" ==', "JellyfishUnlocks", ";")
		self.codeReader.addSection('"ConstBuildBONUSES" ==', "JellyfishConstructionBonuses", ";")
		self.codeReader.addSection('"Jelliefish" == this.actor.getAnimation() && 0 != this._PersonalNUM', "JellyfishActions", '"Jelliefish" !=')
		self.codeReader.addSection('"StatueUpgOdds"', "RoyalStatueUnlockOdds", ";")
		self.codeReader.addSection('"Statue_Cost" == e) return', "RoyalStatueAttemptCost", ";")



		#Spelunking
		self.codeReader.addSection("Spelunky = function ()", "Spelunking")
		self.codeReader.addSection('this._GenINFO[118] = "', "CoralKidDivinityRequirements", '"')
		self.codeReader.addSection("SpelunkChapters = function ()", "SpelunkChapters")
		self.codeReader.addSection("SpelunkUpg = function ()", "SpelunkUpg")
		self.codeReader.addSection("SpelunkRocks = function ()", "SpelunkRocks")
		self.codeReader.addSection('if ("ToolUnlocked"', "SpelunkingToolUnlocks", ";")
		self.codeReader.addSection('_customBlock_Spelunk("PrismaDropChance", 0, 0)', "SpelunkingRewardOutcomes", '_customBlock_Spelunk("blingbagDropChance",')
		self.codeReader.addSection('_customBlock_addImgInst("CaveAmber" +', "SpelunkingRewardItemImages", '_customBlock_GrowImgInstREAL')

		# Legend Talents
		self.codeReader.addSection("LegendTalents = function ()", "LegendTalents")
		self.codeReader.addSection(
			r'''(?=["']LegendTalent_MaxLV["']\s*==\s*[A-Za-z_$][\w$]*\s*\)\s*return\b)''',
			"LegendTalentCapSources", ";", regexStart = True,
		)
		self.codeReader.addSection(
			r'''(?=\b\d+\s*==\s*[A-Za-z_$][\w$]*\._customBlock_MenagerieStuff\s*\('''
			r'''\s*["']UnlockOwned["']\s*,\s*\d+\s*,\s*\d+\s*\)\s*&&\s*'''
			r'''\(\s*\([^;{}]*?\.LegendTalents\s*\[)''',
			"LegendTalentActivations", ";", regexStart = True,
		)

		# Coral Reefs
		self.codeReader.addSection("CoralReef = function ()", "CoralReef")


		# Tome
		self.codeReader.addSection("Tome = function ()", "TomeInfo")

		# Idle Clickers
		self.codeReader.addSection("Owlz = function ()", "Owlz")
		self.codeReader.addSection("BubbaUpg = function ()", "BubbaUpg")

		# Hole
		self.codeReader.addSection("HolesBuildings = function ()", "HoleBuilding")
		self.codeReader.addSection("CosmoUpgrades = function ()", "CosmoUpgrades")
		self.codeReader.addSection("LampWishes = function ()", "LampWishes")
		self.codeReader.addSection("HolesInfo = function ()", "HoleInfo")
		self.codeReader.addSection("HoleFountUPG = function ()", "FountainUpgrade", "}),")

		# Misc
		self.codeReader.addSection("UpgradeVault = function ()", "UpgradeVault")
		self.codeReader.addSection("GrimoireUpg = function ()", "GrimoireUpg")
		self.codeReader.addSection("CompassUpg = function ()", "CompassUpg")
		self.codeReader.addSection("ArcaneUpg = function ()", "ArcaneUpg")
		self.codeReader.addSection("EmperorBon = function ()", "EmperorBon")
		self.codeReader.addSection("EquipmentSets = function ()", "EquipmentSets")
		self.codeReader.addSection("PowerSuffixes = function ()", "PowerSuffixes")
		self.codeReader.addSection("EquipmentTypeReq = function ()", "EquipmentTypeReq")
		self.codeReader.addSection("EquiptypeGens = function ()", "EquiptypeGens")
		self.codeReader.addSection("SpeedNames = function ()", "SpeedNames")

		self.codeReader.addSection('this._GeneralINFO.push("{%_Total_Damage', "FriendBonusLabels", '"),')
		self.codeReader.addSection('if ("FriendBonusQTY" == e)', "FriendBonusValues", 'if ("ReliquariumInPosession" == e)')

		# Mining Expansion (v1.26)
		self.codeReader.addSection("OreMunch = function ()", "OreMunch")
		self.codeReader.addSection('"RankREQ_forBonus" ==', "OreMunchRankRequirements", '"EXP_perHR" ==')
		self.codeReader.addSection("ResourceFundInfo = function ()", "ResourceFundInfo")
		self.codeReader.addSection("ResourceFund = function ()", "ResourceFund")
		self.codeReader.addSection("GiftsSets = function ()", "GiftsSets")
		self.codeReader.addSection("GiftsPlushies = function ()", "GiftsPlushies")
		self.codeReader.addSection("GiftCodes = function ()", "GiftCodes")
		self.codeReader.addSection('"SetsAvailable" ==', "DailyGiftSetsAvailable", ";")
		self.codeReader.addSection('"PlushieLvMax" ==', "DailyGiftPlushieLvMax", ";")
		self.codeReader.addSection('"PlushieLvREQ" ==', "DailyGiftPlushieLvReq", ";")
		self.codeReader.addSection('"RewardQTY" ==', "DailyGiftRewardQty", ";")
		self.codeReader.addSection('"RewardOdds" ==', "DailyGiftRewardOdds", ";")

		self.codeReader.readCode()
