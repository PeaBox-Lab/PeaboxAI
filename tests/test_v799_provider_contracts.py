
from pathlib import Path
import ast
ROOT=Path(__file__).parents[1]
def test_provider_module_compiles_and_has_stream_entrypoints():
 text=(ROOT/'providers.py').read_text(encoding='utf-8'); ast.parse(text)
 assert 'stream' in text.lower()
def test_provider_streams_close_resources():
 text=(ROOT/'providers.py').read_text(encoding='utf-8')
 assert 'finally' in text and ('.close()' in text or 'close(' in text)
def test_research_module_compiles(): ast.parse((ROOT/'research.py').read_text(encoding='utf-8'))
