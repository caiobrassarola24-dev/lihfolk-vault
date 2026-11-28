-- DarkDragon_Rig.luau: run in the Studio Command Bar with the imported DarkDragon model selected.
-- Written by blockpet.py. Fits Blender -> Roblox axes, scale and offset from the piece centres, then adds an invisible
-- anchored HumanoidRootPart, one Motor6D "<Bone>Joint" per piece and an AnimationController + Animator.
local PIECES = {
	Body = {0.0000, 0.0246, 1.3040},
	Head = {0.0000, -0.8450, 2.3085},
	Tail1 = {0.0000, 0.8500, 0.8033},
	Tail2 = {0.0000, 1.4000, 0.5809},
	Tail3 = {0.0000, 1.9375, 0.4200},
	HornL = {0.2550, -0.5150, 2.8300},
	ArmL = {0.3600, -0.4268, 0.9981},
	LegBL = {0.4050, 0.0500, 0.4150},
	Wing1L = {0.6384, 0.2500, 1.7424},
	Wing2L = {1.4207, 0.2500, 2.3031},
	HornR = {-0.2550, -0.5150, 2.8300},
	ArmR = {-0.3600, -0.4268, 0.9981},
	LegBR = {-0.4050, 0.0500, 0.4150},
	Wing1R = {-0.6384, 0.2500, 1.7424},
	Wing2R = {-1.4207, 0.2500, 2.3031},
}
local BONES = {
	Body = {parent = nil, pivot = {0.0000, 0.1000, 1.0000}},
	Head = {parent = "Body", pivot = {0.0000, -0.5500, 1.9000}},
	HornL = {parent = "Head", pivot = {0.2500, -0.6000, 2.5500}},
	HornR = {parent = "Head", pivot = {-0.2500, -0.6000, 2.5500}},
	LegBL = {parent = "Body", pivot = {0.3800, 0.2000, 0.7500}},
	ArmL = {parent = "Body", pivot = {0.3200, -0.3000, 1.1000}},
	Tail1 = {parent = "Body", pivot = {0.0000, 0.6000, 0.8500}},
	Tail2 = {parent = "Tail1", pivot = {0.0000, 1.1500, 0.6000}},
	Tail3 = {parent = "Tail2", pivot = {0.0000, 1.6500, 0.4500}},
	Wing1L = {parent = "Body", pivot = {0.3500, 0.2500, 1.3500}},
	Wing2L = {parent = "Wing1L", pivot = {1.3000, 0.2500, 1.7500}},
	LegBR = {parent = "Body", pivot = {-0.3800, 0.2000, 0.7500}},
	ArmR = {parent = "Body", pivot = {-0.3200, -0.3000, 1.1000}},
	Wing1R = {parent = "Body", pivot = {-0.3500, 0.2500, 1.3500}},
	Wing2R = {parent = "Wing1R", pivot = {-1.3000, 0.2500, 1.7500}},
}
local ROOT_BONE = "Body"

local model = game:GetService("Selection"):Get()[1]
assert(model and model:IsA("Model"), "Select the imported DarkDragon model first")
local parts = {}
for name in PIECES do
	local part = model:FindFirstChild(name, true)
	assert(part and part:IsA("BasePart"), "Missing piece " .. name)
	parts[name] = part
end

-- best signed axis permutation + uniform scale + offset (least squares on the piece centres)
local best
for _, perm in {{1, 2, 3}, {1, 3, 2}, {2, 1, 3}, {2, 3, 1}, {3, 1, 2}, {3, 2, 1}} do
	for sx = -1, 1, 2 do for sy = -1, 1, 2 do for sz = -1, 1, 2 do
		local function map(v)
			return Vector3.new(sx * v[perm[1]], sy * v[perm[2]], sz * v[perm[3]])
		end
		local n, meanB, meanR = 0, Vector3.zero, Vector3.zero
		for name, centre in PIECES do
			n += 1
			meanB += map(centre)
			meanR += parts[name].Position
		end
		meanB /= n
		meanR /= n
		local num, den = 0, 0
		for name, centre in PIECES do
			local b, r = map(centre) - meanB, parts[name].Position - meanR
			num += b:Dot(r)
			den += b:Dot(b)
		end
		local scale = den > 0 and num / den or 1
		local err = 0
		for name, centre in PIECES do
			err = math.max(err, ((map(centre) - meanB) * scale + meanR - parts[name].Position).Magnitude)
		end
		if scale > 0 and (not best or err < best.err) then
			best = {map = map, scale = scale, meanB = meanB, meanR = meanR, err = err}
		end
	end end end
end
local function toWorld(v)
	return (best.map(v) - best.meanB) * best.scale + best.meanR
end
local function toDirection(v)
	return best.map(v).Unit
end

local old = model:FindFirstChild("HumanoidRootPart")
if old then old:Destroy() end
for _, d in model:GetDescendants() do
	if d:IsA("Motor6D") or d:IsA("WeldConstraint") or d:IsA("Weld") then d:Destroy() end
end

local front, up = toDirection({0, -1, 0}), toDirection({0, 0, 1})
local frame = CFrame.lookAlong(Vector3.zero, front, up)
local root = Instance.new("Part")
root.Name = "HumanoidRootPart"
root.Size = Vector3.new(1, 1, 1)
root.Transparency = 1
root.Anchored = true
root.CanCollide = false
root.CanQuery = false
root.CanTouch = false
root.CFrame = frame + toWorld(BONES[ROOT_BONE].pivot)
root.Parent = model
model.PrimaryPart = root

for name, bone in BONES do
	local part = parts[name]
	if part then
		part.Anchored = false
		part.CanCollide = false
		part.Massless = true
		local parentPart, up_ = root, bone.parent
		while up_ do
			if parts[up_] then parentPart = parts[up_] break end
			up_ = BONES[up_].parent
		end
		local joint = frame + toWorld(bone.pivot)
		local motor = Instance.new("Motor6D")
		motor.Name = name .. "Joint"
		motor.Part0 = parentPart
		motor.Part1 = part
		motor.C0 = parentPart.CFrame:ToObjectSpace(joint)
		motor.C1 = part.CFrame:ToObjectSpace(joint)
		motor.Parent = parentPart
	end
end

local controller = model:FindFirstChildOfClass("AnimationController") or Instance.new("AnimationController")
controller.Parent = model
if not controller:FindFirstChildOfClass("Animator") then
	Instance.new("Animator").Parent = controller
end
print(string.format("DarkDragon rig: fit error %.3f studs, scale %.3f, %d pieces", best.err, best.scale, #model:GetDescendants()))
