--!nonstrict
--[[
	TeamUniformen
	=============
	Legt die vier Teams an und zieht jedem Spieler beim Spawnen und beim
	Teamwechsel die passende Uniform an. Laboratory bekommt zusätzlich den
	Respirator auf den Kopf.

	Ablage
	------
	ServerScriptService  ->  dieses Skript als "Script"
	ReplicatedStorage    ->  Ordner "Uniformen"  ->  darin "Respirator"

	Die IDs unten sind die Bild-IDs der Kleidungstexturen, nicht die
	Katalog-IDs. Kostenlos über den Asset Manager: PNG importieren,
	Rechtsklick -> Copy Asset ID.
--]]

local Players = game:GetService("Players")
local Teams = game:GetService("Teams")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

-- ────────────────────────────── Einstellungen ──────────────────────────────

type TeamDef = {
	name: string,
	farbe: BrickColor,
	shirt: number,
	pants: number,
	zubehoer: { string },
	autoZuweisen: boolean,
	kopfFreiraeumen: boolean?,
}

local TEAMS: { TeamDef } = {
	{
		name = "Executive",
		farbe = BrickColor.new("Reddish brown"),
		shirt = 0, -- TODO: Bild-ID eintragen
		pants = 0, -- TODO
		zubehoer = {},
		autoZuweisen = false,
	},
	{
		name = "Medical",
		farbe = BrickColor.new("Bright blue"),
		shirt = 0,
		pants = 0,
		zubehoer = {},
		autoZuweisen = false,
	},
	{
		name = "Laboratory",
		farbe = BrickColor.new("White"),
		shirt = 0,
		pants = 0,
		zubehoer = { "Respirator" },
		autoZuweisen = false,
		-- Haare und Hüte abnehmen, sonst stehen sie durch die Kapuze.
		kopfFreiraeumen = true,
	},
	{
		name = "Containment",
		farbe = BrickColor.new("New Yeller"),
		shirt = 0,
		pants = 0,
		zubehoer = {},
		autoZuweisen = false,
	},
}

-- Beim Teamwechsel nur umziehen. Auf true setzen, wenn der Spieler
-- stattdessen neu spawnen soll.
local RESPAWN_BEI_WECHSEL = false

-- ──────────────────────────────── Teams ────────────────────────────────────

local nachName: { [string]: TeamDef } = {}

local function teamAnlegen(def: TeamDef): Team
	local team: Team
	local vorhanden = Teams:FindFirstChild(def.name)
	if vorhanden and vorhanden:IsA("Team") then
		team = vorhanden
	else
		if vorhanden then
			vorhanden:Destroy()
		end
		team = Instance.new("Team")
		team.Name = def.name
		team.Parent = Teams
	end
	-- Zwei Teams dürfen nicht dieselbe TeamColor haben, sonst wirft Roblox
	-- die Spieler zusammen. Die vier hier sind verschieden.
	team.TeamColor = def.farbe
	team.AutoAssignable = def.autoZuweisen
	return team
end

for _, def in TEAMS do
	teamAnlegen(def)
	nachName[def.name] = def
end

-- ─────────────────────────────── Kleidung ──────────────────────────────────

local function kleidungSetzen(character: Model, def: TeamDef)
	for _, kind in character:GetChildren() do
		if kind:IsA("Shirt") or kind:IsA("Pants") or kind:IsA("ShirtGraphic") then
			kind:Destroy()
		end
	end
	if def.shirt ~= 0 then
		local shirt = Instance.new("Shirt")
		shirt.Name = "Shirt"
		shirt.ShirtTemplate = "rbxassetid://" .. def.shirt
		shirt.Parent = character
	end
	if def.pants ~= 0 then
		local pants = Instance.new("Pants")
		pants.Name = "Pants"
		pants.PantsTemplate = "rbxassetid://" .. def.pants
		pants.Parent = character
	end
end

-- ──────────────────────────────── Zubehör ──────────────────────────────────

--[[
	Zwei Bauarten werden unterstützt.

	Accessory  Empfohlen. Roblox setzt das Teil selbst dorthin, wo sich die
	           gleichnamigen Attachments von Handle und Kopf treffen.

	Model      Für von Hand ausgerichtetes Zubehör. Die Teile werden mit
	           genau dem Versatz an den Kopf geschweißt, den sie im Modell
	           zum Bezugspunkt haben. Bezugspunkt ist ein Teil namens
	           "Kopfbezug" – eine unsichtbare Kopie des Kopfes an der
	           Stelle, an der du ausgerichtet hast. Fehlt der, wird der
	           Pivot des Modells genommen.
--]]

