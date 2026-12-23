"""Shot plan: for every produced VTOP, one (template, params) per storyboard shot, in storyboard order.
Labels repeat words from the approved narration or the storyboard's on-screen text; no new clinical content."""
NOTE_TINT = "Ilustrasi warna — bukan acuan penilaian"
L = "#542137"; PINK = "#B23A68"

PLAN = {
 "VTOP-B01": [
  ("micro", dict(kind="vessel", stage="break")),
  ("micro", dict(kind="liver", mode="arrive")),
  ("micro", dict(kind="cells")),
  ("micro", dict(kind="gut")),
  ("bassinet", dict(yellow=(0.0, 0.5), particles=True, labels=[("Ikterus", "cheek", (-150, -150))], note=NOTE_TINT, cam="push")),
 ],
 "VTOP-B02": [
  ("bassinet", dict(person="mom", cam="orbit")),
  ("bassinet", dict(yellow=0.45, awake=True, cam="close", labels=[("Kulit", "cheek", (-150, -90)), ("Sklera (bagian putih mata)", "eye", (60, -190))], note=NOTE_TINT)),
  ("timeline", dict(zone=(0, 24), marker=20, zone_label="Sebelum 24 jam")),
  ("consult", dict(staff="doctor", talk="staff", badge=("stetho", "Penilaian tenaga kesehatan"))),
  ("badges", dict(icons=[("eye", "Amati"), ("speech", "Sampaikan"), ("hospital", "Periksakan")])),
 ],
 "VTOP-B03": [
  ("bassinets3", dict()),
  ("bassinet", dict(scale=0.68, wrap="#CFE3F7", labels=[("Kelahiran prematur", "head", (0, -190))], cam="push")),
  ("badges", dict(icons=[("drop", "Golongan darah ibu & bayi"), ("stetho", "Kondisi medis tertentu"), ("speech", "Sampaikan riwayat")])),
  ("consult", dict(staff="nurse", talk="mom", card="kia")),
  ("mom_baby", dict(badge=("info", "Bukan diagnosis"), cam="orbit")),
 ],
 "VTOP-B04": [
  ("mom_baby", dict(cam="close", awake=True)),
  ("mom_baby", dict(badge=("book", "Catat bila sulit minum"), cam="push")),
  ("desk", dict(objs=[("notes", "Pola menyusu"), ("phone", "Catatan popok"), ("kia", "Buku KIA")])),
  ("feeding", dict(tools=[("bottle", "ASI perah")])),
  ("consult", dict(staff="nurse", talk="mom")),
 ],
 "VTOP-B05": [
  ("bassinet", dict(person="mom", awake=True, cam="push")),
  ("badges", dict(icons=[("sleepy", "Sangat lemas"), ("cry", "Tangis tidak biasa"), ("arch", "Kaku / melengkung"), ("breath", "Gangguan napas"),
                         ("thermo", "Demam"), ("thermo", "Suhu rendah"), ("wave", "Kejang")], cols=2, r=0.17, col="#F7C9CF")),
  ("timeline", dict(zone=(0, 24), marker=16, zone_label="Sebelum 24 jam")),
  ("phone", dict(mode="call", badges=[("clock", "Jangan menunggu hasil aplikasi", -1)], stamps=[("x", -1, 0.45)])),
  ("desk", dict(objs=[("kia", "Buku KIA"), ("notes", "Pola menyusu"), ("phone", "Catatan popok"), ("report", "Hasil pemeriksaan")])),
 ],
 "VTOP-B06": [
  ("consult", dict(staff="doctor", talk="staff", cam="staff")),
  ("bassinet", dict(tcb=True, cam="close", labels=[("Perkiraan melalui kulit", "head", (90, -230))])),
  ("tsb", dict()),
  ("report", dict(staff="doctor")),
  ("consult", dict(staff="doctor", talk="mom", badge=("speech", "Tanyakan arti hasil"))),
 ],
 "VTOP-B07": [
  ("phone", dict(mode="camera", badges=[("info", "Bukan alat diagnosis", 1)])),
  ("phone", dict(mode="flash", cards=True)),
  ("card", dict(kind="swatch", labels=[("Koreksi pencahayaan", L), ("Bukan diagnosis otomatis", PINK)])),
  ("card", dict(kind="chart", labels=[("Pembanding dari waktu ke waktu", L), ("Bukan kadar bilirubin", PINK)])),
  ("phone", dict(mode="status", badges=[("stetho", "Pemeriksaan klinis", 1)], stamps=[("x", -1, 0.4)])),
 ],
 "VTOP-B08": [
  ("report", dict(staff="nurse")),
  ("card", dict(kind="report", rows=[0, 1, 2, 3])),
  ("consult", dict(staff="doctor", talk="staff", card="report")),
  ("desk", dict(objs=[("kia", "Buku KIA"), ("report", "Rapor"), ("phone", "Catatan"), ("calendar", "Jadwal kontrol")])),
  ("mom_baby", dict(badge=("calendar", "Ikuti jadwal kontrol"), cam="orbit")),
 ],
 "VTOP-B09": [
  ("photolamp", dict(mask_label=True)),
  ("molecule", dict()),
  ("photolamp", dict(person="nurse", a0=0.4, a1=-0.2)),
  ("photolamp", dict(person="mom", a0=-0.6, a1=0.1)),
  ("myth", dict(xs=[("sun", "Menjemur bayi")], ok=("hospital", "Fototerapi oleh tenaga kesehatan"))),
 ],
 "VTOP-B10": [
  ("mom_baby", dict(room="home", cam="orbit")),
  ("desk", dict(objs=[("notes", "Catatan harian"), ("phone", None), ("kia", "Buku KIA")])),
  ("myth", dict(xs=[("sun", "Menjemur bayi"), ("glass", "Air putih / air gula")], ok=("stetho", "Ikuti arahan medis"))),
  ("badges", dict(icons=[("bottle", "Sulit menyusu"), ("sleepy", "Sangat lemas"), ("hospital", "Segera cari pertolongan")])),
  ("mom_baby", dict(badge=("calendar", "Tindak lanjut"), cam="push")),
 ],
 "VTOP-C01": [
  ("face", dict(variants=["none"], labels={0: [("Bibir", (0, -0.2, 0.34), (150, 60))]})),
  ("face", dict(variants=["none", "palate"], labels={0: [("Bibir", (0, -0.2, 0.34), (-40, 170))], 1: [("Langit-langit", (0, 0.0, 0.25), (40, 170))]})),
  ("face", dict(variants=["uni"], labels={0: [("Celah bibir", (0.05, -0.18, 0.34), (150, 80))]}, a0=0.3, a1=-0.2)),
  ("face", dict(variants=["uni", "bi"], labels={0: [("Unilateral: satu sisi", (0, -0.25, 0.3), (0, 190))], 1: [("Bilateral: dua sisi", (0, -0.25, 0.3), (0, 250))]})),
  ("face", dict(variants=["palate_cleft"], labels={0: [("Celah langit-langit", (0, 0.05, 0.2), (120, -170))]})),
  ("face", dict(variants=["uni", "palate_cleft"], labels={0: [("Bibir", (0.05, -0.18, 0.34), (-30, 180))], 1: [("Langit-langit", (0, 0.05, 0.2), (30, 180))]})),
  ("consult", dict(staff="doctor", talk="staff", badge=("stetho", "Pemeriksaan oleh tim"))),
  ("badges", dict(icons=[("bottle", "Minum"), ("ear", "Pendengaran"), ("speech", "Bicara"), ("tooth", "Gigi")], cols=2)),
  ("team", dict()),
  ("mom_baby", dict(badge=("heart", "Tidak sendiri"), cam="push")),
 ],
 "VTOP-C02": [
  ("mom_baby", dict(badge=("heart", "Bukan kesalahan orang tua"), cam="orbit")),
  ("object", dict(kind="embryo", icons=[("calendar", "Awal kehamilan")])),
  ("object", dict(kind="helix", icons=[("dna", "Genetik"), ("leaf", "Lingkungan")])),
  ("consult", dict(staff="nurse", talk="staff", badge=("heart", "Tidak perlu menyalahkan diri"))),
  ("team", dict(a0=0.4, a1=-0.35)),
 ],
 "VTOP-C03": [
  ("mom_baby", dict(badge=("heart", "Bukan kesalahan Bunda"), cam="close")),
  ("mouth", dict(cleft=True, labels=[("Bibir: pelekatan", (-0.5, -0.05, 0.1), (-10, -190)), ("Langit-langit: isapan", (0.05, 0.1, 0.1), (60, -250))])),
  ("feeding", dict(tools=[("bottle_special", "Cara minum khusus")])),
  ("feeding", dict(tools=[("cup", "Cangkir"), ("spoon", "Sendok"), ("bottle", "Botol"), ("syringe", "Alat suntik tanpa jarum")])),
  ("consult", dict(staff="nurse", talk="staff", badge=("team", "Tim sejak hari pertama"))),
 ],
 "VTOP-C04": [
  ("mom_baby", dict(badge=("bottle", "Dukungan minum"), cam="push")),
  ("badges", dict(icons=[("sleepy", "Cepat lelah"), ("bottle", "Sulit minum"), ("chart", "Asupan belum cukup")])),
  ("feeding", dict(tools=[("bottle_special", "Botol khusus"), ("cup", "Cangkir"), ("spoon", "Sendok"), ("bottle", "Botol")])),
  ("consult", dict(staff="nurse", talk="staff", arms="hold", badge=("bottle", "Demonstrasi posisi"))),
  ("card", dict(kind="chart", labels=[("Pantau bersama tim", L)])),
 ],
 "VTOP-C08": [
  ("team", dict()),
  ("badges", dict(icons=[("heart", "Kesehatan umum"), ("chart", "Pertumbuhan"), ("bottle", "Nutrisi"), ("info", "Kondisi celah")], cols=2)),
  ("face", dict(variants=["none", "palate"], labels={0: [("Perbaikan bibir", (0, -0.2, 0.34), (-40, 170))], 1: [("Perbaikan langit-langit", (0, 0.0, 0.25), (40, 230))]})),
  ("consult", dict(staff="doctor", talk="staff", card="calendar")),
  ("consult", dict(staff="doctor", talk="mom", badge=("speech", "Siapkan pertanyaan"))),
 ],
 "VTOP-C10": [
  ("card", dict(kind="chart", labels=[("Tumbuh kembang dipantau", L)])),
  ("object", dict(kind="ear", labels=[("Pendengaran & telinga", (0, 1.22, 0), (0, -190))])),
  ("mom_baby", dict(talk=True, badge=("speech", "Bicara & komunikasi"), cam="push")),
  ("object", dict(kind="teeth", labels=[("Gigi & kesehatan mulut", (0, 0.88, 0), (0, -220))])),
  ("team", dict(a0=-0.3, a1=0.45)),
 ],
}

