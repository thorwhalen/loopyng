> built 2026-12-24 05:18 UTC from 2be0e34 (main) · loopyng 0.2.6. Details: build_info.json

# index.html.md

# loopyng

Generate synthetic signals for ML pipelines

To install:	`pip install loopyng`

## Installation and extras

`pip install loopyng` gives you the signal-generation core – every waveform
generator, the tagged-waveform streams, and `Sound` – on top of numpy, scipy
and soundfile only.

The visualization, notebook-playback and tabular features live behind extras:

| Install                           | Adds                       | Needed for                                                |
|-----------------------------------|----------------------------|-----------------------------------------------------------|
| `pip install loopyng`             | –                          | all waveform generation                                   |
| `pip install "loopyng[viz]"`      | matplotlib >= 3.6          | `plot_wf`, `disp_wf`, `specshow`                          |
| `pip install "loopyng[notebook]"` | IPython, matplotlib >= 3.6 | the in-notebook `Audio` playback widget                   |
| `pip install "loopyng[data]"`     | pandas, scikit-learn       | `session_to_df`, `voices_df`, `examples.annotated_sounds` |
| `pip install "loopyng[full]"`     | all of the above           | everything                                                |
> **Changed in 0.2.0.** IPython, matplotlib, pandas and scikit-learn used to be
> hard requirements, so a bare `pip install loopyng` pulled the whole plotting
> and data-science stack in for a library whose core is numpy arrays. They are
> now extras. If you use the plotting or notebook features, install
> `loopyng[viz]`, `loopyng[notebook]` or `loopyng[full]` instead. Nothing fails
> silently – calling a function that needs a missing extra raises an
> `ImportError` telling you exactly which one to install.

# functionality

This notebook gathers various examples of the functionality of `loopyng`:

- Synthetic datasets
  - sound-like datasets
  - diagnosis datasets
  - signal generation
- Plotting and visualization
  - plot
  - display
  - melspectrograms
- Infinite waveform from spectrums
- Various sample sounds
- Voiced time

```python
from loopyng import (
    mk_sine_wf,
    freq_based_stationary_wf,
    BinarySound,
    WfGen,
    TimeSound,
    mk_some_buzz_wf,
    wf_with_timed_bleeps,
    Sound,
    plot_wf,
    disp_wf,
    InfiniteWaveform,
    Voicer,
    tell_time_continuously,
    random_samples,
    pure_tone,
    triangular_tone,
    square_tone,
    AnnotatedWaveform,
    gen_words,
    categorical_gen,
    bernoulli_gen,
    create_session,
    session_to_df,
)
import matplotlib.pyplot as plt
from numpy.random import randint
import numpy as np
```

## Synthetic datasets

There are several different forms of synthetic data that `loopyng` can produce to be used in machine learning pipelines, with the first being sound-like datasets generally in the form of sine waves

### Sound-like datasets

`mk_sine_wf` provides an easy way to generate a simple waveform for synthetic testing purposes

```python
DFLT_N_SAMPLES = 21 * 2048
DFLT_SR = 44100
wf = mk_sine_wf(freq=5, n_samples=DFLT_N_SAMPLES, sr=DFLT_SR, phase=0, gain=1)
plt.plot(wf)
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_6_0.png)

```python
wf = mk_sine_wf(freq=20, n_samples=DFLT_N_SAMPLES, sr=DFLT_SR, phase=0.25, gain=3)
plt.plot(wf)
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_7_0.png)

`freq_based_stationary_wf` provides the ability to generate a more complex waveform by mixing sine waves of different frequencies with potentially different weights

```python
wf_mix = freq_based_stationary_wf(
    freqs=(2, 4, 6, 8), weights=None, n_samples=DFLT_N_SAMPLES, sr=DFLT_SR
)
plt.plot(wf_mix)
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_9_0.png)

```python
wf_mix = freq_based_stationary_wf(
    freqs=(2, 4, 6, 8), weights=(3, 3, 1, 1), n_samples=DFLT_N_SAMPLES, sr=DFLT_SR
)
plt.plot(wf_mix)
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_10_0.png)

`WfGen` is a class that allows for the generation of sinusoidal waveforms, the generation of lookup tables to be used in generating waveforms, and frequency weighted mixed waveforms

```python
wfgen = WfGen(sr=44100, buf_size_frm=2048, amplitude=0.5)
lookup = np.array(wfgen.mk_lookup_table(freq=880))
wf = wfgen.mk_sine_wf(n_frm=100, freq=880)
```

```python
np.array(lookup).T
```

```none
array([ 0.        ,  0.06252526,  0.12406892,  0.1836648 ,  0.24037727,
        0.293316  ,  0.34164989,  0.38462013,  0.42155213,  0.45186607,
        0.47508605,  0.49084754,  0.49890309,  0.49912624,  0.49151348,
        0.47618432,  0.45337943,  0.42345682,  0.38688626,  0.34424188,
        0.29619315,  0.24349441,  0.186973  ,  0.12751624,  0.06605758,
        0.00356187, -0.05898977, -0.12061531, -0.18034728, -0.23724793,
       -0.29042397, -0.33904057, -0.38233448, -0.41962604, -0.45032977,
       -0.47396367, -0.4901567 , -0.49865463, -0.49932406, -0.49215447,
       -0.47725843, -0.45486979, -0.42534003, -0.38913276, -0.34681639,
       -0.29905527, -0.2465992 , -0.19027171, -0.13095709, -0.06958655])
```

```python
plt.plot(wf)
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_14_0.png)

```python
wf_weight = wfgen.mk_wf_from_freq_weight_array(
    n_frm=10000, freq_weight_array=(10, 1, 6)
)
plt.plot(wf_weight)
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_15_0.png)

### Diagnosis datasets

`loopyng` can also produce diagnosis datasets to be applied to machine learning pipelines

`BinarySound` is a class that generates binary waveforms

```python
bs = BinarySound(nbits=50, redundancy=142, repetition=3, header_size_words=1)
utc = randint(0, 2, 50)
wf = bs.mk_phrase(utc)
plt.plot(wf[:200])
all(bs.decode(wf) == utc)
```

```none
True
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_18_1.png)

`BinarySound` can also be instantiated using audio parameters using the `for_audio_params` class method

```python
bs = BinarySound.for_audio_params(
    nbits=50, freq=6000, chk_size_frm=43008, sr=44100, header_size_words=1
)
wf = bs.mk_phrase(utc)
plt.plot(wf[:200])
all(bs.decode(wf) == utc)
```

```none
True
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_20_1.png)

utc phrases can be generated using `mk_utc_phrases` when `BinarySound` is instantiated with audio parameters

```python
plt.plot(bs.mk_utc_phrases()[:200])
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_22_0.png)

`TimeSound` is a class that generates timestamped waveform data

```python
time = TimeSound(sr=44100, buf_size_frm=2048, amplitude=0.5, n_ums_bits=30)
wf = time.timestamped_wf()
plt.plot(wf[2000:2300])
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_24_0.png)

`mk_some_buzz_wf` and `wf_with_timed_bleeps` are two more options to generate synthetic data of diagnosis sounds

```python
wf = mk_some_buzz_wf(sr=DFLT_SR)
plt.plot(wf[:500])
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_26_0.png)

```python
wf = wf_with_timed_bleeps(
    n_samples=DFLT_SR * 2, bleep_loc=400, bleep_spec=100, sr=DFLT_SR
)
plt.plot(wf[:150])
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_27_0.png)

