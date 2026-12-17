-- Ganti seluruh konten belajar (topik, level, materi, komik, kuis, soal, lencana) dengan isi konten.sql.
-- Dipanggil setup-lokal.ps1. Akun tidak ikut; progres belajar yang menempel ke konten lama ikut terhapus (CASCADE).
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
TRUNCATE public."Topic", public."Module", public."Lesson", public."Material", public."Quiz", public."Question", public."Badge" RESTART IDENTITY CASCADE;
\o /dev/null
\i /tmp/konten.sql
\o
-- konten.sql mengosongkan search_path, jadi nama tabel ditulis lengkap.
-- Pembuat level di komputer asal tidak ada di sini: pindahkan ke Admin Pusat pertama.
-- Bila belum ada admin, created_by NULL melanggar NOT NULL dan seluruh pemuatan dibatalkan.
UPDATE public."Module" SET created_by = (SELECT min(id) FROM public."User" WHERE role = 'ADMIN'), reviewed_by = NULL;
COMMIT;
