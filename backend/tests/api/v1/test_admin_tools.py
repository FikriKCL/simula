P = "/api/v1"


def _module(client, admin, level):
    m = client.post(P + "/modules", headers=admin, json={"title": f"Level {level}", "description": "Contoh uji", "level": level})
    assert m.status_code == 201, m.text
    mid = m.json()["id"]
    lesson = client.post(P + f"/modules/{mid}/lessons", headers=admin, json={"title": "Pelajaran", "body": "Pengantar pelajaran uji", "position": 1})
    assert lesson.status_code == 201, lesson.text
    return mid, lesson.json()["id"]


def test_delete_level_only_when_draft_and_unused(client, auth):
    admin = auth("admin")
    mid, lid = _module(client, admin, 7)
    assert client.post(P + f"/admin/modules/{mid}/publish", headers=admin).status_code == 200
    assert client.delete(P + f"/admin/modules/{mid}", headers=admin).status_code == 409
    assert client.post(P + f"/admin/modules/{mid}/unpublish", headers=admin).status_code == 200
    assert client.delete(P + f"/admin/modules/{mid}", headers=admin).status_code == 204
    assert client.get(P + f"/modules/{mid}", headers=admin).status_code == 404

    # Level yang sudah punya progres siswa tidak boleh dihapus
    mid2, lid2 = _module(client, admin, 8)
    client.post(P + f"/admin/modules/{mid2}/publish", headers=admin)
    client.post(P + "/auth/register", json={"display_name": "Siswa", "email": "s@example.org", "password": "secure-password-123", "school_id": 1})
    student = {"Authorization": "Bearer " + client.post(P + "/auth/login", json={"username": "s@example.org", "password": "secure-password-123"}).json()["access_token"]}
    assert client.post(P + f"/lessons/{lid2}/complete", headers=student).status_code == 200
    client.post(P + f"/admin/modules/{mid2}/unpublish", headers=admin)
    assert client.delete(P + f"/admin/modules/{mid2}", headers=admin).status_code == 409
    assert client.delete(P + f"/admin/modules/{mid2}", headers=student).status_code == 403


def test_workspace_lists_archived_questions_and_admins(client, auth):
    admin = auth("admin")
    mid, _ = _module(client, admin, 9)
    q = {"prompt": "Soal arsip?", "options": ["Ya", "Tidak"], "correct_index": 0, "explanation": "abc"}
    quiz = client.post(P + f"/modules/{mid}/quizzes", headers=admin, json={"title": "Tes awal", "kind": "PRE", "questions": [q]}).json()
    ws = client.get(P + "/admin/workspace", headers=admin).json()
    qid = next(x["id"] for x in ws["questions"] if x["quiz_id"] == quiz["id"])
    client.patch(P + f"/admin/quizzes/{quiz['id']}/questions/{qid}/active", headers=admin, json={"active": False})
    ws = client.get(P + "/admin/workspace", headers=admin).json()
    assert any(x["id"] == qid for x in ws["archived_questions"]) and not any(x["id"] == qid for x in ws["questions"])
    assert client.patch(P + f"/admin/quizzes/{quiz['id']}/questions/{qid}/active", headers=admin, json={"active": True}).status_code == 200
    assert any(a["username"] == "admin" for a in client.get(P + "/admin/workspace", headers=admin).json()["admins"])


def test_admin_creates_another_admin(client, auth):
    admin = auth("admin")
    r = client.post(P + "/admin/users", headers=admin, json={"username": "pembina_dua", "display_name": "Pembina Dua", "password": "secure-password-123", "role": "ADMIN"})
    assert r.status_code == 201, r.text
    login = client.post(P + "/auth/login", json={"username": "pembina_dua", "password": "secure-password-123"})
    assert login.status_code == 200
    assert client.patch(P + f"/admin/users/{r.json()['id']}/active", headers=admin, json={"active": False}).status_code == 200
    assert client.post(P + "/auth/login", json={"username": "pembina_dua", "password": "secure-password-123"}).status_code == 403  # nonaktif: pesan jelas setelah password benar


def test_certificate_verification_is_public_and_minimal(client):
    assert client.get(P + "/certificates/verify/SIMULA-TIDAKADA").status_code == 404


def test_material_with_student_progress_cannot_be_deleted(client, auth):
    admin = auth("admin")
    mid, lid = _module(client, admin, 9)
    body = {"title": "Materi uji", "kind": "ARTICLE", "body": "Isi materi uji yang cukup panjang."}
    used = client.post(P + f"/admin/lessons/{lid}/materials", headers=admin, json=body | {"position": 1}).json()["id"]
    unused = client.post(P + f"/admin/lessons/{lid}/materials", headers=admin, json=body | {"position": 2}).json()["id"]
    client.post(P + f"/admin/modules/{mid}/publish", headers=admin)
    client.post(P + "/auth/register", json={"display_name": "Siswa", "email": "m@example.org", "password": "secure-password-123", "school_id": 1})
    student = {"Authorization": "Bearer " + client.post(P + "/auth/login", json={"username": "m@example.org", "password": "secure-password-123"}).json()["access_token"]}
    assert client.post(P + f"/materials/{used}/open", headers=student).status_code == 200
    client.post(P + f"/admin/modules/{mid}/unpublish", headers=admin)
    r = client.delete(P + f"/admin/materials/{used}", headers=admin)
    assert r.status_code == 409 and "progres" in r.json()["detail"]
    assert client.delete(P + f"/materials/{used}", headers=admin).status_code == 409
    # Setelah admin mengonfirmasi, materi boleh dihapus.
    assert client.delete(P + f"/admin/materials/{used}?force=true", headers=admin).status_code == 204
    assert client.delete(P + f"/admin/materials/{unused}", headers=admin).status_code == 204
