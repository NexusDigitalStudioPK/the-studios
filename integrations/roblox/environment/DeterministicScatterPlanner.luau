--!strict
-- Deterministic, non-destructive foliage/prop placement planner.
-- Returns candidate placements only; it never clones, moves or deletes instances.
-- The caller supplies a raycast/surface sampler and owns Studio placement.

local ScatterPlanner = {}

export type SurfaceSample = {
	Position: Vector3,
	Normal: Vector3,
	Material: Enum.Material,
}

export type Config = {
	Seed: number,
	Count: number,
	MaxAttempts: number,
	BoundsMin: Vector2,
	BoundsMax: Vector2,
	MinimumSpacing: number,
	MinimumUpDot: number,
	MinimumScale: number,
	MaximumScale: number,
	AllowedMaterials: { [Enum.Material]: boolean },
	SampleSurface: (number, number) -> SurfaceSample?,
}

export type Placement = {
	Position: Vector3,
	Normal: Vector3,
	Material: Enum.Material,
	YawRadians: number,
	Scale: number,
}

export type Result = {
	Placements: { Placement },
	Attempts: number,
}

local function cellKey(cellX: number, cellZ: number): string
	return tostring(cellX) .. ":" .. tostring(cellZ)
end

local function validate(config: Config)
	assert(config.Count >= 0, "Count must be non-negative")
	assert(config.MaxAttempts >= config.Count, "MaxAttempts must be >= Count")
	assert(config.MinimumSpacing > 0, "MinimumSpacing must be positive")
	assert(config.MinimumUpDot >= -1 and config.MinimumUpDot <= 1, "MinimumUpDot must be in [-1, 1]")
	assert(config.MinimumScale > 0, "MinimumScale must be positive")
	assert(config.MaximumScale >= config.MinimumScale, "MaximumScale must be >= MinimumScale")
	assert(config.BoundsMax.X > config.BoundsMin.X, "BoundsMax.X must exceed BoundsMin.X")
	assert(config.BoundsMax.Y > config.BoundsMin.Y, "BoundsMax.Y must exceed BoundsMin.Y")
end

function ScatterPlanner.Plan(config: Config): Result
	validate(config)

	local random = Random.new(math.floor(config.Seed))
	local placements: { Placement } = {}
	local buckets: { [string]: { Vector3 } } = {}
	local attempts = 0
	local cellSize = config.MinimumSpacing

	while #placements < config.Count and attempts < config.MaxAttempts do
		attempts += 1

		local x = random:NextNumber(config.BoundsMin.X, config.BoundsMax.X)
		local z = random:NextNumber(config.BoundsMin.Y, config.BoundsMax.Y)
		local sample = config.SampleSurface(x, z)

		if sample ~= nil and sample.Normal.Magnitude > 0.0001 then
			local normal = sample.Normal.Unit
			local materialAllowed = config.AllowedMaterials[sample.Material] == true

			if normal.Y >= config.MinimumUpDot and materialAllowed then
				local cellX = math.floor(sample.Position.X / cellSize)
				local cellZ = math.floor(sample.Position.Z / cellSize)
				local canPlace = true

				for offsetX = -1, 1 do
					for offsetZ = -1, 1 do
						local bucket = buckets[cellKey(cellX + offsetX, cellZ + offsetZ)]
						if bucket ~= nil then
							for _, position in ipairs(bucket) do
								local dx = sample.Position.X - position.X
								local dz = sample.Position.Z - position.Z
								if dx * dx + dz * dz < config.MinimumSpacing * config.MinimumSpacing then
									canPlace = false
									break
								end
							end
						end
						if not canPlace then
							break
						end
					end
					if not canPlace then
						break
					end
				end

				if canPlace then
					local placement: Placement = {
						Position = sample.Position,
						Normal = normal,
						Material = sample.Material,
						YawRadians = random:NextNumber(0, math.pi * 2),
						Scale = random:NextNumber(config.MinimumScale, config.MaximumScale),
					}
					table.insert(placements, placement)

					local key = cellKey(cellX, cellZ)
					local bucket = buckets[key]
					if bucket == nil then
						bucket = {}
						buckets[key] = bucket
					end
					table.insert(bucket, sample.Position)
				end
			end
		end
	end

	return {
		Placements = placements,
		Attempts = attempts,
	}
end

return ScatterPlanner
