-- ModuleScript: ReplicatedStorage/Modules/VFXController
-- All output is local, temporary presentation. Never use this module to award gameplay outcomes.
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local GuiService = game:GetService("GuiService")
local VFXController = {}

local function impactRing(position: Vector3, color: Color3)
    local ring = Instance.new("Part")
    ring.Name = "LocalImpactRing"
    ring.Shape = Enum.PartType.Cylinder
    ring.Anchored = true
    ring.CanCollide = false
    ring.CanTouch = false
    ring.CanQuery = false
    ring.CastShadow = false
    ring.Material = Enum.Material.Neon
    ring.Color = color
    ring.Transparency = 0.2
    ring.Size = Vector3.new(0.12, 1, 1)
    ring.CFrame = CFrame.new(position) * CFrame.Angles(0, 0, math.rad(90))
    ring.Parent = workspace
    Debris:AddItem(ring, 0.6)
    TweenService
        :Create(ring, TweenInfo.new(0.38, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
            Size = Vector3.new(0.12, 10, 10),
            Transparency = 1,
        })
        :Play()
end

local function levelUpPulse(position: Vector3, color: Color3)
    local pulse = Instance.new("Part")
    pulse.Name = "LocalLevelUpPulse"
    pulse.Shape = Enum.PartType.Ball
    pulse.Anchored = true
    pulse.CanCollide = false
    pulse.CanTouch = false
    pulse.CanQuery = false
    pulse.CastShadow = false
    pulse.Material = Enum.Material.Neon
    pulse.Color = color
    pulse.Transparency = 0.35
    pulse.Size = Vector3.new(0.5, 0.5, 0.5)
    pulse.CFrame = CFrame.new(position)
    pulse.Parent = workspace
    Debris:AddItem(pulse, 0.7)
    TweenService
        :Create(pulse, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
            Size = Vector3.new(7, 7, 7),
            Transparency = 1,
        })
        :Play()
end

function VFXController.Play(effectId: string, position: Vector3, color: Color3?)
    if GuiService.ReducedMotionEnabled then
        return
    end
    if typeof(position) ~= "Vector3" then
        return
    end
    local tint = if typeof(color) == "Color3" then color else Color3.fromRGB(255, 220, 120)
    if effectId == "ImpactRing" or effectId == "TerritoryCaptured" then
        impactRing(position, tint)
    elseif effectId == "LevelUpPulse" then
        levelUpPulse(position, tint)
    end
end

return VFXController
