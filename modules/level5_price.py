import random

# Level 5 — The Ultimate Price Auction (Tebak Harga)
# Aturan: Menebak harga barang seakurat mungkin. Poin dihitung berdasarkan persentase selisih/deviasi harga.

BANK_BARANG_LEVEL5 = {
    1: [ # Ronde 1: Electronics & Consumer Gadgets (1jt - 25jt)
        {
            "nama": "Sony PlayStation 5 Slim 1TB",
            "kategori": "Konsol Game",
            "harga": 7800000,
            "min": 3000000,
            "max": 12000000,
            "step": 100000,
            "gambar": "https://images.unsplash.com/photo-1606813907291-d86efa9b94db?w=600&auto=format&fit=crop"
        },
        {
            "nama": "Apple iPhone 15 Pro 128GB",
            "kategori": "Smartphone Flagship",
            "harga": 19999000,
            "min": 10000000,
            "max": 25000000,
            "step": 250000,
            "gambar": "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=600&auto=format&fit=crop"
        },
        {
            "nama": "Nintendo Switch OLED Edition",
            "kategori": "Konsol Portabel",
            "harga": 4350000,
            "min": 1000000,
            "max": 8000000,
            "step": 50000,
            "gambar": "https://images.unsplash.com/photo-1578303512597-81e6cc155b3e?w=600&auto=format&fit=crop"
        },
        {
            "nama": "Samsung Galaxy Tab S9 Ultra",
            "kategori": "Tablet Premium",
            "harga": 17999000,
            "min": 8000000,
            "max": 24000000,
            "step": 250000,
            "gambar": "https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=600&auto=format&fit=crop"
        },
        {
            "nama": "Apple MacBook Air M3 13-inch",
            "kategori": "Laptop Premium",
            "harga": 16999000,
            "min": 8000000,
            "max": 22000000,
            "step": 250000,
            "gambar": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=600&auto=format&fit=crop"
        },
    ],
    2: [ # Ronde 2: Lifestyle, Hobi & Fashion (500rb - 50jt)
        {
            "nama": "Sepatu Nike Air Jordan 1 Retro High",
            "kategori": "Sneakers Original",
            "harga": 2850000,
            "min": 500000,
            "max": 5000000,
            "step": 50000,
            "gambar": "https://images.unsplash.com/photo-1584735935682-2f2b69dff9d2?w=600&auto=format&fit=crop"
        },
        {
            "nama": "Sepeda Lipat Brompton C Line Explore",
            "kategori": "Sepeda Premium",
            "harga": 34500000,
            "min": 15000000,
            "max": 50000000,
            "step": 500000,
            "gambar": "https://images.unsplash.com/photo-1485965120184-e220f721d03e?w=600&auto=format&fit=crop"
        },
        {
            "nama": "Kamera Mirrorless Sony A7 IV (Body Only)",
            "kategori": "Fotografi Profesional",
            "harga": 32999000,
            "min": 15000000,
            "max": 45000000,
            "step": 500000,
            "gambar": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=600&auto=format&fit=crop"
        },
        {
            "nama": "Jam Tangan Seiko Prospex Automatic",
            "kategori": "Jam Tangan Pria",
            "harga": 7500000,
            "min": 2000000,
            "max": 14000000,
            "step": 100000,
            "gambar": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=600&auto=format&fit=crop"
        },
        {
            "nama": "Headphone Sony WH-1000XM5 Noise Canceling",
            "kategori": "Audio Premium",
            "harga": 5299000,
            "min": 1000000,
            "max": 9000000,
            "step": 50000,
            "gambar": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&auto=format&fit=crop"
        },
    ],
    3: [ # Ronde 3: Automotive & High-End Luxury (25jt - 300jt)
        {
            "nama": "Vespa Primavera 150 i-get ABS",
            "kategori": "Motor Skuter Matik",
            "harga": 50900000,
            "min": 25000000,
            "max": 75000000,
            "step": 500000,
            "gambar": "https://images.unsplash.com/photo-1558981806-ec527fa84c39?w=600&auto=format&fit=crop"
        },
        {
            "nama": "Motor Honda CBR250RR SP Quick Shifter",
            "kategori": "Motor Sport 250cc",
            "harga": 79500000,
            "min": 40000000,
            "max": 110000000,
            "step": 500000,
            "gambar": "https://images.unsplash.com/photo-1568772585407-9361f9bf3a87?w=600&auto=format&fit=crop"
        },
        {
            "nama": "Mobil Wuling Air EV Long Range",
            "kategori": "Mobil Listrik",
            "harga": 275000000,
            "min": 100000000,
            "max": 400000000,
            "step": 2500000,
            "gambar": "https://images.unsplash.com/photo-1552519507-da3b142c6e3d?w=600&auto=format&fit=crop"
        },
        {
            "nama": "Mobil Honda Brio RS CVT",
            "kategori": "Mobil City Car",
            "harga": 243900000,
            "min": 100000000,
            "max": 350000000,
            "step": 2500000,
            "gambar": "https://images.unsplash.com/photo-1541899481282-d53bffe3c35d?w=600&auto=format&fit=crop"
        },
        {
            "nama": "Drone DJI Mavic 3 Pro Cine Combo",
            "kategori": "Drone Sinematik",
            "harga": 53900000,
            "min": 20000000,
            "max": 80000000,
            "step": 500000,
            "gambar": "https://images.unsplash.com/photo-1508614589041-895b88991e3e?w=600&auto=format&fit=crop"
        },
    ]
}

def format_rupiah(nominal):
    return f"Rp {nominal:,.0f}".replace(",", ".")

def get_level_data(ronde=1):
    bank = BANK_BARANG_LEVEL5.get(ronde, BANK_BARANG_LEVEL5[1])
    item = random.choice(bank)
    
    soal_dict = {
        "nama": item["nama"],
        "kategori": item["kategori"],
        "harga": item["harga"],
        "min": item["min"],
        "max": item["max"],
        "step": item["step"],
        "gambar": item.get("gambar", "")
    }
    
    opsi_config = [item["min"], item["max"], item["step"]]
    jawaban_benar = format_rupiah(item["harga"])
    
    return soal_dict, opsi_config, jawaban_benar
