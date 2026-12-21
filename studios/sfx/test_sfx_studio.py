import json
import tempfile
import unittest
import wave
from pathlib import Path

from studios.sfx.sfx_studio import generate_sound, synthesize


class SfxStudioTests(unittest.TestCase):
    def test_generates_real_pcm_wav_and_metadata(self):
        with tempfile.TemporaryDirectory() as temp:
            result = generate_sound("impact", temp, duration=0.12, sample_rate=12000, seed=4)
            with wave.open(result["wav"], "rb") as audio:
                self.assertEqual(audio.getnchannels(), 1)
                self.assertEqual(audio.getsampwidth(), 2)
                self.assertEqual(audio.getframerate(), 12000)
                frames = audio.readframes(audio.getnframes())
                peak = max(abs(int.from_bytes(frames[i:i + 2], "little", signed=True))
                           for i in range(0, len(frames), 2))
                self.assertGreater(peak, 100)
            metadata = json.loads(Path(result["metadata"]).read_text(encoding="utf-8"))
            self.assertEqual(metadata["studio"], "sculta-sfx")
            self.assertGreater(metadata["frames"], 0)

    def test_output_is_deterministic_for_same_seed(self):
        first, meta1 = synthesize("laser", 0.1, sample_rate=8000, seed=21)
        second, meta2 = synthesize("laser", 0.1, sample_rate=8000, seed=21)
        self.assertEqual(first, second)
        self.assertEqual(meta1["frames"], meta2["frames"])
        pitched, pitched_meta = synthesize("laser", 0.1, sample_rate=8000, seed=21, pitch=0.7)
        self.assertEqual(pitched_meta["pitch"], 0.7)
        self.assertNotEqual(first, pitched)

    def test_volume_control_is_not_normalized_away(self):
        quiet, _ = synthesize("laser", 0.1, sample_rate=8000, seed=5, volume=0.2)
        loud, _ = synthesize("laser", 0.1, sample_rate=8000, seed=5, volume=0.8)
        peak = lambda data: max(abs(int.from_bytes(data[i:i + 2], "little", signed=True))
                               for i in range(0, len(data), 2))
        self.assertGreater(peak(loud), peak(quiet) * 2)

    def test_invalid_pitch_is_rejected(self):
        with self.assertRaises(ValueError):
            synthesize("impact", 0.1, sample_rate=8000, pitch=8.0)

    def test_invalid_audio_duration_is_rejected(self):
        with self.assertRaises(ValueError):
            synthesize("explosion", 0.01)


if __name__ == "__main__":
    unittest.main()
