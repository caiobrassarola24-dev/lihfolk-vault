-- Studs UI Pack 2 restyle (owner 2026-11-22): copy ONLY the template's style onto our HUD, keep our values/icons.
local GUI = game.StarterGui.GameUI
local H, M = GUI.HUD, GUI.Main
local CS = game:GetService("CollectionService")
local STUD = "rbxassetid://70699239093270"
local BOLD = Font.new("rbxasset://fonts/families/GothamSSm.json", Enum.FontWeight.ExtraBold)
local DARK = Color3.fromRGB(25, 25, 25)
local SHINE = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.0237, 0.247), NumberSequenceKeypoint.new(0.1297, 1),
	NumberSequenceKeypoint.new(0.2768, 0.247), NumberSequenceKeypoint.new(0.3479, 1), NumberSequenceKeypoint.new(0.3628, 0.253),
	NumberSequenceKeypoint.new(0.6559, 1), NumberSequenceKeypoint.new(0.8367, 0.284), NumberSequenceKeypoint.new(0.8404, 1),
	NumberSequenceKeypoint.new(0.9913, 0.237), NumberSequenceKeypoint.new(1, 1),
})
local log = {}

local function new(class, props, parent)
	local o = Instance.new(class)
	for k, v in props or {} do o[k] = v end
	o.Parent = parent
	return o
end
local function clear(parent, name)
	for _, c in parent:GetChildren() do if c.Name == name then c:Destroy() end end
end
local function grad2(parent, c1, c2, rot)
	local g = parent:FindFirstChildOfClass("UIGradient") or new("UIGradient", {}, parent)
	g.Color = ColorSequence.new(c1, c2)
	g.Rotation = rot or 90
	g.Transparency = NumberSequence.new(0)
	return g
end
local function gradColors(g)
	local k = g and g.Color.Keypoints
	if not k then return Color3.new(1, 1, 1), Color3.new(0.5, 0.5, 0.5) end
	return k[1].Value, k[#k].Value
end
-- template studs: tiled stud texture faded at the top, a bit MORE visible than the template (owner request)
local function studs(container, tilePx, zi)
	local s = container:FindFirstChild("Studs")
	if not s then
		s = new("ImageLabel", {Name = "Studs", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1)}, container)
		new("UICorner", {CornerRadius = UDim.new(0.1, 0)}, s)
	end
	s.Image = STUD
	s.ScaleType = Enum.ScaleType.Tile
	s.TileSize = UDim2.fromOffset(tilePx, tilePx)
	s.ImageTransparency = 0.2
	s.ImageColor3 = Color3.new(1, 1, 1)
	s.ZIndex = zi or s.ZIndex
	local g = s:FindFirstChildOfClass("UIGradient") or new("UIGradient", {}, s)
	g.Rotation = 90
	g.Color = ColorSequence.new(Color3.new(1, 1, 1))
	g.Transparency = NumberSequence.new({NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 0)})
	return s
end
local function effect(container, rot, zi)
	clear(container, "Sheen")
	clear(container, "Effect")
	local e = new("Frame", {Name = "Effect", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.5, BorderSizePixel = 0,
		ZIndex = zi or 4}, container)
	new("UIGradient", {Transparency = SHINE, Rotation = rot or 41}, e)
	return e
end
local function innerStroke(container, th)
	clear(container, "Inner")
	return new("UIStroke", {Name = "Inner", Color = Color3.new(1, 1, 1), Transparency = 0.33, Thickness = th or 2,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border, LineJoinMode = Enum.LineJoinMode.Miter}, container)
end
local function shadowGlow(parent, color)
	clear(parent, "UIShadow")
	pcall(function()
		local s = Instance.new("UIShadow")
		s.Color = color
		s.BlurRadius = UDim.new(0, 16)
		s.Parent = parent
	end)
