# Akun siap pakai (database lokal `simula`)

Daftar ini hanya untuk pengembangan di komputer sendiri. Password tidak ditulis di sini.

| Username | Nama | Role | Sekolah | Halaman masuk |
|---|---|---|---|---|
| `admin` | Administrator | Admin Pusat | - | `/admin/login` |
| `admin2` | Administrator | Admin Pusat | - | `/admin/login` |
| `demo_teacher` | Pengajar Demo | Pembina (Admin Cabang) | SD SIMULA Demo | `/admin/login` |
| `demo_student` | Raka Demo | Siswa | SD SIMULA Demo | `/login` |

Semua akun aktif dan pendaftarannya sudah disetujui.

## Password

- **`admin`, `admin2`**: password yang kamu ketik saat `python -m app.bootstrap` (langkah admin di `setup-lokal.ps1`).
- **`demo_teacher`, `demo_student`**: nilai `DEMO_PASSWORD` di `backend/.env` (sama dengan contoh di `backend/.env.example`). Seed berikutnya juga memakai nilai ini.

## Lupa password akun demo?

- **Admin Pusat**: menu **Pendaftaran**, tombol **Reset password** di akun yang sudah diterima (bisa untuk `demo_teacher` dan `demo_student`).
- **Pembina**: menu **Siswa**, tombol **Reset password** (hanya siswa di sekolahnya).

Password sementara ditampilkan sekali; salin sebelum ditutup. Saat akun itu masuk, ia diminta membuat password baru.
