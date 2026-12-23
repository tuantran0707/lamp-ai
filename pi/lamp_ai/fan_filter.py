"""Streaming noise suppression for 16 kHz mono, 480 samples per hop."""
from collections import deque

import numpy as np


class FanFilter:
    def __init__(self):
        self.prev = np.zeros(480)
        self.tail = np.zeros(480)
        # Sine windows squared sum to one at 50% overlap. One hop of latency.
        self.window = np.sin(np.pi * (np.arange(960) + 0.5) / 960)
        hz = np.fft.rfftfreq(960, 1 / 16000)
        self.hp = hz**2 / np.sqrt(hz**4 + 160.0**4)
        # Extra suppression below the speech band for the fan in the enclosure.
        # Taper the reduction to avoid narrow notches through voice harmonics.
        self.rumble = np.interp(hz, [0, 100, 150, 240, 350], [0.22, 0.25, 0.5, 0.9, 1.0])
        self.history = deque(maxlen=32)
        self.power = np.zeros_like(hz)
        self.floor = np.zeros_like(hz)
        self.gain = np.ones_like(hz)
        self.count = 0
        self.hold = 0
        self.speech = False

    def process(self, samples):
        spectrum = np.fft.rfft(np.concatenate((self.prev, samples)) * self.window)
        self.prev = samples.copy()
        # Smooth neighbouring bins and estimate the quiet part of the last 4 s.
        power = np.convolve(np.abs(spectrum)**2, [0.25, 0.5, 0.25], mode="same")
        self.power = 0.55 * self.power + 0.45 * power
        self.count += 1
        if self.count % 4 == 0:
            self.history.append(self.power.copy())
            if len(self.history) >= 4:
                k = len(self.history) // 4
                self.floor = np.partition(np.asarray(self.history), k, axis=0)[k] * 1.25

        # Relax suppression during speech and keep a short hangover for consonants.
        band = slice(18, 240)  # 300–4000 Hz
        self.speech = self.count < 16 or (
            self.power[band].sum() > 2.3 * self.floor[band].sum()
        )
        if self.speech:
            self.hold = 6
        else:
            self.hold = max(0, self.hold - 1)
        strength, minimum = (1.15, 0.24) if self.hold else (1.45, 0.15)
        target = np.clip(1 - strength * self.floor / (self.power + 1), minimum, 1)
        self.gain += np.where(target > self.gain, 0.85, 0.35) * (target - self.gain)
        frame = np.fft.irfft(spectrum * self.hp * self.rumble * self.gain) * self.window
        output = frame[:480] + self.tail
        self.tail = frame[480:]

        return np.clip(np.rint(output), -32768, 32767).astype(np.int16)
