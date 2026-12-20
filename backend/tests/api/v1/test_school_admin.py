"""Admin bertingkat: pembina hanya mengelola siswa sekolahnya, Admin Pusat semua sekolah."""

from io import BytesIO

from openpyxl import Workbook

P = "/api/v1"
PASSWORD = "secure-password-123"


def make_school(client, admin, name):
    r = client.post(P + "/schools", headers=admin, json={"name": name, "city": "Bandung"})
    assert r.status_code == 201, r.text
    return r.json()["id"]


def make_instructor(client, admin, username, school_id):
    r = client.post(
        P + "/admin/users",
        headers=admin,
        json={"username": username, "display_name": f"Pembina {username}", "password": PASSWORD,
              "role": "INSTRUCTOR", "school_id": school_id},
    )
    assert r.status_code == 201, r.text
    return r.json()


def xlsx(rows):
    book = Workbook()
    sheet = book.active
    for row in rows:
        sheet.append(row)
    data = BytesIO()
    book.save(data)
    return data.getvalue()


def setup(client, auth):
    admin = auth("admin")
    a = make_school(client, admin, "SD Alpha")
    b = make_school(client, admin, "SD Beta")
    make_instructor(client, admin, "pembina_a", a)
    make_instructor(client, admin, "pembina_b", b)
    return admin, a, b, auth("pembina_a"), auth("pembina_b")


def test_instructor_created_first_then_placed(client, auth):
    admin = auth("admin")
    body = {"username": "tanpa_sekolah", "display_name": "Pembina", "password": PASSWORD, "role": "INSTRUCTOR"}
    # Sekolah yang tidak ada ditolak; tanpa sekolah boleh (ditempatkan nanti di halaman Pembina/Sekolah).
    assert client.post(P + "/admin/users", headers=admin, json=body | {"school_id": 999}).status_code == 422
    r = client.post(P + "/admin/users", headers=admin, json=body)
    assert r.status_code == 201, r.text
    uid = r.json()["id"]
    pembina = auth("tanpa_sekolah")
    assert client.get(P + "/school/students", headers=pembina).status_code == 403
    a, b = make_school(client, admin, "SD Satu"), make_school(client, admin, "SD Dua")
    r = client.put(P + f"/admin/users/{uid}/schools", headers=admin, json={"school_ids": [a, b]})
    assert r.status_code == 200 and r.json()["school_ids"] == [a, b]
    assert client.get(P + "/school/students", headers=pembina).status_code == 200
    # Lepas dari semua sekolah: kembali tanpa sekolah dan ditolak lagi.
    assert client.put(P + f"/admin/users/{uid}/schools", headers=admin, json={"school_ids": []}).json()["school_ids"] == []
    assert client.get(P + "/school/students", headers=pembina).status_code == 403
    # Pembina tidak bisa menempatkan dirinya sendiri.
    assert client.put(P + f"/admin/users/{uid}/schools", headers=pembina, json={"school_ids": [a]}).status_code == 403


def test_instructor_needs_active_school(client, auth):
    admin = auth("admin")
    # Akun pembina lama tanpa sekolah ditolak di rute sekolah sampai dihubungkan.
    assert client.get(P + "/school/students", headers=auth("teacher")).status_code == 403
    school = make_school(client, admin, "SD Gamma")
    teacher_id = client.get(P + "/users/me", headers=auth("teacher")).json()["id"]
    r = client.patch(P + f"/admin/users/{teacher_id}/school", headers=admin, json={"school_id": school})
    assert r.status_code == 200, r.text
    assert client.get(P + "/school/students", headers=auth("teacher")).status_code == 200