local function vorlageHolen(name: string): Instance?
	local ordner = ReplicatedStorage:FindFirstChild("Uniformen")
	if not ordner then
		return nil
	end
	return ordner:FindFirstChild(name)
end

local function modellAnschweissen(modell: Model, head: BasePart, character: Model)
	local bezug = modell:FindFirstChild("Kopfbezug", true)
	local basis: CFrame
	if bezug and bezug:IsA("BasePart") then
		basis = bezug.CFrame
	else
		basis = modell:GetPivot()
	end

	local teile = {}
	for _, nach in modell:GetDescendants() do
		if nach:IsA("BasePart") and nach ~= bezug then
			table.insert(teile, nach)
		end
	end
	if #teile == 0 then
		modell:Destroy()
		return
	end

	for _, teil in teile do
		local relativ = basis:ToObjectSpace(teil.CFrame)
		teil.Anchored = false
		teil.CanCollide = false
		teil.CanQuery = false
		teil.CanTouch = false
		teil.Massless = true
		teil.CFrame = head.CFrame * relativ
	end

	if bezug then
		bezug:Destroy()
	end
	modell.Parent = character

	-- Erst umsetzen, dann schweißen. Andersherum zieht die Schweißnaht die
	-- Teile wieder an ihre alte Stelle.
	for _, teil in teile do
		local weld = Instance.new("WeldConstraint")
		weld.Part0 = head
		weld.Part1 = teil
		weld.Parent = teil
	end
end

local function zubehoerSetzen(character: Model, def: TeamDef)
	for _, kind in character:GetChildren() do
		if kind:GetAttribute("TeamZubehoer") then
			kind:Destroy()
		end
	end

	if def.kopfFreiraeumen then
		for _, kind in character:GetChildren() do
			if kind:IsA("Accessory") then
				local art = kind.AccessoryType
				if art == Enum.AccessoryType.Hair or art == Enum.AccessoryType.Hat then
					kind:Destroy()
				end
			end
		end
	end

	if #def.zubehoer == 0 then
		return
	end

	local humanoid = character:FindFirstChildOfClass("Humanoid")
	local head = character:FindFirstChild("Head")
	if not humanoid or not (head and head:IsA("BasePart")) then
		return
	end

	for _, name in def.zubehoer do
		local vorlage = vorlageHolen(name)
		if not vorlage then
			warn(string.format("[TeamUniformen] ReplicatedStorage.Uniformen.%s fehlt", name))
			continue
		end
		local kopie = vorlage:Clone()
		kopie:SetAttribute("TeamZubehoer", true)
		if kopie:IsA("Accessory") then
			humanoid:AddAccessory(kopie)
		elseif kopie:IsA("Model") then
			modellAnschweissen(kopie, head, character)
		else
			warn(string.format("[TeamUniformen] %s ist weder Accessory noch Model", name))
			kopie:Destroy()
		end
	end
end

-- ──────────────────────────────── Ablauf ───────────────────────────────────

local laeuft: { [Model]: boolean } = {}

local function ausruesten(player: Player, character: Model)
	if not character or not character.Parent then
		return
	end
	if laeuft[character] then
		return
	end
	local team = player.Team
	local def = team and nachName[team.Name]
	if not def then
		return
	end

	laeuft[character] = true
	local ok, fehler = pcall(function()
		if not character:FindFirstChild("Head") then
			character:WaitForChild("Head", 5)
		end
		if not character.Parent then
			return
		end
		kleidungSetzen(character, def)
		zubehoerSetzen(character, def)
	end)
	laeuft[character] = nil
	if not ok then
		warn("[TeamUniformen] " .. tostring(fehler))
	end
end

local function spielerBetreuen(player: Player)
	-- Beide Ereignisse: CharacterAppearanceLoaded kommt nach dem Laden des
	-- eigenen Avatars, damit unsere Kleidung oben liegt. Es feuert aber
	-- nicht in jedem Fall, deshalb zusätzlich CharacterAdded.
	player.CharacterAdded:Connect(function(character)
		task.defer(ausruesten, player, character)
	end)
	player.CharacterAppearanceLoaded:Connect(function(character)
		ausruesten(player, character)
	end)
	if player.Character then
		task.spawn(ausruesten, player, player.Character)
	end

	player:GetPropertyChangedSignal("Team"):Connect(function()
		if RESPAWN_BEI_WECHSEL then
			player:LoadCharacter()
		elseif player.Character then
			ausruesten(player, player.Character)
		end
	end)
end

Players.PlayerAdded:Connect(spielerBetreuen)
for _, player in Players:GetPlayers() do
	task.spawn(spielerBetreuen, player)
end
