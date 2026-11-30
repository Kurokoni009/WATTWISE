import numpy as np
import pandas as pd

# 1. Baca dataset mentah UCI (sesuaikan nama file jika berbeda)
file_path = r"C:\Users\naren\2.UNESA\Semester_3\Desain_Analisis_Algoritma\UAS\WATTWISE\data\raw\household_power_consumption.txt"

df = pd.read_csv(
    file_path,
    sep=";",
    na_values=["?", "nan", "NaN", ""],
    low_memory=False,
)

# 2. Gabungkan Date & Time menjadi timestamp
df["timestamp"] = pd.to_datetime(
    df["Date"] + " " + df["Time"], format="%d/%m/%Y %H:%M:%S"
)
df = df.sort_values("timestamp").reset_index(drop=True)

# 3. Konversi kolom numerik & tangani missing value dengan interpolasi waktu
cols = [
    "Global_active_power",
    "Sub_metering_1",
    "Sub_metering_2",
    "Sub_metering_3",
]
for c in cols:
  df[c] = pd.to_numeric(df[c], errors="coerce")

# Tandai baris asli yang lengkap sebelum interpolasi agar kita bisa pilih hari yang bersih
df["is_valid"] = df[cols].notna().all(axis=1)
df[cols] = df[cols].interpolate(method="linear").ffill().bfill()

# 4. Hitung Beban Dasar B(t) dalam satuan Watt
total_watt = df["Global_active_power"] * 1000.0
sub_watt = (
    df["Sub_metering_1"] + df["Sub_metering_2"] + df["Sub_metering_3"]
) * 60.0
df["B_t_watt"] = (total_watt - sub_watt).clip(lower=0).round(2)
df["date_only"] = df["timestamp"].dt.date

# 5. Profil statistik per hari (hanya ambil hari yang 100% data aslinya lengkap = 1440 menit)
daily_stats = (
    df.groupby("date_only")
    .agg(
        total_rows=("B_t_watt", "count"),
        valid_rows=("is_valid", "sum"),
        mean_watt=("B_t_watt", "mean"),
        max_watt=("B_t_watt", "max"),
        p95_watt=("B_t_watt", lambda x: np.percentile(x, 95)),
    )
    .reset_index()
)

clean_days = daily_stats[
    (daily_stats["total_rows"] == 1440) & (daily_stats["valid_rows"] == 1440)
].copy()

print(f"Total hari bersih 100% (1440 menit): {len(clean_days)} hari")

# 6. Pilih 3 skenario otomatis berdasarkan tingkat beban dasar
# - Normal: sekitar persentil ke-25 (beban rendah/tenang)
# - High: sekitar persentil ke-85 (beban ramai/fluktuatif)
# - Extreme: puncak maksimum tinggi (stress test)
clean_days = clean_days.sort_values("mean_watt").reset_index(drop=True)

normal_date = clean_days.iloc[int(len(clean_days) * 0.25)]["date_only"]
high_date = clean_days.iloc[int(len(clean_days) * 0.85)]["date_only"]

# Untuk skenario ekstrem, cari hari dengan kombinasi puncak tinggi & rata-rata tinggi
extreme_candidates = clean_days.sort_values(
    ["max_watt", "p95_watt"], ascending=False
)
extreme_date = extreme_candidates.iloc[0]["date_only"]

scenarios = {
    r"C:\Users\naren\2.UNESA\Semester_3\Desain_Analisis_Algoritma\UAS\WATTWISE\data\processed\background_load_normal_1min.csv": normal_date,
    r"C:\Users\naren\2.UNESA\Semester_3\Desain_Analisis_Algoritma\UAS\WATTWISE\data\processed\background_load_high_1min.csv": high_date,
    r"C:\Users\naren\2.UNESA\Semester_3\Desain_Analisis_Algoritma\UAS\WATTWISE\data\processed\background_load_extreme_1min.csv": extreme_date,
}

# 7. Ekspor masing-masing skenario ke CSV
for filename, target_date in scenarios.items():
  out_df = df[df["date_only"] == target_date][["timestamp", "B_t_watt"]].copy()
  out_df.to_csv(filename, index=False)
  print(
      f"Tersimpan: {filename} | Tanggal: {target_date} | "
      f"Mean: {out_df['B_t_watt'].mean():.2f} W | Max:"
      f" {out_df['B_t_watt'].max():.2f} W"
  )