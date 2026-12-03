"""Soal bertipe benar/salah, urutkan, dan cocokkan dari Buku Materi PMR Mula.

Per topik: 3 level, tiap level (soal tes awal, soal tes akhir).
ORDERING: options ditulis dalam urutan benar. MATCHING: left[i] berpasangan dengan options[i].
"""

BS = ["Benar", "Salah"]


def tf(prompt, true, explanation):
    return {"type": "TRUE_FALSE", "prompt": prompt, "options": BS, "answer": 0 if true else 1,
            "explanation": explanation}


def order(prompt, steps, explanation):
    return {"type": "ORDERING", "prompt": prompt, "options": steps, "answer": 0, "explanation": explanation}


def match(prompt, pairs, explanation):
    return {"type": "MATCHING", "prompt": prompt, "left": [a for a, _ in pairs],
            "options": [b for _, b in pairs], "answer": 0, "explanation": explanation}


TYPED = {
    "PP": [
        ([tf("Penolong boleh membahayakan dirinya sendiri asalkan korban selamat.", False,
             "Penolong tidak boleh membahayakan diri sendiri dan orang lain, lalu meminta bantuan yang lebih ahli.")],
         [order("Urutkan tindakan penolong saat menemukan korban luka berdarah.",
                ["Pastikan keadaan aman bagi penolong", "Pakai APD seperti sarung tangan",
                 "Bersihkan luka dengan antiseptik", "Tutup luka dengan kasa steril lalu balut"],
                "Penolong menjaga keselamatan diri dulu, memakai APD, lalu membersihkan dan menutup luka."),
          tf("Pertolongan pertama menggantikan pemeriksaan dokter.", False,
             "PP adalah pertolongan awal sebelum korban dibawa ke tempat rujukan; PP tidak menggantikan dokter.")]),
        ([tf("Memar termasuk luka tidak berdarah.", True,
             "Luka dibagi menjadi luka berdarah dan luka tidak berdarah, misalnya memar.")],
         [match("Cocokkan panca indera dengan fungsinya.",
                [("Mata", "Penglihatan"), ("Hidung", "Penciuman"), ("Telinga", "Pendengaran"),
                 ("Lidah", "Pengecap"), ("Kulit", "Peraba")],
                "Mata untuk melihat, hidung mencium, telinga mendengar, lidah mengecap, dan kulit meraba."),
          match("Cocokkan jenis pembalut dengan nama lainnya.",
                [("Pembalut gulung", "Perban"), ("Pembalut segitiga", "Mitela"), ("Pembalut rekat", "Plester")],
                "Contoh pembalut: pembalut gulung (perban), pembalut segitiga (mitela), dan pembalut rekat (plester).")]),
        ([tf("Pembidaian dilakukan agar bagian tubuh yang patah tidak bergerak.", True,
             "Pembidaian menjaga bagian tubuh yang patah tetap diam agar cedera tidak bertambah parah.")],
         [order("Urutkan enam prinsip pertama dari 7 Prinsip Dasar Gerakan Palang Merah dan Bulan Sabit Merah.",
                ["Kemanusiaan", "Kesamaan", "Kenetralan", "Kemandirian", "Kesukarelaan", "Kesatuan"],
                "Urutannya: Kemanusiaan, Kesamaan, Kenetralan, Kemandirian, Kesukarelaan, Kesatuan, Kesemestaan."),
          match("Cocokkan prinsip dengan artinya.",
                [("Kesamaan", "Menolong tanpa membeda-bedakan, yang paling parah didahulukan"),
                 ("Kenetralan", "Tidak memihak dalam pertentangan"),
                 ("Kesukarelaan", "Menolong tanpa mencari keuntungan"),
                 ("Kemanusiaan", "Mencegah dan mengatasi penderitaan sesama")],
                "Setiap prinsip menjadi pedoman sikap anggota PMR saat menolong.")]),
    ],
    "ASB": [
        ([tf("Tas siaga sebaiknya disiapkan sebelum bencana terjadi.", True,
             "Tas siaga berisi obat ringan, air minum, makanan kering, senter, selimut, dan pakaian ganti, siap dibawa kapan saja.")],
         [order("Urutkan tindakan saat terjadi gempa di dalam kelas.",
                ["Tetap tenang", "Berlindung di bawah meja", "Lindungi kepala dari benda jatuh",
                 "Setelah guncangan berhenti, keluar ke tempat terbuka"],
                "Berlindunglah di bawah meja dan lindungi kepala; keluar setelah guncangan berhenti."),
          match("Cocokkan penyebab dengan bencananya.",
                [("Sampah menyumbat saluran air", "Banjir"),
                 ("Pergeseran tiba-tiba lapisan tanah", "Gempa bumi"),
                 ("Gempa besar di dasar laut", "Tsunami")],
                "Banjir bisa disebabkan sampah, gempa adalah pergeseran lapisan tanah, dan gempa bisa memicu tsunami.")]),
        ([tf("Saat kebakaran di gedung bertingkat, sebaiknya keluar menggunakan lift.", False,
             "Jangan gunakan lift; ikuti petugas dan keluar lewat tangga darurat mengikuti tanda EXIT.")],
         [order("Urutkan pertolongan untuk luka bakar ringan.",
                ["Siram luka dengan air dingin", "Bersihkan area luka", "Tutup dengan kasa steril"],
                "Siram luka bakar baru dengan air dingin, bersihkan, lalu balut kasa steril. Jangan beri odol atau mentega."),
          match("Cocokkan bencana dengan tanda atau bahayanya.",
                [("Longsor", "Muncul retakan tanah dan air sungai keruh"),
                 ("Gunung meletus", "Abu yang mengganggu pernapasan"),
                 ("Angin topan", "Angin kencang disertai petir dan hujan lebat"),
                 ("Kekeringan", "Sumber air mati")],
                "Mengenali tanda bencana membantu kita bersiap lebih awal.")]),
        ([tf("Menanam bakau membantu mencegah abrasi pantai.", True,
             "Pencegahan abrasi: menanam bakau, membangun pemecah ombak, dan tidak merusak terumbu karang.")],
         [match("Cocokkan istilah dengan artinya.",
                [("Abrasi", "Berkurangnya daratan karena gelombang laut"),
                 ("Pemanasan global", "Kenaikan rata-rata suhu bumi"),
                 ("Erosi", "Pengikisan tanah oleh angin, air, atau es")],
                "Abrasi mengikis pantai, pemanasan global menaikkan suhu bumi, dan erosi mengikis tanah."),
          tf("Konflik dapat dicegah jika orang saling menghargai perbedaan.", True,
             "Konflik tidak terjadi jika orang dapat saling menghargai perbedaan.")]),
    ],
    "KR": [
        ([tf("Peran gender tidak dapat dipertukarkan antara laki-laki dan perempuan.", False,
             "Peran kodrati tidak dapat dipertukarkan, sedangkan peran gender dibentuk masyarakat dan dapat dipertukarkan.")],
         [order("Urutkan langkah 3T dalam mengambil keputusan.", ["Tinjauan", "Telaah", "Tindakan"],
                "3T = Tinjauan (pelajari masalah), Telaah (timbang untung rugi), Tindakan (putuskan dan siap terima risiko)."),
          match("Cocokkan sumber norma dengan contohnya.",
                [("Agama", "Ajaran kitab suci"), ("Negara", "Undang-undang dan peraturan"),
                 ("Masyarakat", "Adat dan kesepakatan bersama")],
                "Norma bersumber dari agama, undang-undang/peraturan negara, serta adat dan kesepakatan masyarakat.")]),
        ([tf("Kehamilan pada usia remaja aman karena tubuh remaja sudah siap.", False,
             "Remaja belum siap secara fisik, mental, dan sosial; kehamilan dini bisa menghentikan pendidikan dan cita-cita.")],
         [match("Cocokkan organ reproduksi dengan fungsinya.",
                [("Testis", "Menghasilkan sperma dan hormon testosteron"),
                 ("Ovarium", "Menghasilkan sel telur (ovum)")],
                "Testis menghasilkan sperma dan testosteron; folikel di ovarium menghasilkan sel telur."),
          tf("Stereotipe atau pelabelan termasuk bentuk ketidakadilan gender.", True,
             "Bentuk ketidakadilan gender: marginalisasi, subordinasi, stereotipe, kekerasan, diskriminasi, beban ganda.")]),
        ([tf("Berjabat tangan dengan pengidap HIV dapat menularkan HIV.", False,
             "Berjabat tangan, bermain, dan makan bersama pengidap HIV tidak menularkan HIV.")],
         [order("Urutkan tahapan seseorang terjerumus napza.",
                ["Coba-coba", "Pemakaian kadang-kadang", "Penyalahgunaan", "Ketergantungan"],
                "Tahapannya: coba-coba, pemakaian kadang-kadang, penyalahgunaan, lalu ketergantungan."),
          match("Cocokkan penyakit dengan penyebabnya.",
                [("AIDS", "Virus HIV"), ("TBC", "Bakteri Mycobacterium tuberculosis")],
                "AIDS disebabkan virus HIV; TBC disebabkan bakteri Mycobacterium tuberculosis.")]),
    ],
}


