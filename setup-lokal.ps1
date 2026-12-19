# Pasang SIMULA di komputer ini dari nol: .env, Docker, admin pertama, konten belajar, lalu web.
# Jalankan dari folder simula:  .\setup-lokal.cmd
# Butuh: Docker Desktop (menyala) dan Node.js 22. Aman dijalankan ulang.

$backend = Join-Path $PSScriptRoot 'backend'
$frontend = Join-Path $PSScriptRoot 'frontend'
$pg = @('-T', '-e', 'PGPASSWORD=simula_dev_password', 'db')

function Stop-Setup($message) {
  Write-Host "`nGagal: $message" -ForegroundColor Red
  exit 1
}

function Assert-Ok($step) {
  if ($LASTEXITCODE -ne 0) { Stop-Setup "$step (kode $LASTEXITCODE)." }
}

function Write-Step($text) {
  Write-Host "`n== $text" -ForegroundColor Cyan
}

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) { Stop-Setup 'Docker belum terpasang. Pasang Docker Desktop dulu.' }
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) { Stop-Setup 'Node.js belum terpasang. Pasang Node.js 22 dulu.' }
cmd /c "docker info >nul 2>&1"
if ($LASTEXITCODE -ne 0) { Stop-Setup 'Docker Desktop belum menyala. Buka Docker Desktop, tunggu sampai siap, lalu ulangi.' }

Set-Location $backend
if (-not (Test-Path .env)) {
  Write-Step 'Membuat backend\.env'
  $bytes = New-Object byte[] 48
  [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
  $secret = [Convert]::ToBase64String($bytes)
  $lines = Get-Content .env.example | ForEach-Object {
    if ($_ -like 'JWT_SECRET=*') { "JWT_SECRET=$secret" }
    elseif ($_ -like 'ADMIN_PASSWORD=*') { 'ADMIN_PASSWORD=' }  # kosong: password admin ditanyakan di langkah berikut
    else { $_ }
  }
  # Tanpa BOM: BOM merusak nama variabel pertama saat dibaca docker compose.
  [IO.File]::WriteAllLines((Join-Path $backend '.env'), [string[]]$lines, (New-Object Text.UTF8Encoding $false))
  Write-Host 'Chatbot butuh GEMINI_API_KEY: isi di backend\.env bila diperlukan, lalu jalankan setup ini lagi.'
}

Write-Step 'Menyalakan database dan API (pertama kali bisa beberapa menit)'
docker compose up -d --build --wait
Assert-Ok 'Menyalakan Docker'

Write-Step 'Akun Admin Pusat (username: admin)'
docker compose exec api python -m app.bootstrap
Assert-Ok 'Membuat admin'

Write-Step 'Konten belajar (level, materi, komik, soal)'
$modules = ('SELECT count(*) FROM "Module";' | docker compose exec @pg psql -U simula -d simula -tA | Out-String).Trim()
Assert-Ok 'Memeriksa konten'
$load = $true
if ($modules -ne '0') {
  Write-Host "Database ini sudah punya $modules level."
  $answer = Read-Host 'Ganti dengan konten dari repo? Progres belajar dan sertifikat siswa di komputer ini ikut terhapus. (y/N)'
  $load = $answer -match '^[yY]'
}
if ($load) {
  docker compose cp konten\konten.sql db:/tmp/konten.sql
  Assert-Ok 'Menyalin konten.sql'
  docker compose cp konten\muat-konten.sql db:/tmp/muat-konten.sql
  Assert-Ok 'Menyalin muat-konten.sql'
  docker compose exec @pg psql -U simula -d simula -q -f /tmp/muat-konten.sql
  Assert-Ok 'Memuat konten'
  docker compose cp konten\berkas\. api:/data/uploads
  Assert-Ok 'Menyalin file komik dan modul'
  docker compose exec -T -u root api chmod -R a+rX /data/uploads
  Assert-Ok 'Mengatur izin file'
  Write-Host 'Konten dimuat.'
} else {
  Write-Host 'Konten tidak diubah.'
}

Write-Step 'Menyiapkan web'
Set-Location $frontend
# Cek program next, bukan foldernya saja: node_modules yang terpasang setengah tetap ada tapi tidak bisa build
if (-not (Test-Path node_modules\.bin\next.cmd)) {
  npm ci
  Assert-Ok 'npm ci'
}
npm run build
Assert-Ok 'npm run build'

Write-Step 'Web menyala di http://localhost:3000 (tutup jendela ini atau tekan Ctrl+C untuk berhenti)'
Write-Host 'Peserta: http://localhost:3000/login   Admin: http://localhost:3000/admin/login'
Write-Host 'Lain kali cukup jalankan dari folder simula\frontend:  npm run start'
npm run start
