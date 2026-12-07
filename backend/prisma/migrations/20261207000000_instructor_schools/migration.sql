-- Pembina boleh mengelola lebih dari satu sekolah (diatur Admin Pusat).
CREATE TABLE "InstructorSchool" (
    "user_id" INTEGER NOT NULL,
    "school_id" INTEGER NOT NULL,
    CONSTRAINT "InstructorSchool_pkey" PRIMARY KEY ("user_id", "school_id")
);
CREATE INDEX "InstructorSchool_school_id_idx" ON "InstructorSchool"("school_id");
ALTER TABLE "InstructorSchool" ADD CONSTRAINT "InstructorSchool_user_id_fkey" FOREIGN KEY ("user_id") REFERENCES "User"("id") ON DELETE CASCADE ON UPDATE CASCADE;
ALTER TABLE "InstructorSchool" ADD CONSTRAINT "InstructorSchool_school_id_fkey" FOREIGN KEY ("school_id") REFERENCES "School"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- Password sementara (buatan admin/pembina) wajib diganti saat masuk.
ALTER TABLE "User" ADD COLUMN "must_change_password" BOOLEAN NOT NULL DEFAULT false;
