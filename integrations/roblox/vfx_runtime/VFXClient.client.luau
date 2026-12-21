-- LocalScript: StarterPlayerScripts/VFXClient
-- Renders only allowlisted transient effects. Does not grant rewards, damage, or unlocks.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local remotes = ReplicatedStorage:WaitForChild("Remotes")
local remote = remotes:WaitForChild("GameplayVFX")
local modules = ReplicatedStorage:WaitForChild("Modules")
local controller = require(modules:WaitForChild("VFXController"))

local allowed = {
    ImpactRing = true,
    LevelUpPulse = true,
    TerritoryCaptured = true,
}

remote.OnClientEvent:Connect(function(effectId, position, color)
    if type(effectId) ~= "string" or not allowed[effectId] then
        return
    end
    if typeof(position) ~= "Vector3" then
        return
    end
    if color ~= nil and typeof(color) ~= "Color3" then
        return
    end
    controller.Play(effectId, position, color)
end)
