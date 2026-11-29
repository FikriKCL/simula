import pytest
from pydantic import ValidationError

from app.schemas import QuestionCreate
from app.schemas.assets import _asset


def test_relative_upload_paths_are_kept_and_unsafe_ones_rejected():
    assert _asset("/uploads/modul/pp/001.jpg") == "/uploads/modul/pp/001.jpg"
    assert _asset("/static/demo/comic-1.svg") == "/static/demo/comic-1.svg"
    assert _asset("https://example.org/a.png").startswith("https://example.org/")
    for bad in ("/uploads/../.env", "javascript:alert(1)", "/etc/passwd", "uploads/x.png"):
        with pytest.raises(Exception):
            _asset(bad)


def test_question_accepts_relative_image_paths():
    q = QuestionCreate(prompt="Mana yang merah?", options=["Merah", "Biru"], correct_index=0, explanation="abc",
                       question_type="IMAGE_CHOICE", image_url="/uploads/a.webp", option_images=["/uploads/b.webp", None])
    assert q.image_url == "/uploads/a.webp" and q.option_images[0] == "/uploads/b.webp"
    with pytest.raises(ValidationError):
        QuestionCreate(prompt="x x x", options=["a", "b"], correct_index=0, explanation="abc", image_url="/etc/passwd")
