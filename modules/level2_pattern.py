import random

WARNA = {"Merah": "🔴", "Hijau": "🟢", "Kuning": "🟡", "Biru": "🔵"}

def buat_pola(panjang=4):
    return [random.choice(list(WARNA.keys())) for _ in range(panjang)]

def format_pola_teks(pola_list):
    return " - ".join([f"{WARNA[w]} {w}" for w in pola_list])

def get_level_data(ronde=1):
    panjang_pola = 2 + ronde  # Ronde 1: 3, Ronde 2: 4, Ronde 3: 5
    
    pola_benar_list = buat_pola(panjang_pola)
    jawaban_benar = format_pola_teks(pola_benar_list)
    soal_tampil = " ".join([WARNA[w] for w in pola_benar_list])
    
    pengecoh_list = []
    while len(pengecoh_list) < 3:
        pola_acak = buat_pola(panjang_pola)
        pola_formatted = format_pola_teks(pola_acak)
        if pola_formatted != jawaban_benar and pola_formatted not in pengecoh_list:
            pengecoh_list.append(pola_formatted)
            
    opsi_jawaban = [jawaban_benar] + pengecoh_list
    random.shuffle(opsi_jawaban)
    return soal_tampil, opsi_jawaban, jawaban_benar
