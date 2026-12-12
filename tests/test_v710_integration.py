
from pathlib import Path
R=Path(__file__).parents[1]
def test_integrated_research():
 p=(R/'pages'/'5_Research.py').read_text(encoding="utf-8");assert "'Auto'" in p and "'Local Browser'" in p and 'Save to Knowledge' in p and 'Use in Chat' in p
def test_security_and_version():
 b=(R/'browser_research.py').read_text(encoding="utf-8");assert "context.route('**/*',guard)" in b and 'validate_public_url(route.request.url' in b
 from version import VERSION;import reliability;assert reliability.VERSION==VERSION and 'APP_VERSION' in (R/'app.py').read_text(encoding="utf-8")
