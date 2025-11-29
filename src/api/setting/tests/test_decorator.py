from setting.decorator import require_setting


def test_require_setting_decorator_attaches_key_value_with_no_error_message():
    @require_setting("feature_x", "on")
    def dummy():
        pass

    assert hasattr(dummy, "_required_setting")
    assert dummy._required_setting == ("feature_x", "on")
    assert dummy._required_setting_error_message is None


def test_require_setting_decorator_attaches_key_value_and_error_message():
    @require_setting("feature_x", "on", "feature_x is not enabled")
    def dummy():
        pass

    assert hasattr(dummy, "_required_setting")
    assert dummy._required_setting == ("feature_x", "on")
    assert dummy._required_setting_error_message == "feature_x is not enabled"