def test_instructor_manages_only_own_school(client, auth):
    admin, a, b, pembina_a, pembina_b = setup(client, auth)
    # Sekolah di luar wewenang ditolak; tanpa school_id siswa masuk sekolah satu-satunya pembina.
    assert client.post(P + "/school/students", headers=pembina_a,
                       json={"display_name": "Siti Aminah", "school_id": b}).status_code == 403
    r = client.post(P + "/school/students", headers=pembina_a, json={"display_name": "Siti Aminah"})
    assert r.status_code == 201, r.text
    student = r.json()
    assert student["username"] == "siti_aminah" and student["temporary_password"]
    login = client.post(P + "/auth/login", json={"username": "siti_aminah", "password": student["temporary_password"]})
    assert login.status_code == 200, login.text
    me = client.get(P + "/users/me", headers={"Authorization": "Bearer " + login.json()["access_token"]}).json()
    assert me["school_id"] == a and me["role"] == "STUDENT"

    sid = student["id"]
    assert [s["id"] for s in client.get(P + "/school/students", headers=pembina_a).json()["items"]] == [sid]
    assert client.get(P + "/school/students", headers=pembina_b).json()["items"] == []
    assert client.get(P + "/school/members", headers=pembina_b).json()["items"] == []
    # Pembina sekolah lain tidak bisa menyentuh siswa ini; 404 agar keberadaannya tidak bocor.
    assert client.post(P + f"/school/students/{sid}/password", headers=pembina_b).status_code == 404
    assert client.patch(P + f"/school/students/{sid}/active", headers=pembina_b, json={"active": False}).status_code == 404
    assert client.patch(P + f"/school/students/{sid}/registration", headers=pembina_b,
                        json={"status": "REJECTED"}).status_code == 404
    # Pembina sekolahnya sendiri boleh, Admin Pusat juga.
    assert client.post(P + f"/school/students/{sid}/password", headers=pembina_a).status_code == 200
    assert client.patch(P + f"/school/students/{sid}/active", headers=admin, json={"active": False}).status_code == 200
    # Pembina tidak bisa menyetel akun staf lewat rute siswa.
    pembina_b_id = client.get(P + "/users/me", headers=pembina_b).json()["id"]
    assert client.post(P + f"/school/students/{pembina_b_id}/password", headers=pembina_a).status_code == 404


def test_instructor_has_no_central_access(client, auth):
    _, _, _, pembina_a, _ = setup(client, auth)
    assert client.get(P + "/admin/members", headers=pembina_a).status_code == 403
    assert client.post(P + "/admin/users", headers=pembina_a, json={
        "username": "naik_pangkat", "display_name": "X", "password": PASSWORD, "role": "ADMIN"}).status_code == 403
    assert client.post(P + "/modules", headers=pembina_a, json={
        "title": "Modul", "description": "Contoh", "level": 1}).status_code == 403
    assert client.post(P + "/schools", headers=pembina_a, json={"name": "SD Baru"}).status_code == 403
    assert client.get(P + "/schools", headers=pembina_a).status_code == 403  # daftar lengkap berisi alamat
    assert client.get(P + "/school/students", headers=auth("reviewer")).status_code == 403


def test_central_admin_must_pick_school(client, auth):
    admin, a, _, _, _ = setup(client, auth)
    assert client.post(P + "/school/students", headers=admin, json={"display_name": "Tanpa Sekolah"}).status_code == 422
    r = client.post(P + "/school/students", headers=admin, json={"display_name": "Budi", "school_id": a})
    assert r.status_code == 201, r.text
    assert len(client.get(P + "/school/students", headers=admin).json()["items"]) == 1
    # Admin Pusat bisa memfilter per sekolah; pembina tidak bisa melihat sekolah lain lewat filter.
    assert client.get(P + f"/school/students?school_id={a + 1}", headers=admin).json()["total"] == 0
    assert client.get(P + f"/school/members?school_id={a}", headers=admin).json()["total"] == 1
    assert client.get(P + f"/school/students?school_id={a}", headers=auth("pembina_b")).status_code == 403


def test_central_admin_assigns_many_schools(client, auth):
    admin, a, b, pembina_a, _ = setup(client, auth)
    client.post(P + "/school/students", headers=admin, json={"display_name": "Budi Beta", "school_id": b})
    uid = client.get(P + "/users/me", headers=pembina_a).json()["id"]
    assert client.get(P + "/school/students", headers=pembina_a).json()["total"] == 0
    r = client.put(P + f"/admin/users/{uid}/schools", headers=admin, json={"school_ids": [a, b]})
    assert r.status_code == 200 and r.json()["school_ids"] == [a, b], r.text
    assert [s["id"] for s in client.get(P + "/school/schools", headers=pembina_a).json()] == [a, b]
    assert client.get(P + "/school/students", headers=pembina_a).json()["total"] == 1
    assert client.get(P + f"/school/students?school_id={a}", headers=pembina_a).json()["total"] == 0
    # Dua sekolah: pembina wajib memilih sekolah tujuan.
    assert client.post(P + "/school/students", headers=pembina_a, json={"display_name": "Cici"}).status_code == 422
    assert client.post(P + "/school/students", headers=pembina_a,
                       json={"display_name": "Cici", "school_id": b}).status_code == 201
    # Satu sekolah dikunci: pembina tetap masuk, hanya melihat sekolah aktif.
    client.patch(P + f"/schools/{a}", headers=admin, json={"active": False})
    assert [s["id"] for s in client.get(P + "/school/schools", headers=pembina_a).json()] == [b]
    assert client.post(P + "/auth/login", json={"username": "pembina_a", "password": PASSWORD}).status_code == 200
    # Cabut sekolah b: kembali hanya sekolah a (yang dikunci) sehingga akses terkunci.
    assert client.put(P + f"/admin/users/{uid}/schools", headers=admin, json={"school_ids": [a]}).status_code == 200
    assert client.get(P + "/school/students", headers=pembina_a).status_code == 401
    assert client.put(P + f"/admin/users/{uid}/schools", headers=admin, json={"school_ids": [999]}).status_code == 422


