-- Server Script: ServerScriptService/VFXServerBootstrap
-- Ensures the allowlisted VFX RemoteEvent exists before LocalScripts wait for it.
local ServerScriptService = game:GetService("ServerScriptService")
local modules = ServerScriptService:WaitForChild("Modules")
local serviceModule = modules:WaitForChild("VFXService")
assert(serviceModule:IsA("ModuleScript"), "VFXService must be a ModuleScript")
local VFXService = require(serviceModule)
VFXService.Init()
print(
    "[VFX] GameplayVFX RemoteEvent initialized. Gameplay callers must validate outcomes before broadcasting."
)
