# Roblox Audio object export

Sculta SFX Studio can export a Luau factory for Roblox's modular Audio API.
This is separate from WAV synthesis: generate the WAV, upload it through Roblox
Studio/Creator Dashboard, obtain an asset ID, then generate the wiring module.

## 2D audio

```bash
python -m studios.sfx.roblox_audio_export --asset-id 123456 --mode 2d --output output/sfx/RobloxAudio.lua
```

The factory connects AudioPlayer.Output to AudioDeviceOutput.Input with a Wire.
Use it for non-positional UI, music, and global feedback. Pass a suitable
container such as SoundService as the parent.

## 3D positional audio

```bash
python -m studios.sfx.roblox_audio_export --asset-id 123456 --mode 3d --output output/sfx/RobloxSpatialAudio.lua
```

The factory connects AudioPlayer.Output to AudioEmitter.Input. Pass a BasePart
or Attachment as parent so the emitter has a world position. Roblox's listener
system handles spatial reception; configure distance/angle attenuation in Studio
for the intended experience.

Both modes support volume and looping. The generated module deliberately uses
AudioPlayer, AudioDeviceOutput/AudioEmitter, and Wire rather than deprecated
Sound/SoundGroup patterns. It does not upload files, grant asset permissions,
or prove Studio runtime behavior. Audio imported into Roblox must be owned or
licensed by the uploader and permitted for the target experience.

## Validation

```bash
python -m unittest studios.sfx.test_roblox_audio_export
python -m unittest studios.sfx.test_sfx_studio
```

## Official Creator Hub references

- https://create.roblox.com/docs/audio/objects
- https://create.roblox.com/docs/reference/engine/classes/AudioPlayer
- https://create.roblox.com/docs/reference/engine/classes/AudioEmitter
- https://create.roblox.com/docs/reference/engine/classes/AudioDeviceOutput
- https://create.roblox.com/docs/reference/engine/classes/Wire
- https://create.roblox.com/docs/audio/assets
