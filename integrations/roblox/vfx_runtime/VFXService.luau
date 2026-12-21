-- ModuleScript: ServerScriptService/Modules/VFXService
-- Only server code may call Broadcast after game-specific action validation.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local VFXService = {}
local ALLOWED = {
    ImpactRing = true,
    LevelUpPulse = true,
    TerritoryCaptured = true,
}
local MAX_COORDINATE = 100000

local function finiteVector3(value: any): boolean
    if typeof(value) ~= "Vector3" then
        return false
    end
    return value.X == value.X
        and value.Y == value.Y
        and value.Z == value.Z
        and math.abs(value.X) <= MAX_COORDINATE
        and math.abs(value.Y) <= MAX_COORDINATE
        and math.abs(value.Z) <= MAX_COORDINATE
end

local function getRemote(): RemoteEvent
    local remotes = ReplicatedStorage:FindFirstChild("Remotes")
    if not remotes then
        remotes = Instance.new("Folder")
        remotes.Name = "Remotes"
        remotes.Parent = ReplicatedStorage
    end
    local remote = remotes:FindFirstChild("GameplayVFX")
    if not remote then
        remote = Instance.new("RemoteEvent")
        remote.Name = "GameplayVFX"
        remote.Parent = remotes
    end
    assert(remote:IsA("RemoteEvent"), "ReplicatedStorage.Remotes.GameplayVFX must be a RemoteEvent")
    return remote
end

function VFXService.Init(): RemoteEvent
    return getRemote()
end

function VFXService.Broadcast(effectId: string, position: Vector3, color: Color3?)
    assert(ALLOWED[effectId] == true, "Effect ID is not allowlisted")
    assert(finiteVector3(position), "Position must be a finite, bounded Vector3")
    if color ~= nil then
        assert(typeof(color) == "Color3", "Color must be a Color3")
    end
    VFXService.Init():FireAllClients(effectId, position, color)
end

return VFXService
