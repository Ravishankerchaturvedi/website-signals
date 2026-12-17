import io
import json

from website_signals.core import inspect_site


class Headers:
    def get_content_type(self):
        return "text/html"


class Response:
    headers = Headers()

    def __init__(self, html):
        self.html = html

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def geturl(self):
        return "https://demo.example/"

    def read(self, limit):
        return self.html.encode()


def test_reports_observations_without_contact_values():
    html = '''<html lang="en"><head><title>Example shop</title>
      <meta name="description" content="A small public catalogue.">
      <meta name="viewport" content="width=device-width"><meta property="og:title" content="Shop">
      <link rel="icon" href="/favicon.ico"><script type="application/ld+json">{}</script></head>
      <body><nav><a href="/about">About</a><a href="/pricing">Plans</a></nav>
      <h1>Welcome</h1><form><input type="search"></form>
      <a href="https://www.linkedin.com/company/example">LinkedIn</a></body></html>'''

    result = inspect_site("demo.example", opener=lambda request, timeout: Response(html))
    assert result["status"] == "ok"
    observations = result["observations"]
    assert "pricing_page" in observations["present"]
    assert "mobile_viewport" in observations["present"]
    assert observations["social_link_count"] == 1
    assert "contact_page" in observations["missing"]
    assert "email" not in json.dumps(result).lower()
    assert "phone" not in json.dumps(result).lower()


def test_unreachable_is_distinct():
    def fail(request, timeout):
        raise OSError("offline")

    result = inspect_site("https://offline.invalid", opener=fail)
    assert result["status"] == "unreachable"
    assert result["error"] == "OSError"
