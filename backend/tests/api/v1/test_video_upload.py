"""Unggah video lokal Admin Pusat: MP4/WebM dikenali dari isi berkas, lalu dipakai sebagai materi VIDEO."""

P = "/api/v1/admin/uploads/videos"
MP4 = b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 64
WEBM = b"\x1a\x45\xdf\xa3" + b"\x00" * 64


def test_video_upload_accepts_mp4_webm_and_rejects_others(client, auth, tmp_path, monkeypatch):
    monkeypatch.setattr("app.api.v1.administration.upload_root", lambda: tmp_path)
    admin = auth("admin")
    r = client.post(P, headers=admin, files={"file": ("klip.mp4", MP4, "video/mp4")})
    assert r.status_code == 201, r.text
    path = r.json()["path"]
    assert path.startswith("/uploads/video/") and path.endswith(".mp4")
    assert (tmp_path / "video" / path.rsplit("/", 1)[1]).read_bytes() == MP4
    assert client.post(P, headers=admin, files={"file": ("k.webm", WEBM, "video/webm")}).json()["path"].endswith(".webm")
    fake = client.post(P, headers=admin, files={"file": ("virus.mp4", b"<script>x</script>" * 4, "video/mp4")})
    assert fake.status_code == 422
    assert client.post(P, headers=auth("reviewer"), files={"file": ("k.mp4", MP4, "video/mp4")}).status_code == 403


def test_video_upload_size_limit_leaves_no_file(client, auth, tmp_path, monkeypatch):
    monkeypatch.setattr("app.api.v1.administration.upload_root", lambda: tmp_path)
    monkeypatch.setattr("app.api.v1.administration.VIDEO_MAX", 100)
    r = client.post(P, headers=auth("admin"), files={"file": ("besar.mp4", MP4 + b"\x00" * 200, "video/mp4")})
    assert r.status_code == 413
    assert not list((tmp_path / "video").iterdir())