### Signal generation

`loopyng` can create signals generated by sequences of symbols, perturbed by outliers injected at given points

```python
symb_res = categorical_gen(gen_words)
out_res = bernoulli_gen(p_out=0.01)
df = session_to_df(
    create_session(symb_res, out_res, alphabet=list("abcde"), session_length=500)
)
df.plot(subplots=True, figsize=(20, 7))
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_30_0.png)

## Plotting and visualization

`loopyng` also provides several options for plotting and visualization for the synthetic datasets it generates

```python
wfgen = WfGen()
wf = list()
for i in range(1, 1000, 20):
    wf.extend(list(wfgen.mk_sine_wf(n_frm=2048, freq=i)))
wf = np.array(wf)
sr = 44100
```

### Plot waveform

```python
plot_wf(wf[:20000], sr)
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_34_0.png)

### Display waveform

```python
disp_wf(wf, sr)
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_36_0.png)

### Melspectrograms with `Sound`

```python
snd = Sound(wf=wf, sr=sr)
```

```python
snd.plot_wf(wf=wf[:20000], sr=sr)
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_39_0.png)

```python
snd.melspectrogram(plot_it=False)
```

```none
array([[-63.34856485, -45.14910401, -36.14726097, ..., -80.        ,
        -73.35788085, -60.58728436],
       [-67.99632241, -74.80503122, -80.        , ..., -80.        ,
        -72.1600597 , -60.16803079],
       [-80.        , -80.        , -80.        , ..., -80.        ,
        -72.90050429, -60.90871386],
       ...,
       [-80.        , -80.        , -80.        , ..., -80.        ,
        -80.        , -80.        ],
       [-80.        , -80.        , -80.        , ..., -80.        ,
        -80.        , -80.        ],
       [-80.        , -80.        , -80.        , ..., -80.        ,
        -80.        , -80.        ]])
```

```python
snd.display()
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_41_0.png)

## Infinite waveform from spectrum

`loopyng` also provides the functionality to create an infinite waveform based on a given spectrum, and a noise amplifier if desired

```python
iwf = InfiniteWaveform(wf)
```

```python
wf = list(iwf.query(0, 500000))
```

```python
disp_wf(wf)
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_45_0.png)

```python
Sound(wf=wf).display()
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_46_0.png)

## Sample sounds

`loopyng` also provides several functions to generate sample sounds shown below

### Random sample

```python
wf = random_samples(chk_size_frm=21 * 2048, max_amplitude=30000)
disp_wf(wf=wf, sr=sr)
Sound(wf=wf).display()
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_49_0.png)

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_49_1.png)

### Pure tone sample

```python
wf = pure_tone(chk_size_frm=21 * 2048, freq=440, sr=44100, max_amplitude=30000)
disp_wf(wf=wf, sr=sr)
Sound(wf=wf).display()
```

```none
.../site-packages/matplotlib/axes/_axes.py:7723: RuntimeWarning: divide by zero encountered in log10
  Z = 10. * np.log10(spec)
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_51_1.png)

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_51_2.png)

### Triangular tone sample

```python
wf = triangular_tone(chk_size_frm=21 * 2048, freq=440, sr=44100, max_amplitude=30000)
disp_wf(wf=wf, sr=sr)
Sound(wf=wf).display()
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_53_0.png)

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_53_1.png)

### Square tone sample

```python
wf = square_tone(chk_size_frm=21 * 2048, freq=440, sr=44100, max_amplitude=30000)
disp_wf(wf=wf, sr=sr)
Sound(wf=wf).display()
```

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_55_0.png)

