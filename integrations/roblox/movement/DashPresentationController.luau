--!strict
-- LocalScript ModuleScript: ReplicatedStorage/Modules/DashPresentationController
-- Cosmetic presentation ONLY. This module must never set HumanoidRootPart.CFrame,
-- AssemblyLinearVelocity, dash distance, damage, cooldown, or server movement authority.
-- Call it after a locally accepted/predicted dash and reconcile/stop presentation if
-- the server rejects the movement request.

local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")

local DashPresentationController = {}

local MAX_SNAPSHOTS = 4
local activeSnapshots = 0
local fovGeneration = 0
local fovTween: Tween? = nil
local cameraBaseFov: number? = nil
local activeCamera: Camera? = nil

local function clampFinite(value: number, minimum: number, maximum: number, fallback: number): number
	if value ~= value or value == math.huge or value == -math.huge then
		return fallback
	end
	return math.clamp(value, minimum, maximum)
end

local function keepVisualChild(instance: Instance): boolean
	return instance:IsA("SurfaceAppearance")
		or instance:IsA("SpecialMesh")
		or instance:IsA("Decal")
		or instance:IsA("Texture")
end

local function stripGameplayChildren(part: BasePart)
	for _, child in ipairs(part:GetDescendants()) do
		if not keepVisualChild(child) then
			child:Destroy()
		end
	end
end

function DashPresentationController.PlayAfterimage(
	character: Model,
	tint: Color3?,
	lifetime: number?
): boolean
	if activeSnapshots >= MAX_SNAPSHOTS or not character:IsA("Model") or character.Parent == nil then
		return false
	end

	local safeLifetime = clampFinite(lifetime or 0.22, 0.08, 0.6, 0.22)
	local safeTint = if typeof(tint) == "Color3" then tint else Color3.fromRGB(180, 225, 255)
	local snapshot = Instance.new("Model")
	snapshot.Name = "LocalDashAfterimage"

	local partCount = 0
	for _, source in ipairs(character:GetDescendants()) do
		if source:IsA("BasePart") and source.Name ~= "HumanoidRootPart" then
			local ok, cloned = pcall(function()
				return source:Clone()
			end)

			if ok and cloned and cloned:IsA("BasePart") then
				stripGameplayChildren(cloned)
				cloned.Anchored = true
				cloned.CanCollide = false
				cloned.CanTouch = false
				cloned.CanQuery = false
				cloned.CastShadow = false
				cloned.Massless = true
				cloned.CFrame = source.CFrame
				cloned.Size = source.Size
				cloned.Color = safeTint
				cloned.Material = Enum.Material.Neon
				cloned.Transparency = math.max(source.Transparency, 0.58)
				cloned.Parent = snapshot
				partCount += 1
			end
		end
	end

	if partCount == 0 then
		snapshot:Destroy()
		return false
	end

	local camera = workspace.CurrentCamera
	snapshot.Parent = camera or workspace
	activeSnapshots += 1
	Debris:AddItem(snapshot, safeLifetime + 0.08)

	local fadeInfo = TweenInfo.new(safeLifetime, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	for _, ghostPart in ipairs(snapshot:GetChildren()) do
		if ghostPart:IsA("BasePart") then
			TweenService:Create(ghostPart, fadeInfo, { Transparency = 1 }):Play()
		end
	end

	task.delay(safeLifetime + 0.1, function()
		activeSnapshots = math.max(0, activeSnapshots - 1)
	end)

	return true
end

function DashPresentationController.PlayFovPulse(
	peakDelta: number?,
	riseTime: number?,
	recoverTime: number?,
	reducedMotion: boolean?
)
	if reducedMotion == true then
		return
	end

	local camera = workspace.CurrentCamera
	if camera == nil then
		return
	end

	local safeDelta = clampFinite(peakDelta or 5, 0, 12, 5)
	local safeRise = clampFinite(riseTime or 0.07, 0.03, 0.25, 0.07)
	local safeRecover = clampFinite(recoverTime or 0.18, 0.06, 0.6, 0.18)

	fovGeneration += 1
	local generation = fovGeneration
	if fovTween then
		fovTween:Cancel()
		fovTween = nil
	end

	if activeCamera ~= camera or cameraBaseFov == nil then
		activeCamera = camera
		cameraBaseFov = camera.FieldOfView
	end

	local baseline = cameraBaseFov
	local peak = math.clamp(baseline + safeDelta, 40, 100)
	local rise = TweenService:Create(
		camera,
		TweenInfo.new(safeRise, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ FieldOfView = peak }
	)
	fovTween = rise

	rise.Completed:Connect(function(playbackState)
		if playbackState ~= Enum.PlaybackState.Completed or generation ~= fovGeneration then
			return
		end
		local recover = TweenService:Create(
			camera,
			TweenInfo.new(safeRecover, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ FieldOfView = baseline }
		)
		fovTween = recover
		recover:Play()
	end)

	rise:Play()
end

function DashPresentationController.ResetCamera()
	fovGeneration += 1
	if fovTween then
		fovTween:Cancel()
		fovTween = nil
	end
	if activeCamera and cameraBaseFov then
		activeCamera.FieldOfView = cameraBaseFov
	end
	activeCamera = nil
	cameraBaseFov = nil
end

return DashPresentationController
