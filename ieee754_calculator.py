"""
Calculadora IEEE 754 (precisao simples, 32 bits)
Disciplina: Calculo Numerico - Ponto Flutuante
Autor: Raul Bandini
"""

def parte_inteira_para_binario(n: int) -> str:
    if n == 0:
        return "0"
    digitos = ""
    while n > 0:
        digitos = str(n % 2) + digitos
        n //= 2
    return digitos


def parte_fracionaria_para_binario(frac: float, precisao: int = 30) -> str:
    digitos = ""
    for _ in range(precisao):
        frac *= 2
        bit = int(frac)
        digitos += str(bit)
        frac -= bit
        if frac == 0:
            break
    return digitos


def normalizar(bin_inteiro: str, bin_fracionario: str):
    binario_completo = bin_inteiro + bin_fracionario
    primeiro_um = binario_completo.index("1")
    expoente = len(bin_inteiro) - 1 - primeiro_um
    mantissa_bits = binario_completo[primeiro_um + 1:]
    return mantissa_bits, expoente


def decimal_para_ieee754(x: float):
    sinal = "1" if x < 0 else "0"
    x = abs(x)
    parte_int = int(x)
    parte_frac = x - parte_int
    bin_int = parte_inteira_para_binario(parte_int)
    bin_frac = parte_fracionaria_para_binario(parte_frac, precisao=40)

    if parte_int == 0 and parte_frac == 0:
        return "0", "0" * 8, "0" * 23, "0" * 32

    mantissa_bits, expoente = normalizar(bin_int, bin_frac)
    expoente_com_bias = expoente + 127
    exp_bin = format(expoente_com_bias, "08b")

    mantissa_bits = mantissa_bits.ljust(24, "0")
    mantissa_23 = mantissa_bits[:23]
    bit_de_corte = mantissa_bits[23]
    if bit_de_corte == "1":
        mantissa_int = int(mantissa_23, 2) + 1
        if mantissa_int >= (1 << 23):
            mantissa_int = 0
            expoente_com_bias += 1
            exp_bin = format(expoente_com_bias, "08b")
        mantissa_23 = format(mantissa_int, "023b")

    binario_32 = sinal + exp_bin + mantissa_23
    return sinal, exp_bin, mantissa_23, binario_32


def ieee754_para_decimal(sinal: str, exp_bin: str, mantissa: str) -> float:
    s = -1.0 if sinal == "1" else 1.0
    expoente = int(exp_bin, 2) - 127
    if exp_bin == "0" * 8 and mantissa == "0" * 23:
        return 0.0
    valor_mantissa = 1.0
    for i, bit in enumerate(mantissa):
        if bit == "1":
            valor_mantissa += 2 ** (-(i + 1))
    return s * valor_mantissa * (2 ** expoente)


def mostrar_campos(nome: str, x: float):
    sinal, exp_bin, mantissa, bin32 = decimal_para_ieee754(x)
    reconstituido = ieee754_para_decimal(sinal, exp_bin, mantissa)
    print(f"\n--- {nome} = {x} ---")
    print(f"  Sinal     (1 bit) : {sinal}")
    print(f"  Expoente  (8 bits): {exp_bin}  (decimal com bias: {int(exp_bin,2)}, expoente real: {int(exp_bin,2)-127})")
    print(f"  Mantissa (23 bits): {mantissa}")
    print(f"  Binario completo (32 bits): {bin32}")
    print(f"  Valor reconstituido a partir do IEEE 754: {reconstituido}")
    return sinal, exp_bin, mantissa, bin32, reconstituido


def arredondar_para_precisao_simples(x: float) -> float:
    sinal, exp_bin, mantissa, _ = decimal_para_ieee754(x)
    return ieee754_para_decimal(sinal, exp_bin, mantissa)


def calculadora_ieee754(a: float, b: float, operacao: str = "+"):
    print("=" * 70)
    print(f"OPERACAO SOLICITADA: {a} {operacao} {b}")
    print("=" * 70)
    mostrar_campos("a", a)
    mostrar_campos("b", b)

    a32 = arredondar_para_precisao_simples(a)
    b32 = arredondar_para_precisao_simples(b)

    if operacao == "+":
        resultado_bruto = a32 + b32
    elif operacao == "-":
        resultado_bruto = a32 - b32
    else:
        raise ValueError("operacao deve ser '+' ou '-'")

    resultado_ieee = arredondar_para_precisao_simples(resultado_bruto)

    print("\n--- Resultado da CALCULADORA IEEE 754 (simulando 32 bits) ---")
    sinal_r, exp_r, mant_r, bin32_r = decimal_para_ieee754(resultado_ieee)
    print(f"  Resultado decimal: {resultado_ieee!r}")
    print(f"  Binario IEEE 754 : {bin32_r}")

    resultado_normal = a + b if operacao == "+" else a - b
    print("\n--- Resultado da OPERACAO NORMAL da linguagem (double, 64 bits) ---")
    print(f"  a {operacao} b = {resultado_normal!r}")

    print("\n--- COMPARACAO ---")
    iguais = resultado_ieee == resultado_normal
    print(f"  Resultados identicos? {iguais}")
    if not iguais:
        diferenca = resultado_normal - resultado_ieee
        print(f"  Diferenca (double - ieee32): {diferenca!r}")

    return resultado_ieee, resultado_normal


if __name__ == "__main__":
    print("############################################################")
    print("PARTE 1 - CONVERSAO MANUAL DE TRES NUMEROS PARA IEEE 754")
    print("############################################################")
    numeros_parte1 = [13.375, -6.1, 1000000.5]
    for n in numeros_parte1:
        mostrar_campos("numero", n)

    print("\n\n############################################################")
    print("PARTE 2 - CALCULADORA IEEE 754 (entrada de dois numeros)")
    print("############################################################")

    a = 0.1
    b = 0.2
    calculadora_ieee754(a, b, "+")

    print("\n")
    a2 = 10.5
    b2 = 0.3
    calculadora_ieee754(a2, b2, "-")