end
-- template text: GothamSSm ExtraBold, white, dark outline + a dark copy under it (StudsV2Client draws the copy)
local function text(label)
	if not label then return end
	label.FontFace = BOLD
	label.TextColor3 = Color3.new(1, 1, 1)
	local st = label:FindFirstChildOfClass("UIStroke")
	if st then st.Color = DARK st.LineJoinMode = Enum.LineJoinMode.Round end
	CS:AddTag(label, "StudsV2Text")
end
local function darker(c, k) return c:Lerp(Color3.new(0, 0, 0), k) end

-- side / menu button in the template style (our colours + icon + caption)
local function styleButton(btn, opts)
	opts = opts or {}
	local cont = btn:FindFirstChild("Container")
	if not cont then return end
	local c1, c2 = gradColors(cont:FindFirstChildOfClass("UIGradient"))
	c1, c2 = opts.c1 or c1, opts.c2 or c2
	grad2(cont, c1, c2, 90)
	btn.BackgroundColor3 = darker(c2, 0.55)
	btn.BackgroundTransparency = 0
	btn.AutoButtonColor = false
	cont.ClipsDescendants = true
	studs(cont, opts.tile or 34, cont.ZIndex)
	effect(cont, opts.rot or 41, cont.ZIndex + 3)
	innerStroke(cont, 2)
	local outer = btn:FindFirstChildOfClass("UIStroke")
	if outer then outer.Color = darker(c2, 0.82) outer.LineJoinMode = Enum.LineJoinMode.Miter end
	local icon = btn:FindFirstChild("Icon") or btn:FindFirstChild("OfferIcon")
	clear(cont, "ImageBg")
	if icon and icon:IsA("ImageLabel") and icon.Image ~= "" and opts.bg ~= false then
		new("ImageLabel", {Name = "ImageBg", BackgroundTransparency = 1, Image = icon.Image, ScaleType = Enum.ScaleType.Fit,
			ImageTransparency = 0.5, Position = UDim2.fromScale(-0.3, -0.7), Size = UDim2.fromScale(1.35, 2.8),
			ZIndex = cont.ZIndex + 1}, cont)
	end
	shadowGlow(btn, c1)
	text(btn:FindFirstChild("Caption"))
	log[#log + 1] = "button " .. btn:GetFullName()
end

---------------------------------------------------------------- left side buttons
for _, b in H.Left:GetChildren() do
	if b:IsA("TextButton") then styleButton(b, {tile = b.Name == "Store" and 30 or 34}) end
end

---------------------------------------------------------------- level bar (template bar: light bar, orange striped fill)
do
	local bar = H.Bottom.XPBar
	bar.BackgroundColor3 = Color3.new(1, 1, 1)
	bar.BackgroundTransparency = 0
	grad2(bar, Color3.fromRGB(225, 225, 225), Color3.new(1, 1, 1), 90)
	studs(bar, 30, bar.ZIndex)
	local st = bar:FindFirstChildOfClass("UIStroke")
	if st then st.Color = Color3.new(0, 0, 0) st.Thickness = 3.5 st.LineJoinMode = Enum.LineJoinMode.Miter end
	clear(bar, "InnerLine")
	local il = new("Frame", {Name = "InnerLine", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 4}, bar)
	new("UIStroke", {Color = Color3.new(1, 1, 1), Transparency = 0.33, Thickness = 2.5, ApplyStrokeMode = Enum.ApplyStrokeMode.Border}, il)
	local fill = bar.Fill
	grad2(fill, Color3.fromRGB(255, 234, 0), Color3.fromRGB(255, 106, 0), 90)
	studs(fill, 30, fill.ZIndex)
	effect(fill, 21, fill.ZIndex + 1)
	innerStroke(fill, 2)
	for _, n in {"Level", "XP", "Progress"} do text(bar:FindFirstChild(n)) end
	log[#log + 1] = "level bar"
end

---------------------------------------------------------------- power packs: off the bar, to a side column (bottom right)
do
	local col = H:FindFirstChild("PowerPacks") or new("Frame", {Name = "PowerPacks"}, H)
	col.BackgroundTransparency = 1
	col.AnchorPoint = Vector2.new(1, 1)
	col.Position = UDim2.new(1, -16, 1, -14)
	col.Size = UDim2.fromOffset(196, 150)
	if not col:FindFirstChild("LayoutScale") then new("UIScale", {Name = "LayoutScale"}, col) end
	if not col:FindFirstChildOfClass("UIListLayout") then
		new("UIListLayout", {Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder,
			HorizontalAlignment = Enum.HorizontalAlignment.Right, VerticalAlignment = Enum.VerticalAlignment.Bottom}, col)
	end
	local GREEN = {Color3.fromRGB(255, 255, 0), Color3.fromRGB(21, 255, 0)}
	for i, n in {"SmallBoost", "MediumBoost", "LargeBoost"} do
		local b = H.Bottom:FindFirstChild(n) or col:FindFirstChild(n)
		if b then
			b.Parent = col
			b.LayoutOrder = i
			b.Position = UDim2.new()
			b.Size = UDim2.fromOffset(196, 42)
			b.Visible = true
			styleButton(b, {c1 = GREEN[1], c2 = GREEN[2], tile = 26, rot = 21, bg = false})
			b.BackgroundColor3 = Color3.fromRGB(7, 138, 0)
			local cap = b:FindFirstChild("Caption")
			if cap then
				cap.Position = UDim2.fromOffset(4, 1)
				cap.Size = UDim2.new(1, -8, 1, -7)
				cap.TextXAlignment = Enum.TextXAlignment.Center
			end
			local o = b:FindFirstChildOfClass("UIStroke")
			if o then o.Color = Color3.new(0, 0, 0) end
		end
	end
	-- the bottom block was taller to hold those buttons: slide the bar and its labels down into the free space
	if not H.Bottom:GetAttribute("StudsV2Shifted") then
		for _, c in H.Bottom:GetChildren() do
			if c:IsA("GuiObject") and not c.Name:find("^AutoClick") then
				c.Position += UDim2.fromOffset(0, 39)
			end
		end
		H.Bottom:SetAttribute("StudsV2Shifted", true)
	end
	local ae = H:FindFirstChild("ActiveEffects")
	if ae then ae.Position = UDim2.new(1, -18, 1, -176) end
	log[#log + 1] = "power packs column"
end

---------------------------------------------------------------- X2 Strength card in the template "X2 Money" style
do
	local card = H.Right.DoublePower
	local cont = card.Container
	local rainbow = cont:FindFirstChildOfClass("UIGradient") or new("UIGradient", {}, cont)
	rainbow.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Color3.fromRGB(234, 0, 255)), ColorSequenceKeypoint.new(0.25, Color3.fromRGB(255, 0, 140)),
		ColorSequenceKeypoint.new(0.5, Color3.fromRGB(255, 234, 0)), ColorSequenceKeypoint.new(0.75, Color3.fromRGB(0, 238, 255)),
		ColorSequenceKeypoint.new(1, Color3.fromRGB(234, 0, 255)),
	})
	rainbow.Rotation = -160
	rainbow.Transparency = NumberSequence.new(0)
	card.Size = UDim2.fromOffset(186, 62)
	card.Position = UDim2.fromOffset(0, 46)
	card.BackgroundColor3 = DARK
	cont.ClipsDescendants = true
	studs(cont, 30, cont.ZIndex)
	effect(cont, 21, cont.ZIndex + 3)
	innerStroke(cont, 2)
	clear(cont, "ImageBg")
	new("ImageLabel", {Name = "ImageBg", BackgroundTransparency = 1, Image = card.OfferIcon.Image, ScaleType = Enum.ScaleType.Fit,
		ImageTransparency = 0.5, Position = UDim2.fromScale(-0.3, -1.1), Size = UDim2.fromScale(1.6, 3.4), ZIndex = cont.ZIndex + 1}, cont)
	card.OfferIcon.Visible = false
	for _, n in {"Caption", "OfferTag"} do local x = card:FindFirstChild(n) if x then x.Visible = false end end
	local outer = card:FindFirstChildOfClass("UIStroke")
	if outer then outer.Color = Color3.fromRGB(39, 34, 0) outer.Thickness = 3.5 end
	shadowGlow(card, Color3.fromRGB(255, 85, 255))
	local mult, word = card.Mult, card.Word
	mult.Position = UDim2.fromOffset(12, 6) mult.Size = UDim2.fromOffset(62, 40) mult.ZIndex = 20
	word.Position = UDim2.fromOffset(74, 10) word.Size = UDim2.fromOffset(104, 32) word.ZIndex = 20
	mult.TextXAlignment = Enum.TextXAlignment.Right word.TextXAlignment = Enum.TextXAlignment.Left
	text(mult) text(word)
	local row = card.PriceRow
	row.AnchorPoint = Vector2.new(0, 0.5)
	row.Position = UDim2.new(0, 0, 1, 0)
	row.Size = UDim2.fromOffset(186, 28)
	row.ZIndex = 25
	for _, x in row:GetChildren() do if x:IsA("GuiObject") then x.ZIndex = 25 end end
	text(row:FindFirstChild("Only"))
	local price = row:FindFirstChild("Price")
	text(price)
	if price then
		clear(price, "UIGradient")
		new("UIGradient", {Color = ColorSequence.new(Color3.fromRGB(255, 255, 0), Color3.fromRGB(21, 255, 0)), Rotation = 90}, price)
	end
	log[#log + 1] = "x2 strength card"
end

---------------------------------------------------------------- Starter Pack side button (template gift) + offer window
do
	local right = H.Right
	clear(right, "StarterPack")
	local sp = new("ImageButton", {Name = "StarterPack", BackgroundTransparency = 1, Image = "rbxassetid://98508264222687",
		ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 0, 34),
		Size = UDim2.fromOffset(96, 112), AutoButtonColor = false}, right)
	sp:SetAttribute("OpenMenu", "StarterPackOffer")
	new("ImageLabel", {Name = "Icon", BackgroundTransparency = 1, Image = "rbxassetid://122857906055586", ScaleType = Enum.ScaleType.Fit,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.9, 0.9), ZIndex = 10}, sp)
	local function lbl(name, t, y, h)
		local l = new("TextLabel", {Name = name, BackgroundTransparency = 1, Text = t, TextScaled = true, FontFace = BOLD,
			TextColor3 = Color3.new(1, 1, 1), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, y),
			Size = UDim2.fromScale(1.05, h), ZIndex = 15}, sp)
		new("UIStroke", {Color = DARK, Thickness = 2.4, LineJoinMode = Enum.LineJoinMode.Round}, l)
		CS:AddTag(l, "StudsV2Text")
		return l
	end
	lbl("Name", "Starter Pack", 0.13, 0.22)
	local price = lbl("Price", "19", 0.87, 0.22)
	new("UIGradient", {Color = ColorSequence.new(Color3.fromRGB(255, 255, 0), Color3.fromRGB(21, 255, 0)), Rotation = 90}, price)

	-- offer window: the same Starter Pack as the Store (art, 3 perks, price), template popup look
	clear(M, "StarterPackOffer")
	local w = new("Frame", {Name = "StarterPackOffer", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.52),
		Size = UDim2.fromOffset(600, 300), BackgroundTransparency = 1, Visible = false, ZIndex = 30}, M)
	w:SetAttribute("OrbitMenu", true)
	local body = new("Frame", {Name = "Body", Position = UDim2.fromOffset(0, 40), Size = UDim2.new(1, 0, 1, -40),
		BackgroundColor3 = Color3.new(1, 1, 1), BorderSizePixel = 0, ZIndex = 30}, w)
	grad2(body, Color3.fromRGB(255, 80, 200), Color3.fromRGB(120, 30, 210), 90)
	studs(body, 40, 31)
	effect(body, 21, 32)
	innerStroke(body, 3)
	new("UIStroke", {Name = "Outer", Color = Color3.fromRGB(40, 0, 50), Thickness = 5, ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		LineJoinMode = Enum.LineJoinMode.Miter}, w)
	local head = new("Frame", {Name = "Header", Size = UDim2.new(1, 0, 0, 62), BackgroundColor3 = Color3.new(1, 1, 1),
		BorderSizePixel = 0, ZIndex = 33}, w)
	grad2(head, Color3.fromRGB(255, 214, 60), Color3.fromRGB(255, 120, 0), 90)
	studs(head, 30, 34)
	innerStroke(head, 2)
	new("UIStroke", {Name = "Outer", Color = Color3.fromRGB(60, 30, 0), Thickness = 4, ApplyStrokeMode = Enum.ApplyStrokeMode.Border}, head)
	new("ImageLabel", {Name = "Icon", BackgroundTransparency = 1, Image = "rbxassetid://122857906055586", ScaleType = Enum.ScaleType.Fit,
		Position = UDim2.fromOffset(10, -22), Size = UDim2.fromOffset(84, 84), ZIndex = 37}, head)
	local function t(parent, name, s, pos, size, z, align)
		local l = new("TextLabel", {Name = name, BackgroundTransparency = 1, Text = s, TextScaled = true, FontFace = BOLD,
			TextColor3 = Color3.new(1, 1, 1), Position = pos, Size = size, ZIndex = z, TextXAlignment = align or Enum.TextXAlignment.Center}, parent)
		new("UIStroke", {Color = DARK, Thickness = 3, LineJoinMode = Enum.LineJoinMode.Round}, l)
		CS:AddTag(l, "StudsV2Text")
		return l
	end
	t(head, "Title", "Starter Pack", UDim2.fromOffset(100, 8), UDim2.fromOffset(300, 46), 37, Enum.TextXAlignment.Left)
	local close = new("TextButton", {Name = "Close", Text = "", AutoButtonColor = false, BackgroundColor3 = Color3.fromRGB(110, 0, 20),
		AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -10, 0.5, 0), Size = UDim2.fromOffset(48, 46), ZIndex = 38}, head)
	close:SetAttribute("CloseMenu", true)
	local cc = new("Frame", {Name = "Container", Size = UDim2.new(1, 0, 1, -4), BackgroundColor3 = Color3.new(1, 1, 1), BorderSizePixel = 0, ZIndex = 39}, close)
	grad2(cc, Color3.fromRGB(255, 80, 110), Color3.fromRGB(220, 0, 40), 90)
	innerStroke(cc, 2)
	new("UIStroke", {Color = Color3.fromRGB(40, 0, 10), Thickness = 3}, close)
	t(close, "Caption", "X", UDim2.fromOffset(4, 2), UDim2.new(1, -8, 1, -10), 41)
	-- left: pack art inside a plate
	local plate = new("Frame", {Name = "Plate", Position = UDim2.fromOffset(18, 18), Size = UDim2.fromOffset(190, 190),
		BackgroundColor3 = Color3.fromRGB(255, 236, 160), BorderSizePixel = 0, ZIndex = 33}, body)
	grad2(plate, Color3.fromRGB(255, 240, 170), Color3.fromRGB(255, 170, 40), 90)
	studs(plate, 32, 34)
	innerStroke(plate, 2)
	new("UIStroke", {Name = "Outer", Color = Color3.fromRGB(70, 30, 0), Thickness = 4}, plate)
	new("ImageLabel", {Name = "Art", BackgroundTransparency = 1, Image = "rbxassetid://121625372007270", ScaleType = Enum.ScaleType.Fit,
		Position = UDim2.fromScale(0.04, 0.04), Size = UDim2.fromScale(0.92, 0.92), ZIndex = 36}, plate)
	t(body, "Plus", "=", UDim2.fromOffset(212, 90), UDim2.fromOffset(34, 40), 36)
	-- right: the three items (same as the Store card)
	local items = {
		{"rbxassetid://123454072832140", "Void Cube", "Pet x10"},
		{"rbxassetid://115124820780410", "x2 Power", "1 hour"},
		{"rbxassetid://85191169051998", "x2 Wins", "1 hour"},
	}
	for i, it in items do
		local x = 250 + (i - 1) * 112
		local tile = new("Frame", {Name = "Item" .. i, Position = UDim2.fromOffset(x, 18), Size = UDim2.fromOffset(102, 128),
			BackgroundColor3 = Color3.new(1, 1, 1), BorderSizePixel = 0, ZIndex = 33}, body)
		grad2(tile, Color3.fromRGB(255, 210, 90), Color3.fromRGB(255, 120, 20), 90)
		studs(tile, 26, 34)
		effect(tile, 41, 35)
		innerStroke(tile, 2)
		new("UIStroke", {Name = "Outer", Color = Color3.fromRGB(60, 20, 0), Thickness = 3}, tile)
		new("ImageLabel", {Name = "Icon", BackgroundTransparency = 1, Image = it[1], ScaleType = Enum.ScaleType.Fit,
			Position = UDim2.fromOffset(16, 18), Size = UDim2.fromOffset(70, 70), ZIndex = 37}, tile)
		t(tile, "Amount", it[3], UDim2.fromOffset(4, 2), UDim2.new(1, -8, 0, 20), 38)
		t(tile, "Name", it[2], UDim2.fromOffset(4, 94), UDim2.new(1, -8, 0, 28), 38)
	end
	-- buy button (green template button): same product as the Store card
	local buy = new("TextButton", {Name = "Buy", Text = "", AutoButtonColor = false, BackgroundColor3 = Color3.fromRGB(7, 138, 0),
		Position = UDim2.fromOffset(250, 162), Size = UDim2.fromOffset(326, 62), ZIndex = 34}, body)
	buy:SetAttribute("Product", "StarterPack")
	local bc = new("Frame", {Name = "Container", Size = UDim2.new(1, 0, 1, -5), BackgroundColor3 = Color3.new(1, 1, 1), BorderSizePixel = 0,
		ZIndex = 35, ClipsDescendants = true}, buy)
	grad2(bc, Color3.fromRGB(255, 255, 0), Color3.fromRGB(21, 255, 0), 90)
	studs(bc, 28, 36)
	effect(bc, 21, 37)
	innerStroke(bc, 2)
	new("UIStroke", {Color = Color3.new(0, 0, 0), Thickness = 3.5}, buy)
	shadowGlow(buy, Color3.fromRGB(170, 255, 127))
	new("ImageLabel", {Name = "RobuxIcon", BackgroundTransparency = 1, Image = "rbxassetid://132185731364109", ScaleType = Enum.ScaleType.Fit,
		Position = UDim2.fromOffset(100, 12), Size = UDim2.fromOffset(36, 36), ZIndex = 40}, buy)
	t(buy, "Caption", "19", UDim2.fromOffset(140, 6), UDim2.fromOffset(120, 46), 40, Enum.TextXAlignment.Left)
	local value = new("Frame", {Name = "Value", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(1, -6, 0, 4), Size = UDim2.fromOffset(92, 32),
		Rotation = 12, BackgroundColor3 = Color3.fromRGB(255, 40, 60), BorderSizePixel = 0, ZIndex = 45}, buy)
	new("UIStroke", {Color = DARK, Thickness = 3}, value)
	t(value, "Caption", "VALUE!", UDim2.fromOffset(4, 2), UDim2.new(1, -8, 1, -4), 46)
	log[#log + 1] = "starter pack button + window"
end
return table.concat(log, "\n")
