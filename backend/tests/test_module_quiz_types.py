from app.module_levels import LEVELS
from pathlib import Path

from app.schemas.quiz import QuestionCreate


def test_every_topic_has_each_question_type_and_valid_bank():
    for code, info in LEVELS.items():
        types = set()
        for spec in info["levels"]:
            for item in spec["pre"] + spec["post"]:
                if isinstance(item, dict):
                    QuestionCreate(question_type=item["type"], prompt=item["prompt"], options=item["options"],
                                   correct_index=item["answer"], explanation=item["explanation"],
                                   left_items=item.get("left", []), option_images=item.get("images", []))
                    types.add(item["type"])
                    for url in item.get("images", []):
                        assert (Path("app") / url.lstrip("/")).is_file(), url
        assert types == {"TRUE_FALSE", "ORDERING", "MATCHING", "IMAGE_CHOICE"}, code


def test_ordering_allows_seven_options_but_not_eight():
    import pytest
    from pydantic import ValidationError

    prinsip = ["Kemanusiaan", "Kesamaan", "Kenetralan", "Kemandirian", "Kesukarelaan", "Kesatuan", "Kesemestaan"]
    QuestionCreate(question_type="ORDERING", prompt="Urutkan 7 Prinsip Dasar.", options=prinsip,
                   correct_index=0, explanation="Urutan prinsip dasar.")
    with pytest.raises(ValidationError):
        QuestionCreate(question_type="ORDERING", prompt="Urutkan.", options=prinsip + ["Lainnya"],
                       correct_index=0, explanation="Terlalu banyak pilihan.")
