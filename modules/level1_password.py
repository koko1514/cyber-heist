import random

KATA_EASY = ["KATA", "DATA", "CODE", "USER", "FILE", "NODE", "PORT", "HASH", "BYTE", "LINK"]
KATA_MEDIUM = ["PYTHON", "SYSTEM", "SERVER", "BINARY", "CYBER", "ROUTER", "BUFFER", "SCRIPT", "DOMAIN"]
KATA_HARD = ["DATABASE", "SECURITY", "ENCRYPTION", "PASSWORD", "ALGORITHM", "DEVELOPER", "FIREWALL", "PROTOCOL"]

def acak_kata(kata):
    huruf = list(kata)
    if len(huruf) <= 1:
        return kata
    kata_teracak = kata
    while kata_teracak == kata:
        random.shuffle(huruf)
        kata_teracak = "".join(huruf)
    return kata_teracak

def get_level_data(ronde=1):
    if ronde == 1:
        bank_kata = KATA_EASY
    elif ronde == 2:
        bank_kata = KATA_MEDIUM
    else:
        bank_kata = KATA_HARD
        
    jawaban_benar = random.choice(bank_kata)
    kata_soal = acak_kata(jawaban_benar)
    
    semua_sisa = [k for k in (KATA_EASY + KATA_MEDIUM + KATA_HARD) if k != jawaban_benar and abs(len(k) - len(jawaban_benar)) <= 2]
    pengecoh = random.sample(semua_sisa, 3)
    
    opsi_jawaban = [jawaban_benar] + pengecoh
    random.shuffle(opsi_jawaban)
    return kata_soal, opsi_jawaban, jawaban_benar
