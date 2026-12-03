--!nonstrict
--[[
	TeamWaehler (Client)
	====================
	Baut den Testknopf samt Teamliste selbst auf – in Studio musst du keine
	Oberfläche zusammenklicken. Erscheint nur, wenn der Server die Liste
	schickt, also nur für erlaubte Spieler.

	Ablage: StarterPlayer -> StarterPlayerScripts -> als "LocalScript"
	Taste F2 blendet das Fenster ein und aus.
--]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local spieler = Players.LocalPlayer
local remote = ReplicatedStorage:WaitForChild("TeamWaehler", 30)
if not remote then
	return
end

local TASTE = Enum.KeyCode.F2

local function ecken(eltern: Instance, radius: number)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, radius)
	c.Parent = eltern
	return c
end

local function kontrast(farbe: Color3): Color3
	-- Helle Flächen bekommen dunkle Schrift, dunkle helle.
	local hell = 0.299 * farbe.R + 0.587 * farbe.G + 0.114 * farbe.B
	return if hell > 0.6 then Color3.fromRGB(20, 22, 26) else Color3.fromRGB(245, 246, 248)
end

local function aufbauen(liste)
	local alt = spieler:FindFirstChild("PlayerGui") and spieler.PlayerGui:FindFirstChild("TeamWaehler")
	if alt then
		alt:Destroy()
	end

	local gui = Instance.new("ScreenGui")
	gui.Name = "TeamWaehler"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.Parent = spieler:WaitForChild("PlayerGui")

	local knopf = Instance.new("TextButton")
	knopf.Name = "Umschalter"
	knopf.Size = UDim2.fromOffset(132, 34)
	knopf.Position = UDim2.new(0, 16, 1, -50)
	knopf.BackgroundColor3 = Color3.fromRGB(30, 34, 42)
	knopf.TextColor3 = Color3.fromRGB(235, 238, 243)
	knopf.Font = Enum.Font.GothamMedium
	knopf.TextSize = 14
	knopf.Text = "Team wählen"
	knopf.AutoButtonColor = true
	knopf.Parent = gui
	ecken(knopf, 8)

	local rahmen = Instance.new("Frame")
	rahmen.Name = "Panel"
	-- Polster oben/unten 10, Titel 22, je Eintrag 34 plus 6 Abstand
	rahmen.Size = UDim2.fromOffset(200, 42 + #liste * 40)
	rahmen.Position = UDim2.new(0, 16, 1, -58 - (42 + #liste * 40))
	rahmen.BackgroundColor3 = Color3.fromRGB(22, 25, 31)
	rahmen.BorderSizePixel = 0
	rahmen.Visible = false
	rahmen.Parent = gui
	ecken(rahmen, 10)

	local rand = Instance.new("UIStroke")
	rand.Color = Color3.fromRGB(52, 58, 70)
	rand.Thickness = 1
	rand.Parent = rahmen

	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0, 10)
	pad.PaddingLeft = UDim.new(0, 10)
	pad.PaddingRight = UDim.new(0, 10)
	pad.PaddingBottom = UDim.new(0, 10)
	pad.Parent = rahmen

	local anordnung = Instance.new("UIListLayout")
	anordnung.Padding = UDim.new(0, 6)
	anordnung.SortOrder = Enum.SortOrder.LayoutOrder
	anordnung.Parent = rahmen

	-- Der Titel läuft im selben Layout mit, sonst verschiebt ihn das
	-- UIListLayout mit den Knöpfen durcheinander.
	local titel = Instance.new("TextLabel")
	titel.LayoutOrder = 0
	titel.Size = UDim2.new(1, 0, 0, 22)
	titel.BackgroundTransparency = 1
	titel.TextXAlignment = Enum.TextXAlignment.Left
	titel.Font = Enum.Font.GothamBold
	titel.TextSize = 12
	titel.TextColor3 = Color3.fromRGB(150, 160, 176)
	titel.Text = "TEST – TEAM WÄHLEN"
	titel.Parent = rahmen

	for i, eintrag in liste do
		local b = Instance.new("TextButton")
		b.Name = eintrag.name
		b.LayoutOrder = i
		b.Size = UDim2.new(1, 0, 0, 34)
		b.BackgroundColor3 = eintrag.farbe
		b.TextColor3 = kontrast(eintrag.farbe)
		b.Font = Enum.Font.GothamMedium
		b.TextSize = 14
		b.Text = eintrag.name
		b.AutoButtonColor = true
		b.Parent = rahmen
		ecken(b, 7)

		b.Activated:Connect(function()
			rahmen.Visible = false
			knopf.Text = eintrag.name .. " …"
			remote:FireServer(eintrag.name)
			task.delay(1.5, function()
				if knopf.Parent then
					knopf.Text = "Team wählen"
				end
			end)
		end)
	end

	local function umschalten()
		rahmen.Visible = not rahmen.Visible
	end
	knopf.Activated:Connect(umschalten)

	UserInputService.InputBegan:Connect(function(input, getippt)
		if getippt then
			return
		end
		if input.KeyCode == TASTE then
			umschalten()
		end
	end)
end

remote.OnClientEvent:Connect(aufbauen)
