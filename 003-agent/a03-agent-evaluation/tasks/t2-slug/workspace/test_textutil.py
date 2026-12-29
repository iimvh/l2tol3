from textutil import slugify


def test_slugify_basic():
    assert slugify("Hello World") == "hello-world"


def test_slugify_extra_spaces():
    assert slugify("  Hello   World  ") == "hello-world"


def test_slugify_keeps_digits():
    assert slugify("Node 18 Guide") == "node-18-guide"
