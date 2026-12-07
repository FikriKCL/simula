"""Template sertifikat unggahan Admin Pusat: nama siswa ditulis di atas gambar template."""

from io import BytesIO

from PIL import Image

P = "/api/v1"


def png(width, height):
    data = BytesIO()
    Image.new("RGB", (width, height), "white").save(data, "PNG")
    return data.getvalue()


def test_template_upload_settings_preview_and_reset(client, auth, tmp_path, monkeypatch):
    monkeypatch.setattr("app.services.certificate_template.upload_root", lambda: tmp_path)
    admin = auth("admin")
    assert client.get(P + "/admin/certificate-template", headers=admin).json()["template"] is False
    assert client.get(P + "/admin/certificate-template", headers=auth("reviewer")).status_code == 403
    tall = client.post(P + "/admin/certificate-template", headers=admin, files={"file": ("t.png", png(100, 200), "image/png")})
    assert tall.status_code == 422
    fake = client.post(P + "/admin/certificate-template", headers=admin, files={"file": ("t.png", b"<svg/>", "image/png")})
    assert fake.status_code == 422
    r = client.post(P + "/admin/certificate-template", headers=admin, files={"file": ("t.png", png(1200, 850), "image/png")})
    assert r.status_code == 200 and r.json()["template"] is True, r.text
    r = client.put(P + "/admin/certificate-template/settings", headers=admin,
                   json={"name_y": 50, "font_size": 40, "color": "#112233", "show_details": False})
    assert r.status_code == 200 and r.json()["settings"]["font_size"] == 40
    assert client.put(P + "/admin/certificate-template/settings", headers=admin,
                      json={"name_y": 50, "font_size": 40, "color": "red", "show_details": False}).status_code == 422
    preview = client.get(P + "/admin/certificate-template/preview", headers=admin)
    assert preview.status_code == 200 and preview.content.startswith(b"%PDF-")
    assert client.delete(P + "/admin/certificate-template", headers=admin).json()["template"] is False
    # Tanpa template kembali ke desain bawaan.
    assert client.get(P + "/admin/certificate-template/preview", headers=admin).content.startswith(b"%PDF-")
