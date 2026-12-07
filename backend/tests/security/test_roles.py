"""Admin bertingkat: Admin Pusat (ADMIN) melihat semua sekolah, pembina (INSTRUCTOR) hanya sekolahnya."""

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.dependencies import current_user, editor, school_scope, staff
from app.models import School, User
from app.security import token_for


@pytest.mark.parametrize(
    "user, expected",
    [
        ({"role": "ADMIN", "school_id": None}, None),
        ({"role": "ADMIN", "school_id": 7}, None),  # Admin Pusat tidak dibatasi sekolah
        ({"role": "INSTRUCTOR", "school_id": 7, "school_ids": [7, 9]}, [7, 9]),
    ],
)
def test_school_scope_allows_staff(user, expected):
    assert school_scope(user) == expected


@pytest.mark.parametrize(
    "user",
    [
        {"role": "INSTRUCTOR", "school_id": None, "school_ids": []},  # pembina lama tanpa sekolah
        {"role": "STUDENT", "school_id": 7},
        {"role": "REVIEWER", "school_id": None},
    ],
)
def test_school_scope_rejects_others(user):
    with pytest.raises(HTTPException) as error:
        school_scope(user)
    assert error.value.status_code == 403


@pytest.mark.parametrize(
    "dependency, role, allowed",
    [
        (editor, "ADMIN", True),
        (editor, "INSTRUCTOR", False),  # pembina tidak lagi mengubah soal/materi
        (staff, "ADMIN", True),
        (staff, "INSTRUCTOR", True),
        (staff, "STUDENT", False),
        (staff, "REVIEWER", False),
    ],
)
def test_role_dependencies(dependency, role, allowed):
    user = {"role": role}
    if allowed:
        assert dependency(user=user) is user
    else:
        with pytest.raises(HTTPException) as error:
            dependency(user=user)
        assert error.value.status_code == 403


@pytest.fixture
def db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = sessionmaker(engine, expire_on_commit=False)()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def add_user(db, username, role, school):
    user = User(
        username=username,
        display_name=username,
        password_hash="not-used",
        role=role,
        school_id=school.id,
    )
    db.add(user)
    db.commit()
    return user


def test_locked_school_blocks_its_instructors_only(db):
    school = School(name="SD Uji")
    db.add(school)
    db.commit()
    assert school.active is True  # sekolah baru aktif secara default
    teacher = add_user(db, "pembina", "INSTRUCTOR", school)
    student = add_user(db, "siswa", "STUDENT", school)

    assert current_user(token_for(teacher.id), db)["school_id"] == school.id

    school.active = False
    db.commit()
    with pytest.raises(HTTPException) as error:
        current_user(token_for(teacher.id), db)
    assert error.value.status_code == 401
    # Mengunci sekolah hanya mencabut akses pembina; siswa tetap bisa belajar.
    assert current_user(token_for(student.id), db)["id"] == student.id
