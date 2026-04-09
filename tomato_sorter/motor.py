from __future__ import annotations

import subprocess
import time


class MotorError(RuntimeError):
    pass


class MotorGPIO:
    """Motor controller via gpio CLI (wPi numbering)."""

    def __init__(self, dir_pin: int = 10, pul_pin: int = 13, retries: int = 2) -> None:
        self.dir_pin = dir_pin
        self.pul_pin = pul_pin
        self.retries = retries
        self._is_setup = False

    def _gpio(self, *args: str) -> None:
        last_error: Exception | None = None
        for _ in range(self.retries + 1):
            try:
                subprocess.run(
                    ["gpio", *args],
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                return
            except Exception as e:  # subprocess exceptions
                last_error = e
                time.sleep(0.01)
        raise MotorError(f"gpio command failed: {' '.join(args)} ({last_error})")

    def check_gpio_available(self) -> None:
        try:
            subprocess.run(["gpio", "-v"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception as e:
            raise MotorError("gpio CLI is unavailable, install wiringOP/wiringpi-compatible package") from e

    def setup(self) -> None:
        self.check_gpio_available()
        self._gpio("mode", str(self.dir_pin), "out")
        self._gpio("mode", str(self.pul_pin), "out")
        self._gpio("write", str(self.dir_pin), "0")
        self._gpio("write", str(self.pul_pin), "0")
        self._is_setup = True

    def set_direction(self, clockwise: bool) -> None:
        if not self._is_setup:
            raise MotorError("motor is not setup")
        self._gpio("write", str(self.dir_pin), "1" if clockwise else "0")

    def rotate_steps(self, steps: int = 1000, pulse_delay_ms: float = 1.0) -> None:
        if not self._is_setup:
            raise MotorError("motor is not setup")
        delay = pulse_delay_ms / 1000.0
        for _ in range(max(0, steps)):
            self._gpio("write", str(self.pul_pin), "1")
            time.sleep(delay)
            self._gpio("write", str(self.pul_pin), "0")
            time.sleep(delay)

    def cleanup(self) -> None:
        if not self._is_setup:
            return
        try:
            self._gpio("write", str(self.dir_pin), "0")
            self._gpio("write", str(self.pul_pin), "0")
            self._gpio("mode", str(self.dir_pin), "in")
            self._gpio("mode", str(self.pul_pin), "in")
        finally:
            self._is_setup = False