![png](https://github.com/thorwhalen/loopyng/raw/main/notebooks/loopyng_demo_files/loopyng_demo_55_1.png)

### Annotated Waveform

```python
awf = AnnotatedWaveform(chk_size_frm=21 * 2048, freq=440, sr=44100, max_amplitude=30000)
gen = awf.chk_and_tag_gen()
list(gen)
```

```none
[(array([-14025,  11555,  22270, ...,  10243, -18225,   3874], dtype=int16),
  'random'),
 (array([    0,  1902,  3797, ...,  9361, 11149, 12893], dtype=int16),
  'pure_tone'),
 (array([-30000, -28800, -27600, ..., -24000, -22800, -21600], dtype=int16),
  'triangular_tone'),
 (array([30000, 30000, 30000, ..., 30000, 30000, 30000], dtype=int16),
  'square_tone')]
```

```python
awf.get_wf_and_annots()
```

```none
(array([  5183,  10421, -21645, ...,  30000,  30000,  30000], dtype=int16),
 {'random': [(0, 43008)],
  'pure_tone': [(43008, 86016)],
  'triangular_tone': [(86016, 129024)],
  'square_tone': [(129024, 172032)]})
```

## Voiced time

Finally `loopyng` provides a function that will tell the time continuously with parameters for the frequency, speed, voice, volume, and time format

```python
tell_time_continuously(every_secs=5, verbose=True)
```

```none
15 45 11
15 45 16
15 45 21
15 45 26
KeyboardInterrupt!!!
```


# api.html.md

# API reference

| [`loopyng`](_autosummary/loopyng.html.md#module-loopyng)   | Tools to create audio   |
|---------------------------------------------------------------------------|-------------------------|


# _autosummary/loopyng.html.md

# loopyng

Tools to create audio

### Modules

| [`gen`](_autosummary/loopyng.gen.html.md#module-loopyng.gen)                               | Generate Audio                                             |
|-------------------------------------------------------------------------------------------------------|------------------------------------------------------------|
| [`lite_sample_sounds`](_autosummary/loopyng.lite_sample_sounds.html.md#module-loopyng.lite_sample_sounds) | Generate simple waveforms for audio synthesis and testing. |
| [`sound`](_autosummary/loopyng.sound.html.md#module-loopyng.sound)                           | Sound utils                                                |
| [`util`](_autosummary/loopyng.util.html.md#module-loopyng.util)                             | A few general utils                                        |
| [`utils`](_autosummary/loopyng.utils.html.md#module-loopyng.utils)                           | General utils                                              |


# _autosummary/loopyng.gen.html.md

# loopyng.gen

Generate Audio

### Modules

| [`diagnosis_sounds`](_autosummary/loopyng.gen.diagnosis_sounds.html.md#module-loopyng.gen.diagnosis_sounds)   | Tools for generating diagnostic audio signals.                                                        |
|---------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------|
| [`signal_generators`](_autosummary/loopyng.gen.signal_generators.html.md#module-loopyng.gen.signal_generators) | Generating Signals                                                                                    |
| [`simple`](_autosummary/loopyng.gen.simple.html.md#module-loopyng.gen.simple)                       | Waveforms generated only with builtins (no numpy etc.) Meant to be copy/pasted where needed in tests. |
| [`sine_mix`](_autosummary/loopyng.gen.sine_mix.html.md#module-loopyng.gen.sine_mix)                   | Utilities for creating and mixing sine wave signals.                                                  |
| [`util`](_autosummary/loopyng.gen.util.html.md#module-loopyng.gen.util)                           | util, constants, defaults                                                                             |
| [`voiced_time`](_autosummary/loopyng.gen.voiced_time.html.md#module-loopyng.gen.voiced_time)             | Voice-based time announcement utilities.                                                              |


# _autosummary/loopyng.gen.diagnosis_sounds.html.md

# loopyng.gen.diagnosis_sounds

Tools for generating diagnostic audio signals.

Provides classes and functions to create special sound patterns useful for
testing and diagnosing audio processing pipelines and equipment.

### Functions

| [`mk_some_buzz_wf`](_autosummary/loopyng.gen.diagnosis_sounds.html.md#loopyng.gen.diagnosis_sounds.mk_some_buzz_wf)([freq, n_samples, sr])            | Produce a sawtooth waveform with given frequency and n_samples.                                                                                          |
|----------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------|
| `mk_sounds_with_timed_bleeps`([n_samples, ...])                                                    |                                                                                                                                                          |
| [`right_triangles`](_autosummary/loopyng.gen.diagnosis_sounds.html.md#loopyng.gen.diagnosis_sounds.right_triangles)([samples_per_period, n_samples])  | Simplified sawtooth waveform.                                                                                                                            |
| `slow_mask`(arr, msk)                                                                              |                                                                                                                                                          |
| [`ums_to_01_array`](_autosummary/loopyng.gen.diagnosis_sounds.html.md#loopyng.gen.diagnosis_sounds.ums_to_01_array)(ums, n_ums_bits)                  | Converts ums to an array with length n_ums_bits equivalent to a binary representation of ums assert all(ums_to_01_array(100,1) == [1, 1, 0, 0, 1, 0, 0]) |
| [`utcnow_ms`](_autosummary/loopyng.gen.diagnosis_sounds.html.md#loopyng.gen.diagnosis_sounds.utcnow_ms)()                                       | Returns the current time in UTC in milliseconds                                                                                                          |
| [`wf_with_timed_bleeps`](_autosummary/loopyng.gen.diagnosis_sounds.html.md#loopyng.gen.diagnosis_sounds.wf_with_timed_bleeps)([n_samples, bleep_loc, ...]) | Not sure this works as expected.                                                                                                                         |
| [`window`](_autosummary/loopyng.gen.diagnosis_sounds.html.md#loopyng.gen.diagnosis_sounds.window)(seq[, n])                                  | Returns a sliding window (of width n) over data from the iterable s -> (s0,s1,...s[n-1]), (s1,s2,...,sn), ...                                            |
| `zero_crossing_gaps`(wf)                                                                           |                                                                                                                                                          |

### Classes

| `BinarySound`(redundancy, repetition[, nbits, ...])                                            |    |
|------------------------------------------------------------------------------------------------|----|
| [`TimeSound`](_autosummary/loopyng.gen.diagnosis_sounds.html.md#loopyng.gen.diagnosis_sounds.TimeSound)([sr, buf_size_frm, amplitude, ...]) |    |
| [`WfGen`](_autosummary/loopyng.gen.diagnosis_sounds.html.md#loopyng.gen.diagnosis_sounds.WfGen)([sr, buf_size_frm, amplitude])          |    |

### *class* loopyng.gen.diagnosis_sounds.TimeSound(sr=44100, buf_size_frm=2048, amplitude=0.5, n_ums_bits=30)

Bases: [`WfGen`](_autosummary/loopyng.gen.diagnosis_sounds.html.md#loopyng.gen.diagnosis_sounds.WfGen)

### *class* loopyng.gen.diagnosis_sounds.WfGen(sr=44100, buf_size_frm=2048, amplitude=0.5)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

```pycon
>>> wfgen = WfGen(sr=44100, buf_size_frm=2048, amplitude=0.5)
>>> lookup = wfgen.mk_lookup_table(freq=4400)
>>> assert len(lookup) == 10
>>> wfgen.mk_sine_wf(n_frm=5, freq=4400)
array([0.        , 0.293316  , 0.47508605, 0.47618432, 0.29619315])
```

### loopyng.gen.diagnosis_sounds.mk_some_buzz_wf(freq=440, n_samples=43008, sr=44100)

Produce a sawtooth waveform with given frequency and n_samples.
The sample rate `sr` serves to interpret the `freq` specification in the number
of samples unit.

#### SEE ALSO
right_triangles

### loopyng.gen.diagnosis_sounds.right_triangles(samples_per_period=3, n_samples=7)

Simplified sawtooth waveform.

```pycon
>>> import numpy as np
>>> assert np.all(
... right_triangles(samples_per_period=3, n_samples=7)
... == np.array(
...     [-32767, -10922,  10922, -32767, -10922,  10922, -32767],
...     dtype=int16
... ))
```

### loopyng.gen.diagnosis_sounds.ums_to_01_array(ums, n_ums_bits)

Converts ums to an array with length n_ums_bits equivalent to a binary representation of ums
assert all(ums_to_01_array(100,1) == [1, 1, 0, 0, 1, 0, 0])

### loopyng.gen.diagnosis_sounds.utcnow_ms()

Returns the current time in UTC in milliseconds

### loopyng.gen.diagnosis_sounds.wf_with_timed_bleeps(n_samples=88200, bleep_loc=400, bleep_spec=100, sr=44100)

Not sure this works as expected. Docs needed.

### loopyng.gen.diagnosis_sounds.window(seq, n=2)

Returns a sliding window (of width n) over data from the iterable
s -> (s0,s1,…s[n-1]), (s1,s2,…,sn), …


# _autosummary/loopyng.gen.signal_generators.html.md

# loopyng.gen.signal_generators

Generating Signals

### Functions

| [`alphabet_to_bins`](_autosummary/loopyng.gen.signal_generators.html.md#loopyng.gen.signal_generators.alphabet_to_bins)([alphabet])                     | Returns a dictionary matching each word in alphabet to bins of size 10.0 ranging from 0 to 10 \* len(alphabet)                                                                                            |
|---------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| [`bernoulli`](_autosummary/loopyng.gen.signal_generators.html.md#loopyng.gen.signal_generators.bernoulli)([p_out])                               | Returns a random sample of a bernoulli distribution with probability p_out                                                                                                                                |
| [`bernoulli_gen`](_autosummary/loopyng.gen.signal_generators.html.md#loopyng.gen.signal_generators.bernoulli_gen)([p_out])                           | Returns a generator that returns random samples of a bernoulli distribution with probability p_out                                                                                                        |
| [`call_repeatedly`](_autosummary/loopyng.gen.signal_generators.html.md#loopyng.gen.signal_generators.call_repeatedly)(func, \*args, \*\*kwargs)        | Returns a generator that calls func repeatedly with the given args and kwargs                                                                                                                             |
| `categorical_gen`(gen_it)                                                                         |                                                                                                                                                                                                           |
| `create_session`(symbol_gen, outlier_gen, alphabet)                                               |                                                                                                                                                                                                           |
| [`gen_words`](_autosummary/loopyng.gen.signal_generators.html.md#loopyng.gen.signal_generators.gen_words)([N, alphabet, spread_pct, proba_dist]) | Returns a generator of lists, with each consisting of n repetitions of a random word for alphabet, with n being drawn, for each list, from a normal distribution with mean N and variance N \* spread_pct |
| [`inlier_outlier`](_autosummary/loopyng.gen.signal_generators.html.md#loopyng.gen.signal_generators.inlier_outlier)(segment, interval_size, ...)      |                                                                                                                                                                                                           |
| [`normal_dist`](_autosummary/loopyng.gen.signal_generators.html.md#loopyng.gen.signal_generators.normal_dist)(mu, sigma)                           | Returns a random sample from a normal distribution with mean mu and variance sigma                                                                                                                        |
| `session_to_df`(session)                                                                          |                                                                                                                                                                                                           |
| `signal`(symbol_gen, outlier_gen, alphabet)                                                       |                                                                                                                                                                                                           |
| [`string_to_num`](_autosummary/loopyng.gen.signal_generators.html.md#loopyng.gen.signal_generators.string_to_num)(word)                              | Converts a string to a list of numbers corresponding to the alphabetical order of the characters in the string                                                                                            |

### loopyng.gen.signal_generators.alphabet_to_bins(alphabet='abcde')

Returns a dictionary matching each word in alphabet to bins of size 10.0 ranging from 0 to 10 \* len(alphabet)

```pycon
>>> assert alphabet_to_bins() == {
...     'a': (0.0, 10.0), 'b': (10.0, 20.0), 'c': (20.0, 30.0),
...     'd': (30.0, 40.0), 'e': (40.0, 50.0)
... }
```

### loopyng.gen.signal_generators.bernoulli(p_out=0.1)

Returns a random sample of a bernoulli distribution with probability p_out

```pycon
>>> assert bernoulli(0) == 0
>>> assert bernoulli(1) == 1
```

### loopyng.gen.signal_generators.bernoulli_gen(p_out=0.5)

Returns a generator that returns random samples of a bernoulli distribution with probability p_out

### loopyng.gen.signal_generators.call_repeatedly(func, \*args, \*\*kwargs)

Returns a generator that calls func repeatedly with the given args and kwargs

```pycon
>>> gen = call_repeatedly(alphabet_to_bins)
>>> assert next(gen) == {'a': (0.0, 10.0), 'b': (10.0, 20.0), 'c': (20.0, 30.0), 'd': (30.0, 40.0), 'e': (40.0, 50.0)}
>>> assert next(gen) == {
...     'a': (0.0, 10.0), 'b': (10.0, 20.0), 'c': (20.0, 30.0),
...     'd': (30.0, 40.0), 'e': (40.0, 50.0)
... }
```

### loopyng.gen.signal_generators.gen_words(N=30, alphabet='abcde', spread_pct=0.01, proba_dist='normal')

Returns a generator of lists, with each consisting of n repetitions of a random word for alphabet, with n being
drawn, for each list, from a normal distribution with mean N and variance N \* spread_pct

```pycon
>>> gen = gen_words(N=3, alphabet=('foo',), spread_pct=0)
>>> assert next(gen) == ['foo', 'foo', 'foo']
```

### loopyng.gen.signal_generators.inlier_outlier(segment, interval_size, outlier_status)

```pycon
>>> assert inlier_outlier([0,1], 10, 0) < 1
>>> low = np.random.randint(5, 10)
>>> high = np.random.randint(low, 20)
>>> assert inlier_outlier([low, high], low*high, 1) < low + low*high
```

### loopyng.gen.signal_generators.normal_dist(mu, sigma)

Returns a random sample from a normal distribution with mean mu and variance sigma

### loopyng.gen.signal_generators.string_to_num(word)

Converts a string to a list of numbers corresponding to the alphabetical order of the characters in the string

```pycon
>>> assert string_to_num('abc') == [0, 1, 2]
>>> assert string_to_num('generator') == [2, 1, 3, 1, 5, 0, 6, 4, 5]
```


# _autosummary/loopyng.gen.simple.html.md

# loopyng.gen.simple

Waveforms generated only with builtins (no numpy etc.)
Meant to be copy/pasted where needed in tests.

### Functions

| [`inverted_tiles`](_autosummary/loopyng.gen.simple.html.md#loopyng.gen.simple.inverted_tiles)([motif, cap])               | Infinite generator of chunks taken by transforming the input motif.   |
|---------------------------------------------------------------------------------------------|-----------------------------------------------------------------------|
| [`inverted_tiles_wf`](_autosummary/loopyng.gen.simple.html.md#loopyng.gen.simple.inverted_tiles_wf)([motif, cap, wf_length]) | Get a (possibly infinite) waveform through inverted_tiles chunks      |

### loopyng.gen.simple.inverted_tiles(motif=(1, 2, 3, 4, 5), cap=20000)

Infinite generator of chunks taken by transforming the input motif.
The iterative transformation is constituted of a translation by the length of the
motif and an inversion of the sign.

* **Parameters:**
  * **motif** – The iterable to use as the (incremented and inverted) pattern to
    make waveforms out of.
  * **cap** – The maximum absolute value to include in a waveform.
    Also determines when we resset the chk to be the motif.

```pycon
>>> g = inverted_tiles()
>>> next(g), next(g), next(g)
([1, 2, 3, 4, 5], [-6, -7, -8, -9, -10], [11, 12, 13, 14, 15])
>>> g = inverted_tiles(motif=(1, 2, 3), cap=10)
>>> [*next(g), *next(g), *next(g), *next(g)]
[1, 2, 3, -4, -5, -6, 7, 8, 9, -10, -11, -12]
```

### loopyng.gen.simple.inverted_tiles_wf(motif=(1, 2, 3, 4, 5), cap=20000, wf_length=43008)

Get a (possibly infinite) waveform through inverted_tiles chunks

These waveforms are originally meant to be used with [1,…,n] motifs and used for
diagnosis. Indeed, the samples alternate sign (so waveform can be made audible),
but checking for the absolute value of the samples, you should see incrementing
integers.

* **Parameters:**
  * **motif** – The iterable to use as the (incremented and inverted) pattern to
    make waveforms out of.
  * **cap** – The maximum absolute value to include in a waveform.
    Also determines when we resset the chk to be the motif.
  * **wf_length** – Length of the desired waveform, or None for an infinite iterable

```pycon
>>> wf = inverted_tiles_wf()
>>> len(wf)
43008
>>> wf[:15]
[1, 2, 3, 4, 5, -6, -7, -8, -9, -10, 11, 12, 13, 14, 15]
>>> inverted_tiles_wf(motif=(1, 2, 3), cap=10, wf_length=15)
[1, 2, 3, -4, -5, -6, 7, 8, 9, -10, -11, -12, 1, 2, 3]
```


# _autosummary/loopyng.gen.sine_mix.html.md

# loopyng.gen.sine_mix

Utilities for creating and mixing sine wave signals.

Provides functions to generate and combine sine waves with different frequencies,
phases, and amplitudes to create complex waveforms.

### Functions

| `asis`(x)                                                                                        |                                                                                                    |
|--------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------|
| `dflt_sprout_to_wf_params`(annot)                                                                |                                                                                                    |
| [`dflt_wf_params_to_wf`](_autosummary/loopyng.gen.sine_mix.html.md#loopyng.gen.sine_mix.dflt_wf_params_to_wf)(weights[, freqs, ...])     | A default for wf_params_to_wf                                                                      |
| [`freq_based_stationary_wf`](_autosummary/loopyng.gen.sine_mix.html.md#loopyng.gen.sine_mix.freq_based_stationary_wf)([freqs, weights, ...]) | Makes a stationary waveform by mixing a number of freqs together, possibly with different weights. |
| [`mk_sine_wf`](_autosummary/loopyng.gen.sine_mix.html.md#loopyng.gen.sine_mix.mk_sine_wf)([freq, n_samples, sr, phase, gain])  | Make a sine waveform                                                                               |

### Classes

| [`MinMaxRand`](_autosummary/loopyng.gen.sine_mix.html.md#loopyng.gen.sine_mix.MinMaxRand)([min, max, rand_func])        | Like a partial, but meant for bounded rand functions.   |
|-------------------------------------------------------------------------------------------|---------------------------------------------------------|
| [`MinMaxRandDict`](_autosummary/loopyng.gen.sine_mix.html.md#loopyng.gen.sine_mix.MinMaxRandDict)([iid_seed_gen])           |                                                         |
| [`NumAnnotsAndWaveformChunks`](_autosummary/loopyng.gen.sine_mix.html.md#loopyng.gen.sine_mix.NumAnnotsAndWaveformChunks)([seeds, ...]) |                                                         |

### *class* loopyng.gen.sine_mix.MinMaxRand(min=0, max=1, rand_func=<bound method Random.uniform of <random.Random object>>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Like a partial, but meant for bounded rand functions.
Could have just done:

```text
r = partial(random.uniform, min, max)
r()
```

But we need to be able to have access to r.min and r.max

#### rand_func(a, b)

Get a random number in the range [a, b) or [a, b] depending on rounding.

The mean (expected value) and variance of the random variable are:

> E[X] = (a + b) / 2
> Var[X] = (b - a) \*\* 2 / 12

### *class* loopyng.gen.sine_mix.MinMaxRandDict(iid_seed_gen=(('rpm', MinMaxRand(min=100, max=1000, rand_func=<bound method Random.uniform of <random.Random object>>)), ('temperature', MinMaxRand(min=10, max=25, rand_func=<bound method Random.uniform of <random.Random object>>)), ('pressure', MinMaxRand(min=50, max=500, rand_func=<bound method Random.uniform of <random.Random object>>))))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

```pycon
>>> from loopyng.gen.sine_mix import MinMaxRandDict, MinMaxRand
>>>
>>> rand_gen = MinMaxRandDict((
...     ('rpm', MinMaxRand(100, 1000)),
...     ('temperature', MinMaxRand(10, 25)),
...     ('pressure', MinMaxRand(50, 500)),
... ))
>>> t = list(rand_gen.read(4))
>>> assert len(t) == 4
>>> assert list(t[0]) == ['rpm', 'temperature', 'pressure']
>>> t
[{'rpm': 577.8533852127333,
  'temperature': 18.306495707512724,
  'pressure': 357.72481026748113},
 {'rpm': 457.0605450014562,
  'temperature': 23.94969543436332,
  'pressure': 483.1119334545017},
 {'rpm': 489.8445225473431,
  'temperature': 17.176275589569695,
  'pressure': 415.8337855923849},
 {'rpm': 120.84000962564362,
  'temperature': 21.153044572476936,
  'pressure': 449.5124385844328}]
```

### *class* loopyng.gen.sine_mix.NumAnnotsAndWaveformChunks(seeds=(('rpm', MinMaxRand(min=100, max=1000, rand_func=<bound method Random.uniform of <random.Random object>>)), ('temperature', MinMaxRand(min=10, max=25, rand_func=<bound method Random.uniform of <random.Random object>>)), ('pressure', MinMaxRand(min=50, max=500, rand_func=<bound method Random.uniform of <random.Random object>>))), seed_to_sprout_gen=<class 'loopyng.gen.sine_mix.MinMaxRandDict'>, sprout_to_annot=<function asis>, sprout_to_wf_params=<function dflt_sprout_to_wf_params>, wf_params_to_wf=<function dflt_wf_params_to_wf>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

#### seed_to_sprout_gen

alias of [`MinMaxRandDict`](_autosummary/loopyng.gen.sine_mix.html.md#loopyng.gen.sine_mix.MinMaxRandDict)

#### wf_params_to_wf(freqs=None, n_samples=43008, sr=44100)

A default for wf_params_to_wf

* **Parameters:**
  * **weights** – The weights these frequencies should have (all weights will be normalized
  * **freqs** – List(-like) of frequencies (in Hz)
  * **n_samples** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – The number of samples of waveform you want
  * **sr** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Sample rate
* **Returns:**
  Waveform. A numpy array of samples of the specified sine wave

```pycon
>>> n_samples = random.randint(2,5)
>>> wf = dflt_wf_params_to_wf(weights = [1,2,3,4], n_samples=100)
>>> len(wf)
100
>>> wf
array([ 0.        ,  0.08534908,  0.16988139,  ..., -0.22847099, -0.22552675])
```

### loopyng.gen.sine_mix.dflt_wf_params_to_wf(weights, freqs=None, n_samples=43008, sr=44100)

A default for wf_params_to_wf

* **Parameters:**
  * **weights** – The weights these frequencies should have (all weights will be normalized
  * **freqs** – List(-like) of frequencies (in Hz)
  * **n_samples** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – The number of samples of waveform you want
  * **sr** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Sample rate
* **Returns:**
  Waveform. A numpy array of samples of the specified sine wave

```pycon
>>> n_samples = random.randint(2,5)
>>> wf = dflt_wf_params_to_wf(weights = [1,2,3,4], n_samples=100)
>>> len(wf)
100
>>> wf
array([ 0.        ,  0.08534908,  0.16988139,  ..., -0.22847099, -0.22552675])
```

### loopyng.gen.sine_mix.freq_based_stationary_wf(freqs=(200, 400, 600, 800), weights=None, n_samples=43008, sr=44100)

Makes a stationary waveform by mixing a number of freqs together,
possibly with different weights.

* **Parameters:**
  * **freqs** – List(-like) of frequencies (in Hz)
  * **weights** – The weights these frequencies should have (all weights will be normalized
  * **n_samples** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – The number of samples of waveform you want
  * **sr** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Sample rate
* **Return type:**
  `ndarray`
* **Returns:**
  Waveform. A numpy array of samples of the specified sine wave

```pycon
>>> n_samples = random.randint(2,5)
>>> wf = freq_based_stationary_wf(n_samples=n_samples)
>>> assert len(wf) == n_samples
>>> wf = freq_based_stationary_wf(n_samples = 3, weights = [1,2,3,4])
>>> import numpy as np
>>> assert np.allclose(wf, [0.        , 0.08534908, 0.16988139], rtol=1e-3)
```

### loopyng.gen.sine_mix.mk_sine_wf(freq=440, n_samples=43008, sr=44100, phase=0, gain=1)

Make a sine waveform

* **Parameters:**
  * **freq** – Frequency (in Hz)
  * **n_samples** – The number of samples of waveform you want
  * **sr** – Sample rate
  * **phase** – Phase (in radians)
  * **gain** – (A number to multiply the base sine wave by)
* **Returns:**
  Waveform. A numpy array of samples of the specified sine wave

```pycon
>>> n_samples = random.randint(2,5)
>>> wf = mk_sine_wf(n_samples=n_samples)
>>> assert len(wf) == n_samples
>>> wf = mk_sine_wf(n_samples=3)
>>> import numpy as np
>>> assert np.allclose(wf, [0.        , 0.06264832, 0.12505052], rtol=1e-3)
```


# _autosummary/loopyng.gen.util.html.md

# loopyng.gen.util

util, constants, defaults


# _autosummary/loopyng.gen.voiced_time.html.md

# loopyng.gen.voiced_time

Voice-based time announcement utilities.

Provides functions and classes to generate spoken time announcements at
regular intervals with configurable voices and formats.


# _autosummary/loopyng.lite_sample_sounds.html.md

# loopyng.lite_sample_sounds

Generate simple waveforms for audio synthesis and testing.

Provides functions to create random samples, pure tones, triangular tones,
square tones, and annotated waveforms with different characteristics.

### Functions

| [`chk_from_pattern`](_autosummary/loopyng.lite_sample_sounds.html.md#loopyng.lite_sample_sounds.chk_from_pattern)([chk_size, pattern])            | Returns a chk with length chk_size that repeats pattern if given, or creates a random pattern of length 100   |
|---------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------|
| `mk_audio_store`([chk_size])                                                                      |                                                                                                               |
| [`pure_tone`](_autosummary/loopyng.lite_sample_sounds.html.md#loopyng.lite_sample_sounds.pure_tone)([chk_size, freq, sr, max_amplitude])   | Generates a pure tone using given arguments                                                                   |
| [`random_samples`](_autosummary/loopyng.lite_sample_sounds.html.md#loopyng.lite_sample_sounds.random_samples)([chk_size, max_amplitude])        | Returns a random sample of integers of length chk_size in the range [-max_amplitude, max_amplitude]           |
| [`square_tone`](_autosummary/loopyng.lite_sample_sounds.html.md#loopyng.lite_sample_sounds.square_tone)([chk_size, freq, sr, max_amplitude]) | Generates a square tone using given arguments                                                                 |
| [`tag_wf_gen`](_autosummary/loopyng.lite_sample_sounds.html.md#loopyng.lite_sample_sounds.tag_wf_gen)([tag_wfgen_map, tag_sequence])        | Generate tagged waveforms -- i.e. `(tag, wf)` pairs.                                                          |
| [`triangular_tone`](_autosummary/loopyng.lite_sample_sounds.html.md#loopyng.lite_sample_sounds.triangular_tone)([chk_size, freq, sr, ...])       | Generates a triangular tone using given arguments                                                             |

### Classes

| [`AnnotatedWaveform`](_autosummary/loopyng.lite_sample_sounds.html.md#loopyng.lite_sample_sounds.AnnotatedWaveform)([chk_size, freq, sr, ...])   | Creates a waveform with chunks corresponding to the tags in tag_to_wf_gen_func.   |
|-------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------|

### *class* loopyng.lite_sample_sounds.AnnotatedWaveform(chk_size=43008, freq=440, sr=44100, max_amplitude=30000)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Creates a waveform with chunks corresponding to the tags in tag_to_wf_gen_func.

```pycon
>>> np.random.seed(1)
>>> annotated_wf = AnnotatedWaveform(chk_size = 4)
>>> chk_tag_gen = annotated_wf.chk_and_tag_gen()
>>> wf, annots = annotated_wf.get_wf_and_annots()
>>> assert list(wf) == [
...     3003, -17828, -24808, 2511, 0, 1902, 3797, 5677, -30000,
...     -28800, -27600, -26400, 30000, 30000, 30000, 30000
... ]
>>> assert list(next(chk_tag_gen)[0]) == [20057, 13723, -22187, 22047]
```

#### chk_and_tag_gen(chk_tags=('random', 'pure_tone', 'triangular_tone', 'square_tone'))

Yields (chk, tag) pairs for each tag given in chk_tags

#### get_wf_and_annots(chk_tags=('random', 'pure_tone', 'triangular_tone', 'square_tone'))

Yields (wf, annots) tuple where annots is a dictionary mapping tag to chunk indices

### loopyng.lite_sample_sounds.chk_from_pattern(chk_size=43008, pattern=None)

Returns a chk with length chk_size that repeats pattern if given, or creates a random pattern of length 100

```pycon
>>> np.random.seed(1)
>>> assert all(chk_from_pattern(5) == [3003, -17828, -24808, 2511, 20057])
>>> chk = chk_from_pattern(6, [1,2,3])
>>> assert all(chk == [1, 2, 3, 1, 2, 3])
```

### loopyng.lite_sample_sounds.pure_tone(chk_size=43008, freq=440, sr=44100, max_amplitude=30000)

Generates a pure tone using given arguments

```pycon
>>> np.random.seed(1)
>>> assert all(pure_tone(5) == [0, 1902, 3797, 5677, 7534])
```

### loopyng.lite_sample_sounds.random_samples(chk_size=43008, max_amplitude=30000, \*\*kwargs)

Returns a random sample of integers of length chk_size in the range [-max_amplitude, max_amplitude]

```pycon
>>> np.random.seed(1)
>>> assert all(random_samples(5) == [3003, -17828, -24808, 2511, 20057])
```

### loopyng.lite_sample_sounds.square_tone(chk_size=43008, freq=440, sr=44100, max_amplitude=30000)

Generates a square tone using given arguments

```pycon
>>> np.random.seed(1)
>>> assert all(square_tone(5) == [30000, 30000, 30000, 30000, 30000])
```

### loopyng.lite_sample_sounds.tag_wf_gen(tag_wfgen_map=(('random', <function random_samples>), ('pure_tone', <function pure_tone>), ('triangular_tone', <function triangular_tone>), ('square_tone', <function square_tone>)), tag_sequence=None)

Generate tagged waveforms – i.e. `(tag, wf)` pairs.

* **Parameters:**
  * **tag_wfgen_map** ([`Mapping`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[`Tag`, [`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis), [`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)]]) – A `{tag: wfgen, ...}` map where wfgen is a callable taking
    no arguments and returning a sequence
  * **tag_sequence** ([`Iterable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterable)[`Tag`] | [`None`](https://docs.python.org/3/builtins/constants.html#None)) – A sequence of tags (that should all be keys of tag_wfgen_map)
* **Returns:**

Make a generator (here with default specs):

```pycon
>>> gen = tag_wf_gen()
```

From it, source `(tag, wf)` pairs (by default, indefinitely).

```pycon
>>> tag, wf = next(gen)
```

Since by default, we’re given random `tag` and `wf`, the only thing we can
verify here is that tag is a string and `wf` has the default size of 43008.

```pycon
>>> type(tag)
<class 'str'>
>>> len(wf)
43008
```

By default the tags are randomly chosen from the `tag_wfgen_map`, but you can
also specify a iterable of tags explicitly. Obviously, the elements of this
sequence must actually be keys of `tag_wfgen_map` – this will be asserted if
the iterable is a Sequence.

You can specify a sequence of tags:

```pycon
>>> gen = tag_wf_gen(
...     tag_sequence=['random', 'pure_tone', 'triangular_tone', 'square_tone']
... )
>>> tag_and_wf_seq = list(gen)  # consume the whole gen
>>> [x[0] for x in tag_and_wf_seq]
['random', 'pure_tone', 'triangular_tone', 'square_tone']
```

The first 5 numbers of the triangular tone

```pycon
>>> assert list(tag_and_wf_seq[2][1][:5]) == [-30000, -28800, -27600, -26400, -25200]
```

### loopyng.lite_sample_sounds.triangular_tone(chk_size=43008, freq=440, sr=44100, max_amplitude=30000)

Generates a triangular tone using given arguments

```pycon
>>> np.random.seed(1)
>>> assert all(triangular_tone(5) == [-30000, -28800, -27600, -26400, -25200])
```


# _autosummary/loopyng.sound.html.md

# loopyng.sound

Sound utils

### Modules

| [`audio`](_autosummary/loopyng.sound.audio.html.md#module-loopyng.sound.audio)                 | Audio processing and playback utilities.   |
|---------------------------------------------------------------------------------------------------|--------------------------------------------|
| [`audio_librosa`](_autosummary/loopyng.sound.audio_librosa.html.md#module-loopyng.sound.audio_librosa) | Utils to view, hear, and manipulate audio. |


# _autosummary/loopyng.sound.audio.html.md

# loopyng.sound.audio

Audio processing and playback utilities.

Provides classes and functions for working with audio data, including
playback, visualization, and basic audio transformations.

### Functions

| `ensure_channels_in_columns`(wf)                                               |    |
|--------------------------------------------------------------------------------|----|
| `ensure_mono`(wf)                                                              |    |
| `is_wav_file`(filepath)                                                        |    |
| `plot_melspectrogram`(spect_mat[, sr, ...])                                    |    |
| `stereo_to_mono_by_taking_first_channel`(wf)                                   |    |
| `subtype_of_wf`(wf)                                                            |    |
| [`wf_and_sr`](_autosummary/loopyng.sound.audio.html.md#loopyng.sound.audio.wf_and_sr)(\*args, \*\*kwargs) |    |

### Classes

| `Sound`([wf, sr, wf_type])   |    |
|------------------------------|----|

### loopyng.sound.audio.wf_and_sr(\*args, \*\*kwargs)

* **Parameters:**
  * **args** – Either the file path to a sound or a tuple of (wf, sr)
  * **kwargs** – wf = wf, sr = sr
* **Returns:**
  wf, sr


# _autosummary/loopyng.sound.audio_librosa.html.md

# loopyng.sound.audio_librosa

Utils to view, hear, and manipulate audio.

### Functions

| `ensure_channels_in_columns`(wf)             |    |
|----------------------------------------------|----|
| `ensure_mono`(wf)                            |    |
| `is_wav_file`(filepath)                      |    |
| `plot_melspectrogram`(spect_mat[, sr, ...])  |    |
| `stereo_to_mono_by_taking_first_channel`(wf) |    |
| `subtype_of_wf`(wf)                          |    |
| `wf_and_sr`(\*args, \*\*kwargs)              |    |

### Classes

| `Sound`([wf, sr, wf_type])   |    |
|------------------------------|----|
| `librosa`()                  |    |


# _autosummary/loopyng.util.html.md

# loopyng.util

A few general utils

### Functions

| [`getmodulename`](_autosummary/loopyng.util.html.md#loopyng.util.getmodulename)(obj[, default])   | Get name of module of object                                    |
|----------------------------------------------------------------------------------|-----------------------------------------------------------------|
| [`simple_chunker`](_autosummary/loopyng.util.html.md#loopyng.util.simple_chunker)(a, chk_size)     | Generate fixed sized non-overlapping chunks of an iterable `a`. |

### Classes

| `ModuleNotFoundErrorNiceMessage`([msg])   |    |
|-------------------------------------------|----|
| `ModuleNotFoundIgnore`()                  |    |

### loopyng.util.getmodulename(obj, default='')

Get name of module of object

### loopyng.util.simple_chunker(a, chk_size)

Generate fixed sized non-overlapping chunks of an iterable `a`.

```pycon
>>> list(simple_chunker(range(7), 3))
[(0, 1, 2), (3, 4, 5)]
```


# _autosummary/loopyng.utils.html.md

# loopyng.utils

General utils

### Modules

| [`date_ticks`](_autosummary/loopyng.utils.date_ticks.html.md#module-loopyng.utils.date_ticks)               | Date tick formatting utilities for time-based plots.             |
|-----------------------------------------------------------------------------------------------------------|------------------------------------------------------------------|
| [`infinite_waveform`](_autosummary/loopyng.utils.infinite_waveform.html.md#module-loopyng.utils.infinite_waveform) | Infinite waveform generation tools.                              |
| [`librosa_utils`](_autosummary/loopyng.utils.librosa_utils.html.md#module-loopyng.utils.librosa_utils)         | A few utils (specshow, melspectrogram) vendored from librosa.    |
| [`plotting`](_autosummary/loopyng.utils.plotting.html.md#module-loopyng.utils.plotting)                   | Plot utilities for visualizing audio waveforms and spectrograms. |


# _autosummary/loopyng.utils.date_ticks.html.md

# loopyng.utils.date_ticks

Date tick formatting utilities for time-based plots.

Provides functions to convert numeric timestamps to formatted time strings for plot axes.

### Functions

| [`largest_unit_that_changes_at_every_tick`](_autosummary/loopyng.utils.date_ticks.html.md#loopyng.utils.date_ticks.largest_unit_that_changes_at_every_tick)(...)   | Returns the largest time unit for which each time tick changes.   |
|-------------------------------------------------------------------------------------------------|-------------------------------------------------------------------|
| `str_ticks`(ticks, ticks_unit[, ...])                                                           |                                                                   |
| `strftime_format_for_ticks`(ticks, ticks_unit)                                                  |                                                                   |
| [`strftime_with_precision`](_autosummary/loopyng.utils.date_ticks.html.md#loopyng.utils.date_ticks.strftime_with_precision)(tick, format[, ...])   | Returns a formatted string for a datetime (tick).                 |
| `unit_aligned_ticks`(ticks, ticks_unit)                                                         |                                                                   |
| `utc_datetime_from_val_and_unit`(val, unit)                                                     |                                                                   |

### loopyng.utils.date_ticks.largest_unit_that_changes_at_every_tick(ticks, ticks_unit)

Returns the largest time unit for which each time tick changes.

* **Parameters:**
  * **ticks** – The list of ticks
  * **ticks_unit** – 

    The unit of the elements of ticks, expressed in seconds. For example, if the list
    contains hours, unit=3600, if minutes, unit=60, if seconds unit=1,
    if milliseconds unit=0.001.
    > Note:
    > : You can also use a string to express the unit, as long as it’s recognized by the
    >   unit_str_to_unit_in_seconds dict. Keys recognized:
    >   [‘day’, ‘hour’, ‘h’, ‘minute’, ‘mn’, ‘second’, ‘s’, ‘millisecond’, ‘ms’, ‘microsecond’, ‘us’]
* **Returns:**

### loopyng.utils.date_ticks.strftime_with_precision(tick, format, sub_secs_precision=2)

Returns a formatted string for a datetime (tick).

* **Parameters:**
  * **tick** – The datetime for this tick
  * **format** – The formatting string
  * **sub_secs_precision** – Number of digits to used for sub-seconds.
    If None, will choose it “smartly/dynamically”
* **Returns:**
  Formatted string


# _autosummary/loopyng.utils.infinite_waveform.html.md

# loopyng.utils.infinite_waveform

Infinite waveform generation tools.

Provides classes and functions to create and manipulate waveforms that can be
queried for arbitrary time segments.

### Classes

| [`InfiniteWaveform`](_autosummary/loopyng.utils.infinite_waveform.html.md#loopyng.utils.infinite_waveform.InfiniteWaveform)(gen_spectrum[, noise_amp])   | A tiny little class emulating an infinite waveform with a given spectrum.   |
|------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------|

### *class* loopyng.utils.infinite_waveform.InfiniteWaveform(gen_spectrum, noise_amp=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A tiny little class emulating an infinite waveform with a given spectrum.
Note that if choosing to add noise to the waveform, the generator will be considerably slower

#### query(bt, tt)

Returns a generator of the infinite waveform from bt to tt


# _autosummary/loopyng.utils.librosa_utils.html.md

# loopyng.utils.librosa_utils

A few utils (specshow, melspectrogram) vendored from librosa.

This code was copied from parts of librosa, and adapted, so as to be able to use
targeted functionality with less dependencies and manual installation
(namely for libsndfile) than librosa has.

Librosa can be found here: [https://librosa.org/](https://librosa.org/)

Librosa’s license follows.

ISC License
Copyright (c) 2013–2017, librosa development team.

Permission to use, copy, modify, and/or distribute this software for any purpose with or
without fee is hereby granted, provided that the above copyright notice and this
permission notice appear in all copies.

THE SOFTWARE IS PROVIDED “AS IS” AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH REGARD TO
THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS.
IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL, DIRECT, INDIRECT,
OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS OF USE,
DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION,
ARISING OUT OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.

### Functions

| `amplitude_to_db`(S[, ref, amin, top_db])                              |                                                                      |
|------------------------------------------------------------------------|----------------------------------------------------------------------|
| `cmap`(data[, robust, cmap_seq, cmap_bool, ...])                       |                                                                      |
| `cqt_frequencies`(n_bins, fmin[, ...])                                 |                                                                      |
| `db_to_amplitude`(S_db[, ref])                                         |                                                                      |
| `db_to_power`(S_db[, ref])                                             |                                                                      |
| `dtype_r2c`(d[, default])                                              |                                                                      |
| `fft_frequencies`([sr, n_fft])                                         |                                                                      |
| `fix_frames`(frames[, x_min, x_max, pad])                              |                                                                      |
| `fourier_tempo_frequencies`([sr, win_length, ...])                     |                                                                      |
| `frame`(x, frame_length, hop_length[, axis])                           |                                                                      |
| `frames_to_samples`(frames[, hop_length, n_fft])                       |                                                                      |
| `frames_to_time`(frames[, sr, hop_length, n_fft])                      |                                                                      |
| [`get_cmap`](_autosummary/loopyng.utils.librosa_utils.html.md#loopyng.utils.librosa_utils.get_cmap)(name[, lut]) | Look up a named colormap, optionally resampled down to `lut` colors. |
| `get_fftlib`()                                                         |                                                                      |
| `get_window`(window, Nx[, fftbins])                                    |                                                                      |
| `hz_to_mel`(frequencies[, htk])                                        |                                                                      |
| `index_to_slice`(idx[, idx_min, idx_max, ...])                         |                                                                      |
| `mel`(sr, n_fft[, n_mels, fmin, fmax, htk, ...])                       |                                                                      |
| `mel_frequencies`([n_mels, fmin, fmax, htk])                           |                                                                      |
| `mel_to_hz`(mels[, htk])                                               |                                                                      |
| `melspectrogram`([y, sr, S, n_fft, ...])                               |                                                                      |
| `midi_to_hz`(notes)                                                    |                                                                      |
| `normalize`(S[, norm, axis, threshold, fill])                          |                                                                      |
| `note_to_hz`(note, \*\*kwargs)                                         |                                                                      |
| `note_to_midi`(note[, round_midi])                                     |                                                                      |
| `onset_strength`([y, sr, S, lag, max_size, ...])                       |                                                                      |
| `onset_strength_multi`([y, sr, S, n_fft, ...])                         |                                                                      |
| `pad_center`(data, size[, axis])                                       |                                                                      |
| `power_to_db`(S[, ref, amin, top_db])                                  |                                                                      |
| `samples_to_time`(samples[, sr])                                       |                                                                      |
| `set_fftlib`([lib])                                                    |                                                                      |
| `specshow`(data[, x_coords, y_coords, x_axis, ...])                    |                                                                      |
| `spectral_centroid`([y, sr, S, n_fft, ...])                            |                                                                      |
| `spectral_contrast`([y, sr, S, n_fft, ...])                            |                                                                      |
| `stft`(y[, n_fft, hop_length, win_length, ...])                        |                                                                      |
| `sync`(data, idx[, aggregate, pad, axis])                              |                                                                      |
| `tempo_frequencies`(n_bins[, hop_length, sr])                          |                                                                      |
| `tiny`(x)                                                              |                                                                      |
| `valid_audio`(y[, mono])                                               |                                                                      |

### Classes

| `TimeFormatter`   |    |
|-------------------|----|

### loopyng.utils.librosa_utils.get_cmap(name, lut=None)

Look up a named colormap, optionally resampled down to `lut` colors.

Stands in for `matplotlib.cm.get_cmap`, which the vendored librosa code was
written against and which **no longer exists**: deprecated in matplotlib 3.7
and removed in 3.11. The supported spelling is the colormap registry
(`matplotlib.colormaps`, since 3.5) plus `Colormap.resampled` (since
3.6), which is why the viz extra floors matplotlib at 3.6.

Kept as a module-level function rather than an `optional_from` binding so
that a missing matplotlib is reported against `matplotlib` itself, which is
the package the user would actually install.

* **Parameters:**
  * **name** – A registered colormap name, e.g. `"magma"`
  * **lut** – If given, resample the colormap to this many colors
* **Returns:**
  A `matplotlib.colors.Colormap`


# _autosummary/loopyng.utils.plotting.html.md

# loopyng.utils.plotting

Plot utilities for visualizing audio waveforms and spectrograms.

Provides functions for displaying waveforms with proper time axes and playback options.

### Functions

| [`disp_wf`](_autosummary/loopyng.utils.plotting.html.md#loopyng.utils.plotting.disp_wf)(wf[, sr, autoplay, wf_plot_func])   | Plot a waveform and return an IPython Audio widget for it.   |
|----------------------------------------------------------------------------------------------|--------------------------------------------------------------|
| [`getmodulename`](_autosummary/loopyng.utils.plotting.html.md#loopyng.utils.plotting.getmodulename)(obj[, default])               | Get name of module of object                                 |
| `plot_wf`(wf[, sr, figsize, offset_s, ax])                                                   |                                                              |

### loopyng.utils.plotting.disp_wf(wf, sr=44100, autoplay=False, wf_plot_func='specgram')

Plot a waveform and return an IPython Audio widget for it.

* **Parameters:**
  * **wf** – The waveform to display
  * **sr** – Sample rate
  * **autoplay** – Whether the returned Audio widget should play immediately
  * **wf_plot_func** – Plotting function, or the name of a `matplotlib.pylab`
    one (default: `"specgram"`). Pass `None` to skip plotting.

Needs the `viz` extra to plot and the `notebook` extra for the widget.

### loopyng.utils.plotting.getmodulename(obj, default='')

Get name of module of object


# about-this-build.html.md

# About this build

This documentation was built on **2026-12-24 05:18 UTC** from commit 2be0e34 on branch main, for **loopyng 0.2.6** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 2be0e34d1e995b2a99e8e0aca1384313ce78cc2f |
| Branch              | main                                     |
| Tags at this commit | 0.2.6                                    |
| Working tree        | clean                                    |
| Remote              | https://github.com/thorwhalen/loopyng    |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/loopyng                                                            |
| Run          | 51516055042                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | e9f1b02521003f76f009edc3571df89ed38a04a7 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                           |
|---------------|---------------------------|
| theme         | auto (Sphinx theme furo)  |
| accent        | #006194                   |
| api_generator | autosummary               |
| ignore        | tests/, scrap/, examples/ |
| agent_outputs | true                      |
| aggregates    | md                        |
| ai_artifacts  | true                      |

## Package on PyPI

Latest release: 0.2.6, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/thorwhalen/loopyng && cd loopyng
git checkout 2be0e34d1e995b2a99e8e0aca1384313ce78cc2f
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).


