"""Sertifikat harus disetujui Admin Pusat; pembina dan reviewer tidak boleh menyetujui."""

P = "/api/v1"
PASSWORD = "secure-password-123"


def passed_post_test(client, auth):
    """Admin membuat modul + kuis POST, siswa sekolah baru lulus. Kembalikan (siswa, kuis, sertifikat, sekolah)."""
    admin = auth("admin")
    school = client.post(P + "/schools", headers=admin, json={"name": "SD Sertifikat"}).json()["id"]
    module = client.post(P + "/modules", headers=admin,
                         json={"title": "Modul Sertifikat", "description": "Materi uji sertifikat", "level": 1}).json()["id"]
    lesson = client.post(P + f"/modules/{module}/lessons", headers=admin,
                         json={"title": "Pelajaran", "body": "Materi PMR untuk menguji sertifikat.", "position": 1}).json()["id"]
    quiz = client.post(P + f"/modules/{module}/quizzes", headers=admin, json={
        "title": "Tes akhir", "kind": "POST",
        "questions": [{"prompt": "Pilih Benar", "options": ["Benar", "Salah"], "correct_index": 0,
                       "explanation": "Jawabannya Benar."}]}).json()["id"]
    assert client.post(P + f"/modules/{module}/submit-review", headers=admin).status_code == 200
    assert client.post(P + f"/modules/{module}/review", headers=auth("reviewer"),
                       json={"approved": True, "note": "Disetujui untuk pengujian."}).status_code == 200
    created = client.post(P + "/school/students", headers=admin,
                          json={"display_name": "Raka Lulus", "school_id": school}).json()
    token = client.post(P + "/auth/login", json={"username": created["username"],
                                                 "password": created["temporary_password"]}).json()["access_token"]
    student = {"Authorization": "Bearer " + token}
    assert client.post(P + f"/lessons/{lesson}/complete", headers=student).status_code == 200
    question = client.get(P + f"/quizzes/{quiz}", headers=student).json()["questions"][0]["id"]
    r = client.post(P + f"/quizzes/{quiz}/attempts", headers=student, json={"answers": {str(question): 0}})
    assert r.status_code == 201, r.text
    assert r.json()["certificate_status"] == "PENDING"
    return student, (quiz, question), r.json()["certificate_id"], school


def test_pending_certificate_is_not_valid_yet(client, auth):
    student, _, cid, _ = passed_post_test(client, auth)
    mine = client.get(P + "/certificates", headers=student).json()
    assert mine[0]["status"] == "PENDING"
    assert client.get(P + f"/certificates/{cid}/download", headers=student).status_code == 409
    code = mine[0]["code"]
    assert client.get(P + f"/certificates/verify/{code}").status_code == 404
    assert client.get(P + "/admin/overview", headers=auth("admin")).json()["pending_certificates"] == 1

    assert client.patch(P + f"/admin/certificates/{cid}", headers=auth("admin"),
                        json={"status": "APPROVED"}).status_code == 200
    assert client.get(P + f"/certificates/{cid}/download", headers=student).status_code == 200
    verified = client.get(P + f"/certificates/verify/{code}").json()
    assert verified["code"] == code and "status" not in verified and "user_id" not in verified


def test_only_central_admin_can_decide(client, auth):
    _, _, cid, school = passed_post_test(client, auth)
    admin = auth("admin")
    client.post(P + "/admin/users", headers=admin, json={
        "username": "pembina_cert", "display_name": "Pembina", "password": PASSWORD,
        "role": "INSTRUCTOR", "school_id": school})
    for who in ("pembina_cert", "reviewer"):
        headers = auth(who)
        assert client.patch(P + f"/admin/certificates/{cid}", headers=headers, json={"status": "APPROVED"}).status_code == 403
        assert client.post(P + "/admin/certificates/approve", headers=headers, json={"ids": [cid]}).status_code == 403
        assert client.get(P + "/admin/certificates", headers=headers).status_code == 403


def test_rejection_needs_reason_and_repass_requeues(client, auth):
    student, (quiz, question), cid, _ = passed_post_test(client, auth)
    admin = auth("admin")
    assert client.patch(P + f"/admin/certificates/{cid}", headers=admin, json={"status": "REJECTED"}).status_code == 422
    r = client.patch(P + f"/admin/certificates/{cid}", headers=admin,
                     json={"status": "REJECTED", "note": "Nama tidak sesuai data sekolah"})
    assert r.status_code == 200 and r.json()["reviewed_by"] is not None
    download = client.get(P + f"/certificates/{cid}/download", headers=student)
    assert download.status_code == 409 and "Nama tidak sesuai" in download.json()["detail"]
    # Lulus lagi: sertifikat yang sama kembali ke antrean, catatan lama dihapus.
    again = client.post(P + f"/quizzes/{quiz}/attempts", headers=student, json={"answers": {str(question): 0}})
    assert again.status_code == 201 and again.json()["certificate_id"] == cid
    mine = client.get(P + "/certificates", headers=student).json()[0]
    assert mine["status"] == "PENDING" and mine["note"] is None


def test_queue_filters_and_bulk_approve(client, auth):
    _, _, cid, school = passed_post_test(client, auth)
    admin = auth("admin")
    pending = client.get(P + f"/admin/certificates?status=PENDING&school_id={school}", headers=admin).json()
    assert pending["total"] == 1 and pending["items"][0]["school_name"] == "SD Sertifikat"
    assert client.get(P + f"/admin/certificates?school_id={school + 999}", headers=admin).json()["total"] == 0
    r = client.post(P + "/admin/certificates/approve", headers=admin, json={"ids": [cid, cid + 999]})
    assert r.status_code == 200 and r.json()["approved"] == [cid]
    # Yang sudah disetujui tidak diproses ulang.
    assert client.post(P + "/admin/certificates/approve", headers=admin, json={"ids": [cid]}).json()["approved"] == []
    assert client.get(P + "/admin/certificates?status=PENDING", headers=admin).json()["total"] == 0


def test_pdf_uses_account_name_and_only_admin_issues_or_revokes(client, auth):
    import pymupdf

    student, _, cid, school = passed_post_test(client, auth)
    admin = auth("admin")
    client.post(P + "/admin/users", headers=admin, json={
        "username": "pembina_pdf", "display_name": "Pembina", "password": PASSWORD,
        "role": "INSTRUCTOR", "school_id": school})
    # Admin Pusat bisa memeriksa PDF sebelum menyetujui; pembina tidak.
    preview = client.get(P + f"/admin/certificates/{cid}/pdf", headers=admin)
    assert preview.status_code == 200 and preview.headers["content-type"] == "application/pdf"
    assert client.get(P + f"/admin/certificates/{cid}/pdf", headers=auth("pembina_pdf")).status_code == 403

    assert client.patch(P + f"/admin/certificates/{cid}", headers=admin, json={"status": "APPROVED"}).status_code == 200
    pdf = client.get(P + f"/certificates/{cid}/download", headers=student)
    text = pymupdf.open(stream=pdf.content, filetype="pdf")[0].get_text()
    assert "Raka Lulus" in text and "Disetujui oleh" in text and "admin" in text

    # Dicabut Admin Pusat: siswa tidak bisa mengunduh lagi.
    assert client.patch(P + f"/admin/certificates/{cid}", headers=admin,
                        json={"status": "REJECTED", "note": "Dicabut untuk uji"}).status_code == 200
    assert client.get(P + f"/certificates/{cid}/download", headers=student).status_code == 409
