--!nonstrict
--[[
	TeamWaehler (Server)
	====================
	Nimmt die Teamwahl des Testknopfs entgegen, setzt das Team und lässt den
	Spieler neu spawnen. Das Einkleiden macht danach TeamUniformen.

	Ablage: ServerScriptService -> als "Script"
	Gegenstück: TeamWaehler.client.lua in StarterPlayer -> StarterPlayerScripts

	Zum Testen gedacht. Wer den Knopf sehen darf, steht unten unter ZUGRIFF.
--]]

local Players = game:GetService("Players")
local Teams = game:GetService("Teams")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

-- ──────────────────────────────── Zugriff ─────────────────────────────────

-- In Studio immer erlaubt. Im laufenden Spiel nur für den Besitzer des
-- Places und für die hier eingetragenen UserIds.
local NUR_IN_STUDIO = false
local ERLAUBTE_IDS: { number } = {
	-- 123456789,
}

local ABKLINGZEIT = 1.0 -- Sekunden zwischen zwei Wechseln je Spieler

-- ──────────────────────────────── Aufbau ──────────────────────────────────

local remote = ReplicatedStorage:FindFirstChild("TeamWaehler")
if not remote then
	remote = Instance.new("RemoteEvent")
	remote.Name = "TeamWaehler"
	remote.Parent = ReplicatedStorage
end

local letzterWechsel: { [Player]: number } = {}

local function darfTesten(player: Player): boolean
	if RunService:IsStudio() then
		return true
	end
	if NUR_IN_STUDIO then
		return false
	end
	if game.CreatorType == Enum.CreatorType.User and player.UserId == game.CreatorId then
		return true
	end
	for _, id in ERLAUBTE_IDS do
		if player.UserId == id then
			return true
		end
	end
	return false
end

local function teamListe(): { { name: string, farbe: Color3 } }
	local liste = {}
	for _, team in Teams:GetChildren() do
		if team:IsA("Team") then
			table.insert(liste, { name = team.Name, farbe = team.TeamColor.Color })
		end
	end
	table.sort(liste, function(a, b)
		return a.name < b.name
	end)
	return liste
end

-- ──────────────────────────────── Ablauf ──────────────────────────────────

remote.OnServerEvent:Connect(function(player: Player, teamName: unknown)
	if not darfTesten(player) then
		return
	end
	if type(teamName) ~= "string" or #teamName > 64 then
		return
	end
	local jetzt = os.clock()
	if jetzt - (letzterWechsel[player] or 0) < ABKLINGZEIT then
		return
	end

	local team = Teams:FindFirstChild(teamName)
	if not (team and team:IsA("Team")) then
		return
	end

	letzterWechsel[player] = jetzt
	player.Team = team
	player:LoadCharacter() -- neu spawnen, TeamUniformen kleidet dann ein
end)

local function anmelden(player: Player)
	if not darfTesten(player) then
		return
	end
	-- Kurz warten, bis TeamUniformen die Teams angelegt hat.
	for _ = 1, 50 do
		if #teamListe() > 0 then
			break
		end
		task.wait(0.1)
	end
	if player.Parent then
		remote:FireClient(player, teamListe())
	end
end

Players.PlayerAdded:Connect(function(player)
	task.spawn(anmelden, player)
end)
for _, player in Players:GetPlayers() do
	task.spawn(anmelden, player)
end

Players.PlayerRemoving:Connect(function(player)
	letzterWechsel[player] = nil
end)
