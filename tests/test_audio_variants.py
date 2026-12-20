"""Opt-in audio needs its components and settings without changing the default build."""
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import generate_entries
import profiles


class AudioVariants(unittest.TestCase):
    def test_metadata_includes_optional_transport_but_default_resolution_does_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / 'board.yaml').write_text(
                'packages:\n  audio: !include audio/${TRANSPORT}.yaml\n'
                'substitutions:\n  TRANSPORT: "i2s"\n')
            (root / 'audio').mkdir()
            (root / 'audio/i2s.yaml').write_text('microphone:\n  - platform: i2s_audio\n')
            (root / 'audio/aec.yaml').write_text('packages:\n  shared: !include ../shared.yaml\n')
            (root / 'shared.yaml').write_text('esp_aec:\n  id: board_aec\n')
            normal = profiles.chain(root / 'board.yaml')
            metadata = profiles.chain(root / 'board.yaml', all_variants=True)
            self.assertNotIn(root / 'audio/aec.yaml', normal)
            self.assertNotIn(root / 'shared.yaml', normal)
            self.assertIn(root / 'audio/aec.yaml', metadata)
            self.assertIn(root / 'shared.yaml', metadata)
            self.assertEqual(profiles.substitutions_of(root / 'board.yaml')['TRANSPORT'], 'i2s')

    def test_tab5_takes_echo_cancellation_by_default(self):
        self.assertEqual(profiles.substitutions('checkout/tab5.yaml')['AUDIO_TRANSPORT'], 'aec')
        self.assertEqual(profiles.substitutions('checkout/tab5.yaml')['AUDIO_HALF_DUPLEX'], 'false')
        self.assertIn('es7210_extended', generate_entries.components('tab5'))
        self.assertIn('esp_aec', generate_entries.components('tab5'))
        default_files = profiles.chain(profiles.BOARDS['tab5'])
        self.assertIn(ROOT / 'packages/hardware/parts/es7210/aec.yaml', default_files)
        self.assertNotIn(ROOT / 'packages/hardware/parts/es7210/i2s.yaml', default_files)
        self.assertNotIn('esp_aec', generate_entries.components('cyd'))
        self.assertNotIn('es7210_extended', generate_entries.components('cyd'))

    def test_crowpanel7_has_conservative_audio_but_no_assistant_by_default(self):
        files = profiles.chain(profiles.BOARDS['crowpanel7'])
        self.assertIn(ROOT / 'packages/hardware/crowpanel7-audio.yaml', files)
        self.assertIn(ROOT / 'packages/features/audio.yaml', files)
        self.assertIn(ROOT / 'packages/features/audio-amplifier.yaml', files)
        for absent in ('audio-half-duplex.yaml', 'es7210/aec.yaml', 'esp_aec', 'sd-card.yaml', 'voice-assistant.yaml'):
            self.assertNotIn(absent, '\n'.join(str(path) for path in files))
        text = profiles.resolved('checkout/crowpanel7.yaml')
        for wanted in ('i2s_lrclk_pin: GPIO6', 'i2s_bclk_pin: GPIO5', 'i2s_lrclk_pin: GPIO19',
                       'i2s_din_pin: GPIO20', 'i2s_dout_pin: GPIO4', 'pdm: true', 'sample_rate: 16000'):
            self.assertIn(wanted, text)
        for command in ('uint8_t command = 248;', 'uint8_t command = 249;'):
            self.assertIn(command, text)
        self.assertNotIn('voice_assistant:', text)
        self.assertNotIn('micro_wake_word:', text)
        other = profiles.resolved('checkout/cyd.yaml')
        self.assertNotIn('i2s_audio:', other)
        self.assertNotIn('voice_assistant:', other)
        self.assertNotIn('micro_wake_word:', other)


if __name__ == '__main__':
    unittest.main()
