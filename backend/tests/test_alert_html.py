from app.alerts.html import extract_links, html_to_text

HTML = (
    "<html><head><style>p{color:red}</style></head><body>"
    "<h2>New jobs</h2><p>Build a <b>scraper</b></p>"
    "<p>Budget&nbsp;&pound;20<br>Expert</p>"
    '<a href="https://www.upwork.com/jobs/~01">View job</a>'
    '<a href="mailto:x@y.com">mail</a>'
    '<a href="https://www.upwork.com/jobs/~01">again</a>'
    "<script>var x = 1;</script></body></html>"
)


def test_html_to_text_keeps_lines_and_drops_scripts():
    text = html_to_text(HTML)
    assert "color:red" not in text
    assert "var x" not in text
    lines = text.splitlines()
    assert lines[0] == "New jobs"
    assert "Build a scraper" in lines
    assert "Budget £20" in lines
    assert "Expert" in lines


def test_extract_links_only_http_and_deduped():
    assert extract_links(HTML) == ["https://www.upwork.com/jobs/~01"]


def test_empty_html():
    assert html_to_text("") == ""
    assert extract_links("") == []
