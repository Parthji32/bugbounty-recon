from lib.scope_filter import in_scope


def test_scope():
    roots = ["example.com"]
    assert in_scope("api.example.com", roots)
    assert in_scope("example.com", roots)
    assert not in_scope("example.com.evil.com", roots)
    assert not in_scope("notexample.com", roots)


if __name__ == "__main__":
    test_scope()
    print("ok")
