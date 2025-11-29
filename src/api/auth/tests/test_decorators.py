from auth.decorators import with_acl


def test_with_acl_attaches_config_to_func():
    @with_acl({ "foo": "bar"})
    def dummy():
        pass

    assert hasattr(dummy, "_acl")
    assert dummy._acl == { "foo": "bar"}
