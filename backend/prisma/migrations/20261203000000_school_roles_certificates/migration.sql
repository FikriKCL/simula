-- Admin bertingkat: Admin Pusat (ADMIN) dan Admin Cabang/pembina (INSTRUCTOR) per sekolah.

-- Sekolah: kota opsional, status aktif (mengunci semua pembina satu sekolah), waktu dibuat.
ALTER TABLE "School" ADD COLUMN city TEXT;
ALTER TABLE "School" ADD COLUMN active BOOLEAN NOT NULL DEFAULT true;
ALTER TABLE "School" ADD COLUMN created_at TIMESTAMPTZ(6) NOT NULL DEFAULT now();

-- Sertifikat baru menunggu persetujuan Admin Pusat.
ALTER TABLE "Certificate" ADD COLUMN status TEXT NOT NULL DEFAULT 'PENDING';
ALTER TABLE "Certificate" ADD CONSTRAINT "Certificate_status_check" CHECK (status IN ('PENDING','APPROVED','REJECTED'));
ALTER TABLE "Certificate" ADD COLUMN reviewed_by INTEGER;
ALTER TABLE "Certificate" ADD COLUMN reviewed_at TIMESTAMPTZ(6);
ALTER TABLE "Certificate" ADD COLUMN note TEXT;
ALTER TABLE "Certificate" ADD CONSTRAINT "Certificate_reviewed_by_fkey"
  FOREIGN KEY (reviewed_by) REFERENCES "User"(id) ON DELETE SET NULL ON UPDATE CASCADE;
CREATE INDEX "Certificate_status_idx" ON "Certificate"(status);
CREATE INDEX "Certificate_reviewed_by_idx" ON "Certificate"(reviewed_by);

-- Sertifikat yang sudah terbit sebelum aturan ini tetap berlaku.
UPDATE "Certificate" SET status = 'APPROVED', reviewed_at = issued_at;
