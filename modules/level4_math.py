import random

def get_level_data(ronde=1):
    ops = ["+", "-", "*"]
    
    if ronde == 1:
        A = random.randint(5, 15)
        B = random.randint(2, 6)
        C = random.randint(3, 10)
    elif ronde == 2:
        A = random.randint(12, 30)
        B = random.randint(4, 12)
        C = random.randint(8, 20)
    else:
        A = random.randint(25, 50)
        B = random.randint(6, 15)
        C = random.randint(15, 35)
        
    op1 = random.choice(ops)
    op2 = random.choice(["+", "-"])
    
    teks_operasi = f"{A} {op1} {B} {op2} {C}"
    kunci_int = eval(teks_operasi)
    
    pilihan = {kunci_int}
    while len(pilihan) < 4:
        selisih = random.randint(-10 * ronde, 10 * ronde)
        if selisih != 0:
            pilihan.add(kunci_int + selisih)
            
    opsi_jawaban = [str(x) for x in pilihan]
    random.shuffle(opsi_jawaban)
    teks_soal = f"{A} {op1.replace('*', '×')} {B} {op2} {C} = ?"
    kunci_jawaban = str(kunci_int)
    return teks_soal, opsi_jawaban, kunci_jawaban
