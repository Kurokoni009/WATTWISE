import pandas as pd

# 1. Baca mulai baris ke-4 (indeks 3) karena 3 baris pertama judul/kosong
df = pd.read_csv("C:\\Users\\naren\\2.UNESA\\Semester_3\\Desain_Analisis_Algoritma\\UAS\\WATTWISE\\data\\raw\\dataset_daya_peralatan.csv", skiprows=3)

# 2. Pisahkan baris catatan kaki ("Ket : ...") agar tidak merusak tipe data
mask_catatan = df["No"].astype(str).str.strip().str.lower().str.startswith("ket")
df_clean = df[~mask_catatan].copy()

# Pastikan kolom numerik benar-benar bertipe angka
num_cols = [
    "No",
    "Daya Operasi Min (W)",
    "Daya Operasi Maks (W)",
    "Daya Tipikal (W)",
    "Daya Awal / Startup (W)",
    "Rasio Daya Awal / Tipikal",
]
for col in num_cols:
    df_clean[col] = pd.to_numeric(df_clean[col], errors="coerce")

df_clean = df_clean.dropna(subset=["No", "Nama Alat (ID)", "Daya Tipikal (W)"]).copy()
df_clean["No"] = df_clean["No"].astype(int)

# 3. Rapikan nama kolom ke snake_case
df_clean = df_clean.rename(columns={
    "No": "appliance_id",
    "Kategori (EN)": "category_en",
    "Kategori (ID)": "category_id",
    "Nama Alat (EN)": "name_en",
    "Nama Alat (ID)": "name_id",
    "Daya Operasi Min (W)": "min_power_w",
    "Daya Operasi Maks (W)": "max_power_w",
    "Daya Tipikal (W)": "typical_power_w",
    "Daya Awal / Startup (W)": "startup_power_w",
    "Rasio Daya Awal / Tipikal": "startup_ratio",
})

df_clean["startup_ratio"] = df_clean["startup_ratio"].round(4)

# 4. Tandai sumber & status verifikasi (No. 24 & 25 dari pencarian sendiri)
manual_ids = {24, 25}
df_clean["data_source"] = df_clean["appliance_id"].apply(
    lambda x: "pencarian_mandiri" if x in manual_ids else "powerbasis"
)
df_clean["verification_status"] = df_clean["appliance_id"].apply(
    lambda x: "riset_tambahan" if x in manual_ids else "asumsi/simulasi"
)

# 5. Tambahkan parameter awal penjadwalan WATT-WISE (bisa dioverride per skenario)
non_shiftable_names = {"Kulkas", "Freezer", "Router / modem Wi-Fi", "Sistem keamanan", "Lampu LED"}
df_clean["schedulable_type"] = df_clean["name_id"].apply(
    lambda n: "non_shiftable" if n in non_shiftable_names else "shiftable"
)
df_clean["default_duration_min"] = 30
df_clean["priority"] = 2
df_clean["deadline_slot"] = 120

# 6. Simpan hasil bersih
df_clean.to_csv("C:\\Users\\naren\\2.UNESA\\Semester_3\\Desain_Analisis_Algoritma\\UAS\\WATTWISE\\data\\processed\\appliances_clean.csv", index=False)
print(f"Berhasil menyimpan {len(df_clean)} peralatan ke C:\\Users\\naren\\2.UNESA\\Semester_3\\Desain_Analisis_Algoritma\\UAS\\WATTWISE\\data\\processed\\appliances_clean.csv")