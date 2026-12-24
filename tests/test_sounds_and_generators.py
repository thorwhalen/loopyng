"""Tests of adding and saving sounds, and of what the generators generate."""

import json
from itertools import islice

import numpy as np
import pytest
import soundfile as sf

from loopyng.examples.tagged_intervals import five_channel_json_data
from loopyng.gen.diagnosis_sounds import mk_some_buzz_wf, wf_with_timed_bleeps
from loopyng.gen.signal_generators import gen_words
from loopyng.lite_sample_sounds import triangular_tone
from loopyng.sound import audio, audio_librosa

SOUND_CLASSES = pytest.mark.parametrize("Sound", [audio.Sound, audio_librosa.Sound])
WF = np.array([0, 1000, -2000, 3000], dtype="int16")


@SOUND_CLASSES
def test_adding_sounds_appends_them(Sound):
    both = Sound(WF, 8000) + Sound(WF[:2], 8000)
    assert both.sr == 8000
    assert both.wf.tolist() == [0, 1000, -2000, 3000, 0, 1000]


@SOUND_CLASSES
def test_adding_stereo_sounds_appends_them_in_time(Sound):
    stereo = np.stack([WF, -WF], axis=1)  # one column per channel
    both = Sound(stereo, 8000) + Sound(stereo[:2], 8000)
    assert both.wf.shape == (6, 2)


@SOUND_CLASSES
@pytest.mark.parametrize("subtype", ["PCM_16", "PCM_24", "FLOAT"])
def test_save_to_wav_with_a_subtype(Sound, subtype, tmp_path):
    filepath = str(tmp_path / "sound.wav")
    Sound(WF / 2**15, 8000).save_to_wav(filepath, subtype=subtype)
    assert sf.info(filepath).subtype == subtype
    wf, sr = sf.read(filepath)
    assert sr == 8000
    np.testing.assert_allclose(wf, WF / 2**15)


def test_save_to_wav_default_subtype(tmp_path):
    filepath = str(tmp_path / "sound.wav")
    audio.Sound(WF, 8000).save_to_wav(filepath)
    assert sf.info(filepath).subtype == "FLOAT"
    np.testing.assert_allclose(sf.read(filepath)[0], WF / 2**15)
    audio.Sound().save_to_wav(filepath)
    assert sf.info(filepath).subtype == "FLOAT"


@SOUND_CLASSES
def test_save_to_wav_under_a_random_number(Sound, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Sound(WF / 2**15, 8000).save_to_wav(1000)
    (saved,) = tmp_path.iterdir()
    assert len(saved.name) == len("sound_save_123.wav")
    assert 0 <= int(saved.stem[len("sound_save_") :]) < 1000


def test_the_default_bleep_is_a_buzz_at_the_sample_rate():
    wf = wf_with_timed_bleeps(n_samples=1000, bleep_loc=500, bleep_spec=200, sr=8000)
    expected = mk_some_buzz_wf(sr=8000)[:200]
    assert len(set(expected)) > 10
    np.testing.assert_array_equal(wf[:200], expected)
    np.testing.assert_array_equal(wf[500:700], expected)
    assert not wf[200:500].any()


def _n_annotations(json_str):
    (annots,) = [c for c in json.loads(json_str)["data"] if c["channel"] == "annot"]
    return len(annots["data"])


def test_all_intervals_by_default():
    # 2 tags, items_per_tag intervals each
    assert _n_annotations(five_channel_json_data(items_per_tag=3)) == 6
    assert _n_annotations(five_channel_json_data(0.5, items_per_tag=3)) == 3
    assert _n_annotations(five_channel_json_data(1, items_per_tag=3)) == 1


@pytest.mark.parametrize("freq, period", [(441, 100), (100, 441), (4410, 10)])
def test_triangular_tone_has_the_asked_frequency(freq, period):
    wf = triangular_tone(4 * period, freq=freq).astype(int)
    np.testing.assert_array_equal(wf[:-period], wf[period:])
    one = wf[: period + 1]
    top = period // 2
    assert one[0] == one[-1] == wf.min() == -30000
    assert wf.max() == one[top] and one[top] > 29800
    assert (np.diff(one[: top + 1]) > 0).all()  # rises
    assert (np.diff(one[top + 1 :]) < 0).all()  # and falls


def test_triangular_tone_stays_in_the_int16_range():
    assert triangular_tone(200, freq=441, max_amplitude=2**15).max() == 2**15 - 1


def test_the_words_have_different_lengths():
    np.random.seed(0)
    lengths = [len(word) for word in islice(gen_words(100, spread_pct=0.1), 50)]
    assert len(set(lengths)) > 10
    assert 95 < np.mean(lengths) < 105


def test_disp_wf_draws_the_spectrogram_at_the_sample_rate():
    matplotlib = pytest.importorskip("matplotlib")
    pytest.importorskip("IPython")
    matplotlib.use("Agg", force=True)
    import matplotlib.pyplot as plt

    from loopyng.utils.plotting import disp_wf

    sr = 8000
    disp_wf(np.sin(2 * np.pi * 440 * np.arange(sr) / sr), sr=sr)
    assert plt.gca().get_ylim() == (0, sr / 2)
    assert 0.9 < plt.gca().get_xlim()[1] <= 1  # seconds
    plt.close("all")


def test_disp_wf_gives_a_custom_function_the_waveform_and_the_rate():
    pytest.importorskip("IPython")
    from loopyng.utils.plotting import disp_wf

    calls = []
    disp_wf(WF, sr=8000, wf_plot_func=lambda *args: calls.append(args))
    ((wf, sr),) = calls
    assert wf is WF and sr == 8000