# Protocol-gated cleft videos (PIC decision 22 Dec 2026): produced for completeness, publication restricted.
# No device is modelled or handled on screen: labels point to the area only, care steps are never shown.
PLAN.update({
 "VTOP-C05": [
  ("face", dict(variants=["uni"], labels={0: [("Nasal stent: istilah untuk alat berbeda", (0.05, 0.02, 0.36), (40, -230))]})),
  ("face", dict(variants=["uni", "palate_cleft"], labels={0: [("Bagian hidung", (0.05, 0.02, 0.36), (-20, 190))], 1: [("Plat di mulut", (0, 0.05, 0.2), (20, 250))]})),
  ("face", dict(variants=["none"], labels={0: [("Retainer setelah operasi, sesuai keputusan tim", (0.04, 0.02, 0.36), (40, -230))]}, a0=0.3, a1=-0.2)),
  ("bassinets3", dict()),
  ("consult", dict(staff="doctor", talk="mom", badge=("speech", "Tanyakan nama, tujuan, dan instruksi alat"))),
 ],
 "VTOP-C06": [
  ("badges", dict(icons=[("info", "Jenis alat berbeda"), ("book", "Instruksi fasilitas berbeda")])),
  ("consult", dict(staff="nurse", talk="staff", arms="hold", badge=("book", "Demonstrasi & instruksi tertulis"))),
  ("myth", dict(xs=[("phone", "Video umum"), ("team", "Pengalaman keluarga lain")], ok=("stetho", "Panduan tim perawatan"))),
  ("consult", dict(staff="nurse", talk="mom", badge=("speech", "Tanyakan bila belum jelas"))),
  ("team", dict()),
 ],
 "VTOP-C07": [
  ("face", dict(variants=["uni"], labels={0: [("Amati kulit di sekitar alat", (0.05, -0.05, 0.36), (40, -230))]})),
  ("badges", dict(icons=[("eye", "Kemerahan atau lecet"), ("drop", "Luka atau perdarahan"), ("info", "Alat tampak bermasalah")])),
  ("myth", dict(xs=[("info", "Memaksa atau memotong alat"), ("book", "Merekatkan atau menyesuaikan sendiri")], ok=("team", "Ikuti instruksi tim"))),
  ("phone", dict(mode="call", badges=[("hospital", "Hubungi fasilitas yang merawat", 1)])),
  ("desk", dict(objs=[("notes", "Catat kapan berubah"), ("phone", None), ("calendar", "Jadwal kontrol")])),
 ],
 "VTOP-C09": [
  ("consult", dict(staff="doctor", talk="staff", card="report")),
  ("badges", dict(icons=[("syringe", "Obat"), ("bottle", "Pemberian minum"), ("heart", "Perawatan luka"), ("calendar", "Kontrol")], cols=2)),
  ("myth", dict(xs=[("phone", "Tutorial umum"), ("team", "Pengalaman orang lain")], ok=("stetho", "Instruksi dokter bedah"))),
  ("phone", dict(mode="call", badges=[("hospital", "Hubungi tim yang merawat", 1)])),
  ("desk", dict(objs=[("report", "Instruksi tertulis"), ("calendar", "Jadwal tindak lanjut"), ("kia", "Buku KIA")])),
 ],
})
