@echo off
rem Simpan konten belajar (tanpa akun, progres, atau sertifikat) ke folder konten\ supaya ikut git.
rem Jalankan di komputer yang kontennya paling lengkap, lalu commit folder konten\.
setlocal
cd /d "%~dp0"
echo Mengekspor konten SIMULA ke folder konten\ ...
docker compose up -d --wait || goto gagal
docker compose exec -T -e PGPASSWORD=simula_dev_password db pg_dump -U simula --data-only --disable-triggers --no-owner --no-privileges -t "\"Topic\"" -t "\"Module\"" -t "\"Lesson\"" -t "\"Material\"" -t "\"Quiz\"" -t "\"Question\"" -t "\"Badge\"" -f /tmp/konten.sql simula || goto gagal
docker compose cp db:/tmp/konten.sql konten\konten.sql || goto gagal
if exist konten\berkas rmdir /s /q konten\berkas
docker compose cp api:/data/uploads konten\berkas || goto gagal
echo.
echo Selesai. Commit folder konten\ supaya komputer lain mendapat konten ini lewat git pull.
pause
exit /b 0

:gagal
echo.
echo Gagal. Pastikan Docker Desktop sudah menyala, lalu coba lagi.
pause
exit /b 1
