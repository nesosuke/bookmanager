"""HTML pages should render without a database."""
import pytest


@pytest.mark.parametrize("path", ["/", "/search", "/camera"])
def test_page_renders(client, path):
    res = client.get(path)
    assert res.status_code == 200
    assert res.data  # non-empty body
