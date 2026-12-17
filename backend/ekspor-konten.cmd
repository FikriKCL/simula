@echo off
rem Simpan konten belajar (tanpa akun, progres, sertifikat, dan data uji di konten\data-uji.sql)
rem ke folder konten\ supaya ikut git. Jalankan di komputer yang kontennya paling lengkap, lalu commit konten\.
setlocal
cd /d "%~dp0"
set PG=docker compose exec -T -e PGPASSWORD=simula_dev_password db
set TABLES=-t "\"Topic\"" -t "\"Module\"" -t "\"Lesson\"" -t "\"Material\"" -t "\"Quiz\"" -t "\"Question\"" -t "\"Badge\""
echo Mengekspor konten SIMULA ke folder konten\ ...
docker compose up -d --wait || goto gagal
rem Data uji dibuang di salinan sementara (simula_ekspor); database asli tidak diubah.
%PG% dropdb -U simula --if-exists simula_ekspor || goto gagal
%PG% createdb -U simula simula_ekspor || goto gagal
%PG% sh -c "pg_dump -U simula simula | psql -q -v ON_ERROR_STOP=1 -U simula -d simula_ekspor > /dev/null" || goto gagal_salinan
docker compose cp konten\data-uji.sql db:/tmp/data-uji.sql || goto gagal_salinan
%PG% psql -q -U simula -d simula_ekspor -f /tmp/data-uji.sql || goto gagal_salinan
%PG% pg_dump -U simula --data-only --disable-triggers --no-owner --no-privileges %TABLES% -f /tmp/konten.sql simula_ekspor || goto gagal_salinan
%PG% dropdb -U simula simula_ekspor
docker compose cp db:/tmp/konten.sql konten\konten.sql || goto gagal
if exist konten\berkas rmdir /s /q konten\berkas
docker compose cp api:/data/uploads konten\berkas || goto gagal
echo.
echo Selesai. Commit folder konten\ supaya komputer lain mendapat konten ini lewat git pull.
pause
exit /b 0

:gagal_salinan
%PG% dropdb -U simula --if-exists simula_ekspor
:gagal
echo.
echo Gagal. Pastikan Docker Desktop sudah menyala, lalu coba lagi.
pause
exit /b 1