def img(prompt, choices, answer, explanation):
    # choices: (label, nama berkas di app/static/quiz tanpa .svg)
    return {"type": "IMAGE_CHOICE", "prompt": prompt, "options": [c for c, _ in choices],
            "images": [f"/static/quiz/{f}.svg" for _, f in choices], "answer": answer, "explanation": explanation}


# Tambahan per level: (soal tes awal, soal tes akhir)
MORE = {
    "PP": [
        ([match("Cocokkan peralatan dengan kegunaannya.",
                [("Sarung tangan", "Melindungi penolong dari darah dan cairan tubuh korban"),
                 ("Kasa steril", "Menutup luka"), ("Gunting pembalut", "Memotong pembalut")],
                "APD seperti sarung tangan melindungi penolong; kasa steril menutup luka; gunting memotong pembalut.")],
         [img("Manakah alat pelindung diri (APD) penolong?",
              [("Sarung tangan", "sarung-tangan"), ("Bola", "bola"), ("Topi pesta", "topi")], 0,
              "Contoh APD: sarung tangan lateks dan masker penolong.")]),
        ([tf("Tubuh manusia dibagi menjadi kepala, leher, dan batang tubuh.", True,
             "Tubuh dibagi 3 bagian: kepala, leher, dan batang tubuh (dada, perut, punggung, panggul).")],
         [img("Gambar manakah pembalut segitiga (mitela)?",
              [("Gambar A", "perban"), ("Gambar B", "mitela"), ("Gambar C", "plester")], 1,
              "Pembalut segitiga (mitela) berbentuk kain segitiga; perban berbentuk gulungan dan plester bersifat rekat.")]),
        ([tf("Pada patah tulang terbuka, tulang yang patah berhubungan dengan udara luar.", True,
             "Patah tulang terbuka: kulit rusak/ada luka sehingga tulang yang patah berhubungan dengan udara luar.")],
         [img("Gambar manakah yang dipakai untuk membidai bagian tubuh yang patah?",
              [("Gambar A", "plester"), ("Gambar B", "senter"), ("Gambar C", "bidai")], 2,
              "Bidai (papan kaku yang diikat) membuat bagian tubuh yang patah tidak bergerak.")]),
    ],
    "ASB": [
        ([match("Cocokkan isi tas siaga dengan kegunaannya.",
                [("Senter", "Penerangan saat listrik padam"), ("Selimut", "Menghangatkan badan"),
                 ("Makanan kering", "Persediaan makan saat mengungsi")],
                "Tas siaga berisi obat ringan, air minum, makanan kering, senter, selimut, dan pakaian ganti.")],
         [img("Saat gempa terjadi di dalam ruangan, di mana sebaiknya kamu berlindung?",
              [("Di bawah meja", "meja"), ("Dekat jendela", "jendela"), ("Di samping lemari", "lemari")], 0,
              "Berlindunglah di bawah meja atau tempat tidur dan lindungi kepala; jauhi kaca dan benda yang bisa roboh.")]),
        ([tf("Api akan padam jika salah satu dari panas, bahan bakar, atau oksigen hilang.", True,
             "Api menyala jika ada panas, bahan bakar, dan oksigen. Jika salah satunya hilang, api padam.")],
         [img("Saat kebakaran di gedung bertingkat, lewat mana kamu keluar?",
              [("Lift", "lift"), ("Tangga darurat", "tangga-darurat"), ("Jendela", "jendela")], 1,
              "Jangan gunakan lift; ikuti petugas dan keluar lewat tangga darurat mengikuti tanda EXIT.")]),
        ([match("Cocokkan gas rumah kaca dengan rumus kimianya.",
                [("Karbondioksida", "CO2"), ("Metana", "CH4"), ("Dinitroksida", "N2O")],
                "Gas Rumah Kaca antara lain karbondioksida (CO2), metana (CH4), dan dinitroksida (N2O).")],
         [img("Tanaman mana yang ditanam di pantai untuk mencegah abrasi?",
              [("Kaktus", "kaktus"), ("Mawar", "bunga"), ("Bakau", "bakau")], 2,
              "Pencegahan abrasi: menanam bakau, membangun pemecah ombak, dan tidak merusak terumbu karang.")]),
    ],
    "KR": [
        ([tf("Potensi diri adalah kemampuan yang dimiliki seseorang dan dapat dikembangkan untuk mencapai tujuan hidup.",
             True, "Potensi diri merupakan kemampuan yang dimiliki seseorang dan dikembangkan untuk mencapai tujuan hidup.")],
         [img("Manakah kebiasaan sehat bagi remaja?",
              [("Makan buah", "buah"), ("Merokok", "rokok"), ("Begadang main HP", "begadang")], 0,
              "Gizi yang baik mendukung tumbuh kembang; rokok dan kurang tidur termasuk perilaku berisiko.")]),
        ([match("Cocokkan bentuk ketidakadilan gender dengan artinya.",
                [("Stereotipe", "Pelabelan atau stigma"), ("Subordinasi", "Menomorduakan salah satu jenis kelamin"),
                 ("Beban ganda", "Menanggung beban kerja lebih banyak")],
                "Bentuk ketidakadilan gender: marginalisasi, subordinasi, stereotipe, kekerasan, diskriminasi, beban ganda.")],
         [img("Siapa yang boleh mengerjakan pekerjaan rumah seperti memasak?",
              [("Anak laki-laki saja", "anak-laki"), ("Anak perempuan saja", "anak-perempuan"),
               ("Laki-laki dan perempuan", "laki-dan-perempuan")], 2,
              "Peran gender dibentuk masyarakat dan dapat dipertukarkan, jadi memasak bisa dilakukan siapa saja.")]),
        ([tf("Perokok pasif tidak terkena bahaya asap rokok.", False,
             "Rokok meracuni perokok dan orang di sekitarnya (perokok pasif) dengan bahaya yang sama.")],
         [img("Benda mana yang TIDAK boleh dipakai bergantian karena dapat menularkan HIV?",
              [("Jarum suntik", "jarum-suntik"), ("Gelas", "gelas"), ("Sendok", "sendok")], 0,
              "HIV dapat menular lewat jarum suntik bergantian; makan dan minum bersama tidak menularkan HIV.")]),
    ],
}
