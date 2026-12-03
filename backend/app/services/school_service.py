from sqlalchemy import select

from app.models import School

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
