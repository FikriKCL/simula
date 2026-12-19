-- Soal urutkan/cocokkan boleh sampai 7 pilihan (misalnya 7 Prinsip Dasar Gerakan).
-- "Question_options_check1" adalah nama otomatis CHECK (jsonb_array_length(options) BETWEEN 2 AND 6) dari migrasi init.
ALTER TABLE "Question" DROP CONSTRAINT IF EXISTS "Question_options_check1";
ALTER TABLE "Question" ADD CONSTRAINT "Question_options_count_check" CHECK (jsonb_array_length(options) BETWEEN 2 AND 7);
