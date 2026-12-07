from sqlalchemy import select

from app.models import InstructorSchool, School

from .common import ServiceError, add, record, records, require, transactional


def schools(limit, offset, db):
    return records(
        db.scalars(select(School).order_by(School.id).limit(limit).offset(offset))
    )


def public_schools(db):
    """Sekolah aktif untuk dipilih di form daftar siswa."""
    return [
        {"id": s.id, "name": s.name, "city": s.city}
        for s in db.scalars(select(School).where(School.active.is_(True)).order_by(School.name, School.id))
    ]


def active_school(db, school_id):
    """Sekolah tujuan akun baru harus ada dan tidak sedang dikunci."""
    school = db.get(School, school_id) if school_id is not None else None
    if school is None or not school.active:
        raise ServiceError(422, "Sekolah tidak ditemukan atau sedang tidak aktif")
    return school


def instructor_school_ids(db, user):
    """(semua, aktif) id sekolah pembina: sekolah utama + akses tambahan dari Admin Pusat."""
    ids = set(db.scalars(select(InstructorSchool.school_id).where(InstructorSchool.user_id == user.id)))
    if user.school_id is not None:
        ids.add(user.school_id)
    if not ids:
        return [], []
    active = set(db.scalars(select(School.id).where(School.id.in_(ids), School.active.is_(True))))
    return sorted(ids), sorted(active)


def staff_schools(db, scope):
    """Sekolah yang boleh dipilih akun staf (pembina: miliknya; Admin Pusat: semua)."""
    query = select(School).order_by(School.name, School.id)
    if scope is not None:
        query = query.where(School.id.in_(scope))
    return [{"id": s.id, "name": s.name, "city": s.city, "active": s.active} for s in db.scalars(query)]


@transactional
def school_create(data, user, db):
    return record(add(db, School(**data.model_dump())))


@transactional
def school_update(sid, data, db):
    school = require(db.get(School, sid), "Sekolah tidak ditemukan")
    for key, value in data.model_dump(exclude_unset=True).items():
        if key in ("name", "active") and value is None:
            continue  # kolom wajib tidak boleh dikosongkan
        setattr(school, key, value)
    db.flush()
    return record(school)
