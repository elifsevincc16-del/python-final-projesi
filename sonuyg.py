import sqlite3
import requests
import re
from datetime import datetime

#Veritabanı
conn = sqlite3.connect("btk_final.db") 
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS kayitlar (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    birim_adi TEXT,
    deger REAL,
    islem_tarihi TEXT
)
""")
conn.commit()

# APi
url = "https://api.exchangerate-api.com/v4/latest/USD"

try:
    response = requests.get(url, timeout=10)
    response.raise_for_status() # Hata varsa yakalar
    data = response.json()
    
    # Veri Filtreleme
    rates = data["rates"]
    
   
    secilen_kurlar = {
        "TRY": rates.get("TRY"),
        "EUR": rates.get("EUR"),
        "GBP": rates.get("GBP")
    }

    tarih = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for kur, deger in secilen_kurlar.items():
        temiz_deger_str = re.sub(r"[^\d.]", "", str(deger))
        temiz_deger = float(temiz_deger_str)

        # CRUD - INSERT
        cursor.execute("""
        INSERT INTO kayitlar (birim_adi, deger, islem_tarihi)
        VALUES (?, ?, ?)
        """, (kur, temiz_deger, tarih))

    conn.commit()
    print("Veriler başarıyla veritabanına kaydedildi.\n")

    # Sorgula ve Raporla (İleri Seviye SQL)
    print("--- Değeri 50'den Büyük Olan Kayıtlar ---")
    cursor.execute("SELECT * FROM kayitlar WHERE deger > 50")
    for row in cursor.fetchall():
        print(row)

    print("\n--- Her Bir Kur İçin En Yüksek Değer ---")
    cursor.execute("""
    SELECT birim_adi, MAX(deger)
    FROM kayitlar
    GROUP BY birim_adi
    """)
    for row in cursor.fetchall():
        print(f"Birim: {row[0]} | En Yüksek Değer: {row[1]}")

except Exception as e:
    print(f"Bir hata oluştu: {e}")

finally:
    conn.close()