import random

# Level 3 — Emoji Cipher
# Ronde 1: Pop Culture Sangat Populer & Langsung Ditebak
SOAL_EASY = [
    ("🧙‍♂️ ⚡ 🧹", "Penyihir muda berbekas luka kilat di dahi?", ["Harry Potter", "Percy Jackson", "Doctor Strange", "Narnia"], "Harry Potter"),
    ("🚢 🧊 🎻", "Kisah cinta Jack & Rose di atas kapal samudra?", ["Titanic", "Poseidon", "Pirates of the Caribbean", "Life of Pi"], "Titanic"),
    ("🦕 🦖 🌴", "Taman rekreasi berisi dinosaurus hidup?", ["Jurassic Park", "King Kong", "Godzilla", "Ice Age"], "Jurassic Park"),
    ("🤖 🚗 🌌", "Robot alien Autobot yang bisa berubah jadi mobil?", ["Transformers", "Real Steel", "Pacific Rim", "WALL-E"], "Transformers"),
    ("🕷️ 🦸 🕸️", "Superhero penembak jaring laba-laba?", ["Spider-Man", "Batman", "Iron Man", "Superman"], "Spider-Man"),
    ("👹 🥑 🏰", "Ogre hijau ramah yang tinggal di rawa?", ["Shrek", "Monsters Inc", "Despicable Me", "Megamind"], "Shrek"),
    ("🤠 👨‍🚀 🧸", "Petualangan mainan hidup Woody dan Buzz?", ["Toy Story", "A Bug's Life", "Monsters Inc", "Up"], "Toy Story"),
]

# Ronde 2: Populer & Perlu Sedikit Asosiasi Logika
SOAL_MEDIUM = [
    ("🧠 🔴 🔵 🟡", "Petualangan emosi (Emotions) di dalam pikiran?", ["Inside Out", "Soul", "Coco", "Elemental"], "Inside Out"),
    ("🏴‍☠️ ⚓ 🦜", "Petualangan Kapten Jack Sparrow di lautan?", ["Pirates of the Caribbean", "Peter Pan", "Moana", "Uncharted"], "Pirates of the Caribbean"),
    ("🏎️ 💨 👨‍👩‍👧‍👦", "Balapan mobil penuh aksi & filosofi 'Family'?", ["Fast & Furious", "Need for Speed", "Cars", "Gran Turismo"], "Fast & Furious"),
    ("🎈 🏠 👴", "Kakek terbang membawa rumahnya pakai ribuan balon?", ["Up", "Despicable Me", "The Lorax", "Cloudy with a Chance of Meatballs"], "Up"),
    ("🦑 🔴 🔢", "Serial kompetisi bertahan hidup taruhan nyawa di Korea?", ["Squid Game", "Alice in Borderland", "Money Heist", "All of Us Are Dead"], "Squid Game"),
    ("🏹 🎯 🔥", "Katniss Everdeen bertarung di arena kompetisi distrik?", ["The Hunger Games", "Divergent", "The Maze Runner", "Twilight"], "The Hunger Games"),
    ("💰 🎭 🇪🇸", "Aksi perampokan bank cetak uang bermasker Dalí?", ["Money Heist", "Lupin", "Ocean's Eleven", "Now You See Me"], "Money Heist"),
]

# Ronde 3: Judul Terkenal dengan Emoji Lebih Analitis & Menantang
SOAL_HARD = [
    ("🌀 💭 ⏳", "Mencuri rahasia lewat mimpi dalam mimpi?", ["Inception", "Interstellar", "Tenet", "Shutter Island"], "Inception"),
    ("🕶️ 💊 🟩", "Neo memilih pil merah untuk keluar dari simulasi?", ["The Matrix", "Ready Player One", "Tron", "Minority Report"], "The Matrix"),
    ("💣 ⚛️ 👨‍🔬", "Kisah penciptaan bom atom pertama di dunia?", ["Oppenheimer", "The Imitation Game", "Chernobyl", "A Beautiful Mind"], "Oppenheimer"),
    ("🤡 🃏 🌃", "Kisah kelam Arthur Fleck menjadi penjahat Gotham?", ["Joker", "The Dark Knight", "Suicide Squad", "Venom"], "Joker"),
    ("🏠 🍜 🌧️", "Kisah dua keluarga beda kelas sosial di Korea?", ["Parasite", "Train to Busan", "Minari", "Decision to Leave"], "Parasite"),
    ("👊 🧼 🤫", "Aturan pertama: Dilarang membicarakan klub pertarungan ini!", ["Fight Club", "Pulp Fiction", "Taxi Driver", "American Psycho"], "Fight Club"),
    ("📖 🍎 🧛‍♂️", "Cinta gadis manusia Bella dengan vampir Edward?", ["Twilight", "The Vampire Diaries", "Underworld", "Warm Bodies"], "Twilight"),
]

def get_level_data(ronde=1):
    if ronde == 1:
        bank = SOAL_EASY
    elif ronde == 2:
        bank = SOAL_MEDIUM
    else:
        bank = SOAL_HARD
        
    emoji, pertanyaan, opsi, jawaban_benar = random.choice(bank)
    soal_tampil = f"{emoji}\n{pertanyaan}"
    opsi_jawaban = list(opsi)
    random.shuffle(opsi_jawaban)
    return soal_tampil, opsi_jawaban, jawaban_benar
