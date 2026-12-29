from app.config import get_model
import pytest

def test_model(monkeypatch):
    monkeypatch.delenv("OPENAI_MODEL",raising=False)
    
    assert get_model() == "gpt-6-luna"
    
    monkeypatch.setenv("OPENAI_MODEL", " fixture_model ")
    
    assert get_model() == "fixture_model"

@pytest.mark.parametrize("value", ["","   "])   
def test_blank_model_uses_default(monkeypatch, value):
    monkeypatch.setenv("OPENAI_MODEL", value)
    
    assert get_model() == "gpt-6-luna"
    

    