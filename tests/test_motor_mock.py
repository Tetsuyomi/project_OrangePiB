from unittest.mock import patch

from tomato_sorter.motor import MotorGPIO


@patch("tomato_sorter.motor.subprocess.run")
def test_motor_gpio_commands(mock_run) -> None:
    motor = MotorGPIO(dir_pin=10, pul_pin=13)
    motor.setup()
    motor.set_direction(clockwise=True)
    motor.rotate_steps(steps=2, pulse_delay_ms=0.001)
    motor.cleanup()
    assert mock_run.call_count >= 8

