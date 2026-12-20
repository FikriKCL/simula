"""Laporan ringkasan dan ekspor Excel: pembina hanya sekolahnya, Admin Pusat semua sekolah."""

from io import BytesIO

from openpyxl import load_workbook

P = "/api/v1"
PASSWORD = "secure-password-123"


def setup(client, auth):
    admin = auth("admin")
    a = client.post(P + "/schools", headers=admin, json={"name": "SD Alpha", "city": "Bandung"}).json()["id"]
    b = client.post(P + "/schools", headers=admin, json={"name": "SD Beta"}).json()["id"]
    client.post(P + "/admin/users", headers=admin, json={
        "username": "pembina_a", "display_name": "Pembina A", "password": PASSWORD,
        "role": "INSTRUCTOR", "school_id": a})
    for name, school in (("Siswa Alpha", a), ("=HYPERLINK(\"http://x\",\"klik\")", a), ("Siswa Beta", b)):
        r = client.post(P + "/school/students", headers=admin, json={"display_name": name, "school_id": school})
        assert r.status_code == 201, r.text
    return admin, a, b, auth("pembina_a")


def pass_post_test(client, auth, school):
    """Siswa baru di `school` lulus kuis POST sehingga punya sertifikat PENDING."""
    admin = auth("admin")
    module = client.post(P + "/modules", headers=admin,
                         json={"title": "Modul Laporan", "description": "Materi uji laporan", "level": 1}).json()["id"]
    lesson = client.post(P + f"/modules/{module}/lessons", headers=admin,
                         json={"title": "Pelajaran", "body": "Materi PMR untuk menguji laporan.", "position": 1}).json()["id"]
    quiz = client.post(P + f"/modules/{module}/quizzes", headers=admin, json={
        "title": "Tes akhir", "kind": "POST",
        "questions": [{"prompt": "Pilih Benar", "options": ["Benar", "Salah"], "correct_index": 0,
                       "explanation": "Jawabannya Benar."}]}).json()["id"]
    client.post(P + f"/modules/{module}/submit-review", headers=admin)
    client.post(P + f"/modules/{module}/review", headers=auth("reviewer"), json={"approved": True, "note": "Disetujui."})
    created = client.post(P + "/school/students", headers=admin,
                          json={"display_name": "Lulus Alpha", "school_id": school}).json()
    token = client.post(P + "/auth/login", json={"username": created["username"],
                                                 "password": created["temporary_password"]}).json()["access_token"]
    student = {"Authorization": "Bearer " + token}
    client.post(P + f"/lessons/{lesson}/complete", headers=student)
    question = client.get(P + f"/quizzes/{quiz}", headers=student).json()["questions"][0]["id"]
    r = client.post(P + f"/quizzes/{quiz}/attempts", headers=student, json={"answers": {str(question): 0}})
    assert r.status_code == 201 and r.json()["certificate_status"] == "PENDING", r.text


def test_summary_is_scoped_by_role(client, auth):
    admin, a, b, pembina = setup(client, auth)
    # Pembina: sekolah lain ditolak; tanpa filter selalu sekolahnya sendiri.
    assert client.get(P + f"/reports/summary?school_id={b}", headers=pembina).status_code == 403
    mine = client.get(P + "/reports/summary", headers=pembina).json()
    assert [s["school_id"] for s in mine["schools"]] == [a]
    assert mine["totals"]["students"] == 2 and mine["schools"][0]["instructors"] == 1

    everything = client.get(P + "/reports/summary", headers=admin).json()
    assert {s["school_id"] for s in everything["schools"]} == {1, a, b}  # 1 = sekolah uji default
    assert everything["totals"]["students"] == 3
    only_b = client.get(P + f"/reports/summary?school_id={b}", headers=admin).json()
    assert [s["school_name"] for s in only_b["schools"]] == ["SD Beta"] and only_b["totals"]["students"] == 1
    assert client.get(P + f"/reports/summary?school_id={b + 999}", headers=admin).status_code == 404

    assert client.get(P + "/reports/summary", headers=auth("reviewer")).status_code == 403
    assert client.get(P + "/reports/export.xlsx", headers=auth("reviewer")).status_code == 403


def test_export_has_three_sheets_and_safe_cells(client, auth):
    _, a, b, pembina = setup(client, auth)
    pass_post_test(client, auth, a)
    assert client.get(P + f"/reports/export.xlsx?school_id={b}", headers=pembina).status_code == 403
    r = client.get(P + "/reports/export.xlsx", headers=pembina)
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    assert 'filename="laporan-simula-' in r.headers["content-disposition"]
    book = load_workbook(BytesIO(r.content))
    assert book.sheetnames == ["Ringkasan Sekolah", "Siswa", "Sertifikat"]
    assert all(sheet.auto_filter.ref and sheet.auto_filter.ref.startswith("A1:") for sheet in book)

    schools = list(book["Ringkasan Sekolah"].iter_rows(min_row=2, values_only=True))
    assert [row[0] for row in schools] == ["SD Alpha"]
    assert schools[0][10] == 1  # satu sertifikat menunggu persetujuan

    students = book["Siswa"]
    names = [row[0] for row in students.iter_rows(min_row=2, values_only=True)]
    assert "Siswa Beta" not in names and "Siswa Alpha" in names and len(names) == 3
    # Nama yang mirip rumus tetap disimpan sebagai teks, bukan rumus.
    risky = next(c for c in students["A"] if isinstance(c.value, str) and c.value.startswith("="))
    assert risky.data_type == "s"

    certs = list(book["Sertifikat"].iter_rows(min_row=2, values_only=True))
    assert len(certs) == 1 and certs[0][1] == "Lulus Alpha" and certs[0][7] == "Menunggu"
    assert certs[0][0].startswith("SIMULA-")
