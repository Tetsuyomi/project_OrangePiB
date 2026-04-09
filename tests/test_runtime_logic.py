from tomato_sorter.runtime import DecisionState, should_trigger_action


def test_should_trigger_action_requires_streak() -> None:
    state = DecisionState()
    assert not should_trigger_action(0, state, required_streak=3, cooldown_sec=0.1)
    assert not should_trigger_action(0, state, required_streak=3, cooldown_sec=0.1)
    assert should_trigger_action(0, state, required_streak=3, cooldown_sec=0.1)


def test_should_trigger_action_respects_cooldown() -> None:
    state = DecisionState()
    should_trigger_action(1, state, required_streak=1, cooldown_sec=0.3)
    assert not should_trigger_action(1, state, required_streak=1, cooldown_sec=0.3)

