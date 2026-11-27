import pandas as pd
import numpy as np

#Load & gabungkan timestamp
df = pd.read_csv(
    "C:\\Users\\naren\\2.UNESA\\Semester_3\\Desain_Analisis_Algoritma\\UAS\\WATTWISE\\data\\raw\\household_power_consumption.txt",
    sep=";",
    na_values=["?"],
    low_memory=False
)
df["timestamp"] = pd.to_datetime(df["Date"] + " " + df["Time"], format="%d/%m/%Y %H:%M:%S")
df = df.drop(columns=["Date", "Time"]).set_index("timestamp").sort_index()

#Tangani missing values (interpolasi pendek, lalu isi sisa gap panjang dengan median per jam-menit)
df = df.interpolate(method="time", limit=10)
time_of_day = [df.index.hour, df.index.minute]
df = df.fillna(df.groupby(time_of_day).transform("median"))

#Konversi satuan ke Watt sesuai Bab 2.4.2
df["active_power_w"] = df["Global_active_power"] * 1000.0
for col in ["Sub_metering_1", "Sub_metering_2", "Sub_metering_3"]:
    df[f"{col}_w"] = df[col] * 60.0

#Hitung beban latar non-submetering (jaga agar tidak negatif akibat pembulatan)
df["unmetered_w"] = (
    df["active_power_w"]
    - (df["Sub_metering_1_w"] + df["Sub_metering_2_w"] + df["Sub_metering_3_w"])
).clip(lower=0)

#Ekstrak sampel 1 hari (1.440 menit) sebagai profil B(t) & skalakan ke konteks rumah/kos (misal max ~300 W)
sample_day = df.loc["2007-05-15"].copy()
scale_factor = 300.0 / sample_day["unmetered_w"].max()
sample_day["B_t_watt"] = (sample_day["unmetered_w"] * scale_factor).round(2)

sample_day[["B_t_watt"]].to_csv("C:\\Users\\naren\\2.UNESA\\Semester_3\\Desain_Analisis_Algoritma\\UAS\\WATTWISE\\data\\processed\\background_load_1min.csv")