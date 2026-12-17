-- Data uji yang TIDAK ikut ke konten.sql (semacam .gitignore untuk isi database).
-- ekspor-konten.cmd menjalankan file ini pada salinan sementara database, bukan database asli.
-- Tambahkan baris DELETE bila ada data uji baru.
\set ON_ERROR_STOP on
-- Riwayat belajar tidak diekspor; dikosongkan dulu supaya kuis uji bisa dihapus (FK RESTRICT).
TRUNCATE "Attempt", "QuizRun", "Certificate", "Progress", "MaterialProgress", "UserBadge" CASCADE;

-- Materi contoh untuk menguji pembaca komik dan pemutar video.
DELETE FROM "Material" WHERE title ILIKE '%Contoh Uji%';

-- Level draf hasil uji end-to-end, beserta pelajaran, materi, kuis, soal, dan lencananya.
DELETE FROM "Quiz" WHERE module_id IN (SELECT id FROM "Module" WHERE title ILIKE '%Uji E2E%');
DELETE FROM "Module" WHERE title ILIKE '%Uji E2E%';
