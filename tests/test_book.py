"""Book search: local DB regex search and NDL fallback caching."""
import book


SAMPLE_NDL_XML = """<?xml version="1.0"?>
<rss><channel>
<item>
<dc:title>Python Nyumon</dc:title>
<dc:creator>Yamada</dc:creator>
<dc:identifier>9784123456789</dc:identifier>
<dc:publisher>TestPub</dc:publisher>
<dcndl:edition>2nd</dcndl:edition>
<guid>https://example.com/1</guid>
</item>
<item>
<dc:title>Flask Nyumon</dc:title>
<dc:creator>Suzuki</dc:creator>
<dc:identifier>9784987654321</dc:identifier>
<dc:publisher>TestPub</dc:publisher>
<guid>https://example.com/2</guid>
</item>
</channel></rss>""".encode("utf-8")


class _FakeResponse:
    def __init__(self, content):
        self.content = content


def test_search_isbn_regex(client, mongo_db):
    mongo_db.book.insert_many([
        {"isbn": "111", "title": "Python Nyumon"},
        {"isbn": "222", "title": "Flask Nyumon"},
    ])

    results = book.search_ISBN("Python")
    assert [r["isbn"] for r in results] == ["111"]
    # _id must be projected out so results are JSON-serialisable.
    assert all("_id" not in r for r in results)


def test_get_isbn_from_ndl_caches(client, mongo_db, monkeypatch):
    monkeypatch.setattr(
        book.requests, "get", lambda *a, **k: _FakeResponse(SAMPLE_NDL_XML)
    )

    results = book.get_ISBN_fromNDL("nyumon")
    assert len(results) == 2
    assert results[0]["title"] == "Python Nyumon"
    assert results[0]["isbn"] == "9784123456789"

    # Results are cached into the DB for later local searches.
    assert mongo_db.book.count_documents({}) == 2
    assert book.search_ISBN("Flask")[0]["isbn"] == "9784987654321"
