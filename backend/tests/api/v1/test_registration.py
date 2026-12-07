P = "/api/v1"


def test_register_with_email_only_generates_username_and_can_login(client):
    form = {"display_name": "Siti Aminah", "email": "Siti.Aminah@example.org",
            "password": "secure-password-123", "school_id": 1}
    r = client.post(P + "/auth/register", json=form)
    assert r.status_code == 201, r.text
    assert r.json()["username"] == "siti_aminah"
    assert "password_hash" not in r.text

    # Same e-mail local part on another domain gets a unique suffix.
    other = dict(form, email="siti.aminah@example.com")
    assert client.post(P + "/auth/register", json=other).json()["username"] == "siti_aminah2"

    # Duplicate e-mail is rejected.
    assert client.post(P + "/auth/register", json=form).status_code == 409

    login = client.post(P + "/auth/login",
                        json={"username": "siti.aminah@example.org", "password": "secure-password-123", "school_id": 1})
    assert login.status_code == 200, login.text


def test_register_requires_active_school(client):
    form = {"display_name": "Tanpa Sekolah", "email": "tanpa@example.org", "password": "secure-password-123"}
    assert client.post(P + "/auth/register", json=form).status_code == 422
    assert client.post(P + "/auth/register", json=dict(form, school_id=999)).status_code == 422
    assert client.post(P + "/auth/register", json=dict(form, school_id=1)).status_code == 201


def test_blank_names_are_rejected(client):
    form = {"display_name": "   ", "email": "kosong@example.org", "password": "secure-password-123", "school_id": 1}
    assert client.post(P + "/auth/register", json=form).status_code == 422
    r = client.post(P + "/auth/register", json=dict(form, display_name="  Nama Rapi  "))
    assert r.status_code == 201
    token = client.post(P + "/auth/login", json={"username": "kosong@example.org", "password": "secure-password-123"}).json()["access_token"]
    h = {"Authorization": "Bearer " + token}
    assert client.get(P + "/users/me", headers=h).json()["display_name"] == "Nama Rapi"
    assert client.patch(P + "/users/me", headers=h, json={"display_name": "   "}).status_code == 422


def test_register_needs_email_or_username(client):
    r = client.post(P + "/auth/register",
                    json={"display_name": "Tanpa Email", "password": "secure-password-123", "school_id": 1})
    assert r.status_code == 422


def test_login_is_locked_after_repeated_failures(client):
    from app.api.v1 import auth as auth_api

    auth_api._failures.clear()
    form = {"display_name": "Uji Kunci", "email": "kunci@example.org", "password": "secure-password-123", "school_id": 1}
    assert client.post(P + "/auth/register", json=form).status_code == 201
    bad = {"username": "kunci@example.org", "password": "salah-password-123"}
    for _ in range(auth_api._FAIL_LIMIT):
        assert client.post(P + "/auth/login", json=bad).status_code == 401
    locked = client.post(P + "/auth/login", json=bad)
    assert locked.status_code == 429 and int(locked.headers["retry-after"]) > 0
    # Even the right password waits until the window passes
    assert client.post(P + "/auth/login", json={**bad, "password": form["password"]}).status_code == 429
    auth_api._failures.clear()
    assert client.post(P + "/auth/login", json={**bad, "password": form["password"]}).status_code == 200


def test_refresh_issues_new_token_only_for_valid_session(client):
    form = {"display_name": "Uji Sesi", "email": "sesi@example.org", "password": "secure-password-123", "school_id": 1}
    client.post(P + "/auth/register", json=form)
    token = client.post(P + "/auth/login", json={"username": "sesi@example.org", "password": form["password"]}).json()["access_token"]
    fresh = client.post(P + "/auth/refresh", headers={"Authorization": f"Bearer {token}"})
    assert fresh.status_code == 200 and fresh.json()["access_token"]
    assert client.post(P + "/auth/refresh").status_code == 401
    assert client.post(P + "/auth/refresh", headers={"Authorization": "Bearer rusak"}).status_code == 401


def test_admin_resets_student_password(client, auth):
    form = {"display_name": "Lupa Sandi", "email": "lupa@example.org", "password": "secure-password-123", "school_id": 1}
    uid = client.post(P + "/auth/register", json=form).json()["id"]
    student = {"Authorization": f'Bearer {client.post(P + "/auth/login", json={"username": "lupa@example.org", "password": form["password"]}).json()["access_token"]}'}
    assert client.post(P + f"/admin/users/{uid}/password", headers=student).status_code == 403
    temp = client.post(P + f"/admin/users/{uid}/password", headers=auth("admin")).json()["temporary_password"]
    assert len(temp) >= 10
    assert client.post(P + "/auth/login", json={"username": "lupa@example.org", "password": form["password"]}).status_code == 401
    assert client.post(P + "/auth/login", json={"username": "lupa@example.org", "password": temp}).status_code == 200


def test_user_changes_own_password(client):
    form = {"display_name": "Ganti Sandi", "email": "ganti@example.org", "password": "secure-password-123", "school_id": 1}
    client.post(P + "/auth/register", json=form)
    h = {"Authorization": "Bearer " + client.post(P + "/auth/login", json={"username": "ganti@example.org", "password": form["password"]}).json()["access_token"]}
    assert client.post(P + "/users/me/password", headers=h, json={"current_password": "salah-sekali-1", "new_password": "password-baru-123"}).status_code == 400
    assert client.post(P + "/users/me/password", headers=h, json={"current_password": form["password"], "new_password": "pendek"}).status_code == 422
    assert client.post(P + "/users/me/password", headers=h, json={"current_password": form["password"], "new_password": "password-baru-123"}).status_code == 200
    assert client.post(P + "/auth/login", json={"username": "ganti@example.org", "password": "password-baru-123"}).status_code == 200