def test_temporary_password_must_be_changed(client, auth):
    _, _, _, pembina_a, _ = setup(client, auth)
    created = client.post(P + "/school/students", headers=pembina_a, json={"display_name": "Dewi Lestari"}).json()
    token = client.post(P + "/auth/login", json={"username": created["username"],
                                                 "password": created["temporary_password"]}).json()["access_token"]
    student = {"Authorization": "Bearer " + token}
    assert client.get(P + "/users/me", headers=student).json()["must_change_password"] is True
    r = client.post(P + "/users/me/password", headers=student,
                    json={"current_password": created["temporary_password"], "new_password": "password-baru-123"})
    assert r.status_code == 200, r.text
    assert client.get(P + "/users/me", headers=student).json()["must_change_password"] is False


def test_import_is_all_or_nothing(client, auth):
    _, a, _, pembina_a, _ = setup(client, auth)
    upload = lambda rows: client.post(  # noqa: E731
        P + "/school/students/import", headers=pembina_a,
        files={"file": ("siswa.xlsx", xlsx(rows), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
    )
    bad = upload([["Nama", "Username", "Email"], ["Andi", "andi", None], ["X", "andi", "bukan-email"]])
    assert bad.status_code == 422 and "Baris 3" in bad.json()["detail"], bad.text
    assert client.get(P + "/school/students", headers=pembina_a).json()["total"] == 0
    ok = upload([["Nama", "Username", "Email"], ["Andi Saputra", None, None], ["Andi", "andi_saputra", "andi@sekolah.id"],
                 [None, None, None]])
    assert ok.status_code == 201, ok.text
    created = ok.json()["created"]
    # Username yang ditulis tetap dipakai; username otomatis tidak merebutnya.
    assert [c["username"] for c in created] == ["andi_saputra2", "andi_saputra"]
    assert client.get(P + "/school/students", headers=pembina_a).json()["total"] == 2
    assert upload([["Kelas"], ["5A"]]).status_code == 422
    r = client.post(P + "/school/students/import", headers=pembina_a,
                    files={"file": ("siswa.xlsx", b"bukan excel", "application/octet-stream")})
    assert r.status_code == 422


def test_locked_school_blocks_instructor_and_registration(client, auth):
    admin, a, b, pembina_a, pembina_b = setup(client, auth)
    assert {s["id"] for s in client.get(P + "/schools/public").json()} == {1, a, b}  # 1 = sekolah uji default
    r = client.patch(P + f"/schools/{a}", headers=admin, json={"active": False})
    assert r.status_code == 200 and r.json()["active"] is False
    assert client.get(P + "/school/students", headers=pembina_a).status_code == 401
    assert client.get(P + "/school/students", headers=pembina_b).status_code == 200
    login = client.post(P + "/auth/login", json={"username": "pembina_a", "password": PASSWORD})
    assert login.status_code == 403 and "dikunci" in login.json()["detail"]
    assert client.post(P + "/auth/login", json={"username": "pembina_b", "password": PASSWORD}).status_code == 200
    public = [s["id"] for s in client.get(P + "/schools/public").json()]
    assert b in public and a not in public
    r = client.post(P + "/auth/register", json={"username": "siswa_baru", "display_name": "Siswa Baru",
                                                "password": PASSWORD, "school_id": a})
    assert r.status_code == 422
    assert client.patch(P + f"/schools/{a}", headers=pembina_b, json={"active": True}).status_code == 403
