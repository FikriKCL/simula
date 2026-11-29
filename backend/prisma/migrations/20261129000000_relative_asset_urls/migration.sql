-- Aset lokal disimpan relatif (/uploads/..., /static/...) agar tetap jalan di host mana pun.
-- Hanya mengganti awalan host pengembangan lokal; URL eksternal tidak disentuh.
UPDATE "Material" SET url = regexp_replace(url, '^https?://(localhost|127\.0\.0\.1):8000(?=/(uploads|static)/)', '')
  WHERE url ~ '^https?://(localhost|127\.0\.0\.1):8000/(uploads|static)/';
UPDATE "Material" SET thumbnail_url = regexp_replace(thumbnail_url, '^https?://(localhost|127\.0\.0\.1):8000(?=/(uploads|static)/)', '')
  WHERE thumbnail_url ~ '^https?://(localhost|127\.0\.0\.1):8000/(uploads|static)/';
UPDATE "Material" SET pages = regexp_replace(pages::text, 'https?://(localhost|127\.0\.0\.1):8000(/(uploads|static)/)', '\2', 'g')::jsonb
  WHERE pages::text ~ 'https?://(localhost|127\.0\.0\.1):8000/(uploads|static)/';
UPDATE "Question" SET image_url = regexp_replace(image_url, '^https?://(localhost|127\.0\.0\.1):8000(?=/(uploads|static)/)', '')
  WHERE image_url ~ '^https?://(localhost|127\.0\.0\.1):8000/(uploads|static)/';
UPDATE "Question" SET option_images = regexp_replace(option_images::text, 'https?://(localhost|127\.0\.0\.1):8000(/(uploads|static)/)', '\2', 'g')::jsonb
  WHERE option_images::text ~ 'https?://(localhost|127\.0\.0\.1):8000/(uploads|static)/';
UPDATE "Question" SET left_images = regexp_replace(left_images::text, 'https?://(localhost|127\.0\.0\.1):8000(/(uploads|static)/)', '\2', 'g')::jsonb
  WHERE left_images::text ~ 'https?://(localhost|127\.0\.0\.1):8000/(uploads|static)/';

-- Format meta buku: "Hal. 1–10 · 10 halaman" -> "10 halaman (hal. 1 sampai 10)"
UPDATE "Material" SET meta = regexp_replace(meta, '^Hal\. (\d+)–(\d+) · (\d+) halaman$', '\3 halaman (hal. \1 sampai \2)')
  WHERE meta ~ '^Hal\. \d+–\d+ · \d+ halaman$';
