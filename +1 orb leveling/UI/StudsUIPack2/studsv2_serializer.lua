local PROPS = {
	GuiObject = {"Position","Size","AnchorPoint","BackgroundColor3","BackgroundTransparency","BorderSizePixel","ZIndex","Rotation","LayoutOrder","Visible","ClipsDescendants","AutoButtonColor"},
	TextLabel = {"Text","TextColor3","TextScaled","TextSize","FontFace","TextXAlignment","TextYAlignment","TextWrapped","TextTransparency","RichText"},
	ImageLabel = {"Image","ScaleType","TileSize","ImageTransparency","ImageColor3","SliceCenter"},
	ScrollingFrame = {"CanvasSize","ScrollBarThickness","AutomaticCanvasSize","ScrollingDirection","ScrollBarImageColor3"},
	UIStroke = {"Thickness","Color","ApplyStrokeMode","Transparency","StrokeSizingMode","LineJoinMode"},
	UIGradient = {"Color","Transparency","Rotation","Offset"},
	UICorner = {"CornerRadius"},
	UIAspectRatioConstraint = {"AspectRatio","DominantAxis","AspectType"},
	UIListLayout = {"FillDirection","HorizontalAlignment","VerticalAlignment","Padding","SortOrder"},
	UIGridLayout = {"CellSize","CellPadding","FillDirection","HorizontalAlignment","VerticalAlignment","SortOrder"},
	UIPadding = {"PaddingTop","PaddingBottom","PaddingLeft","PaddingRight"},
	UIShadow = {"Color","Transparency","Offset","BlurRadius","Spread"},
	UIScale = {"Scale"},
	UITextSizeConstraint = {"MaxTextSize","MinTextSize"},
}
local function num(n) return string.format("%.5g", n) end
local function enc(v)
	local t = typeof(v)
	if t == "string" then return string.format("%q", v)
	elseif t == "number" then return num(v)
	elseif t == "boolean" then return tostring(v)
	elseif t == "UDim2" then return "U2("..num(v.X.Scale)..","..num(v.X.Offset)..","..num(v.Y.Scale)..","..num(v.Y.Offset)..")"
	elseif t == "UDim" then return "UD("..num(v.Scale)..","..num(v.Offset)..")"
	elseif t == "Vector2" then return "V2("..num(v.X)..","..num(v.Y)..")"
	elseif t == "Color3" then return string.format("H(0x%02x%02x%02x)", math.floor(v.R*255+.5), math.floor(v.G*255+.5), math.floor(v.B*255+.5))
	elseif t == "Rect" then return "RC("..num(v.Min.X)..","..num(v.Min.Y)..","..num(v.Max.X)..","..num(v.Max.Y)..")"
	elseif t == "EnumItem" then return "E."..tostring(v.EnumType).."."..v.Name
	elseif t == "Font" then return "FT("..string.format("%q", v.Family)..",E.FontWeight."..v.Weight.Name..")"
	elseif t == "ColorSequence" then local k = {} for _, p in v.Keypoints do k[#k+1] = "{"..num(p.Time)..","..enc(p.Value).."}" end return "CS{"..table.concat(k, ",").."}"
	elseif t == "NumberSequence" then local k = {} for _, p in v.Keypoints do k[#k+1] = "{"..num(p.Time)..","..num(p.Value).."}" end return "NS{"..table.concat(k, ",").."}"
	end
	return nil
end
local defaults = {}
local function default(class, prop)
	defaults[class] = defaults[class] or (function() local ok, o = pcall(Instance.new, class) return ok and o or false end)()
	local d = defaults[class]
	if not d then return nil end
	local ok, v = pcall(function() return d[prop] end)
	return ok and v or nil
end
local lines = {}
local id = 0
local function ser(o, parentVar)
	id += 1
	local var = "I["..id.."]"
	local props = {}
	local lists = {}
	if o:IsA("GuiObject") then table.insert(lists, PROPS.GuiObject) end
	if o:IsA("TextLabel") or o:IsA("TextButton") or o:IsA("TextBox") then table.insert(lists, PROPS.TextLabel) end
	if o:IsA("ImageLabel") or o:IsA("ImageButton") then table.insert(lists, PROPS.ImageLabel) end
	if PROPS[o.ClassName] and not o:IsA("GuiObject") then table.insert(lists, PROPS[o.ClassName]) end
	if o:IsA("ScrollingFrame") then table.insert(lists, PROPS.ScrollingFrame) end
	for _, list in lists do
		for _, k in list do
			local ok, v = pcall(function() return o[k] end)
			if ok and v ~= nil and v ~= default(o.ClassName, k) then
				local e = enc(v)
				if e then props[#props+1] = k.."="..e end
			end
		end
	end
	lines[#lines+1] = var.."=N("..string.format("%q", o.ClassName)..","..string.format("%q", o.Name)..","..parentVar..",{"..table.concat(props, ",").."})"
	for _, c in o:GetChildren() do ser(c, var) end
end
