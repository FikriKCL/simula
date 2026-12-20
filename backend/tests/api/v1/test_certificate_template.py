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
    assert r.json()["warning"] is None  # 1200x850 ~ rasio A4
    wide = client.post(P + "/admin/certificate-template", headers=admin, files={"file": ("t.png", png(1200, 600), "image/png")})
    assert "bukan A4" in wide.json()["warning"]  # 2:1 dipasang utuh, tidak ditarik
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


def test_template_accepts_pdf_and_explains_word(client, auth, tmp_path, monkeypatch):
    import pymupdf

    monkeypatch.setattr("app.services.certificate_template.upload_root", lambda: tmp_path)
    admin = auth("admin")
    doc = pymupdf.open()
    doc.new_page(width=842, height=595).insert_text((72, 72), "Desain sertifikat")
    r = client.post(P + "/admin/certificate-template", headers=admin,
                    files={"file": ("desain.pdf", doc.tobytes(), "application/pdf")})
    assert r.status_code == 200 and r.json()["template"] is True, r.text
    assert r.json()["warning"] is None  # 842x595 = rasio A4
    with Image.open(tmp_path / "sertifikat" / "template.png") as image:
        assert image.width > image.height >= 2000  # dirender tajam untuk dicetak
    broken = client.post(P + "/admin/certificate-template", headers=admin,
                         files={"file": ("rusak.pdf", b"%PDF-1.7 rusak", "application/pdf")})
    assert broken.status_code == 422
    word = client.post(P + "/admin/certificate-template", headers=admin,
                       files={"file": ("desain.docx", b"PK\x03\x04isi", "application/octet-stream")})
    assert word.status_code == 422 and "PDF" in word.json()["detail"]
