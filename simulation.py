from collections import deque
from dataclasses import dataclass
from datetime import datetime, timedelta
from math import sin
from random import Random


@dataclass(frozen=True)
class Sample:
    time: datetime
    temperature: float
    humidity: float


class Greenhouse:
    def __init__(self, now=None, seed=None):
        self.random = Random(seed)
        self.devices = dict.fromkeys(('fan', 'mist', 'pump', 'light'), False)
        self.samples = deque(maxlen=600)
        self.temperature = 28.4
        self.humidity = 64.0
        self.step = 0
        now = now or datetime.now()
        for seconds_ago in range(60, -1, -1):
            self.record(now - timedelta(seconds=seconds_ago))

    def record(self, now):
        self.step += 1
        temperature_target = 28.4 + 0.8 * sin(self.step / 12)
        temperature_target -= 3.4 * self.devices['fan']
        temperature_target += 1.8 * self.devices['light']
        humidity_target = 64.0 + 3.4 * sin(self.step / 10 + 1.2)
        humidity_target += 13 * self.devices['mist'] + 5 * self.devices['pump']
        humidity_target -= 7 * self.devices['fan'] + 2 * self.devices['light']

        self.temperature += (temperature_target - self.temperature) * 0.14
        self.temperature += self.random.uniform(-0.12, 0.12)
        self.humidity += (humidity_target - self.humidity) * 0.14
        self.humidity += self.random.uniform(-0.5, 0.5)
        self.humidity = max(0, min(100, self.humidity))
        sample = Sample(now, self.temperature, self.humidity)
        self.samples.append(sample)
        return sample
