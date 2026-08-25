import streamlit as st

# ==========================================
# DICCIONARIOS DE MAPEO HEXADECIMAL MANUAL
# ==========================================
HEX_MAP = {
    0: '0', 1: '1', 2: '2', 3: '3', 4: '4', 5: '5', 6: '6', 7: '7',
    8: '8', 9: '9', 10: 'A', 11: 'B', 12: 'C', 13: 'D', 14: 'E', 15: 'F'
}

REV_HEX_MAP = {v: k for k, v in HEX_MAP.items()}

# ==========================================
# FASE 2: MOTOR DE CONVERSIÓN (NODO CENTRAL)
# ==========================================

def a_decimal(cadena_num: str, base_origen: int) -> int:
    """Convierte cualquier base a Decimal usando el Teorema Fundamental de la Numeración."""
    cadena_num = cadena_num.upper().strip()
    if base_origen == 16 and cadena_num.startswith("0X"):
        cadena_num = cadena_num[2:]
    if not cadena_num:
        raise ValueError("Debe ingresar un número válido")

    decimal_val = 0
    longitud = len(cadena_num)
    
    for i, char in enumerate(cadena_num):
        if char in REV_HEX_MAP:
            digito = REV_HEX_MAP[char]
        else:
            raise ValueError(f"Carácter inválido '{char}' para la base {base_origen}")
            
        if digito >= base_origen:
            raise ValueError(f"El dígito '{char}' no pertenece a la base {base_origen}")
            
        potencia = longitud - 1 - i
        decimal_val += digito * (base_origen ** potencia)
        
    return decimal_val

def desde_decimal(numero_dec: int, base_destino: int) -> str:
    """Convierte Decimal a cualquier base usando Divisiones Sucesivas."""
    if numero_dec == 0:
        return "0"
        
    residuos = []
    actual = numero_dec
    
    while actual > 0:
        residuo = actual % base_destino
        residuos.append(HEX_MAP[residuo])
        actual = actual // base_destino
        
    residuos.reverse()
    return "".join(residuos)

# ==========================================
# FASE 1: VALIDADOR DE ARQUITECTURA Y PADDING
# ==========================================

def aplicar_padding_y_validar(val_decimal: int, bits: int):
    """Valida desbordamiento (Overflow) y aplica relleno de ceros."""
    max_val = (2 ** bits) - 1
    if val_decimal < 0 or val_decimal > max_val:
        raise ValueError(f"Overflow / Desbordamiento de Registro: El valor excede el máximo permitido para {bits} bits ({max_val}).")
    
    # Conversiones
    bin_str = desde_decimal(val_decimal, 2)
    oct_str = desde_decimal(val_decimal, 8)
    dec_str = str(val_decimal)
    hex_str = desde_decimal(val_decimal, 16)
    
    # Aplicar Padding (Relleno) según el tamaño de la palabra
    bin_padded = bin_str.zfill(bits)
    
    return bin_padded, oct_str, dec_str, hex_str

# ==========================================
# FASE 3: CAPA DE ARITMÉTICA LÓGICA (ALU)
# ==========================================

def alu_bit_a_bit(bin1: str, bin2: str, operacion: str) -> str:
    """Simula una ALU procesando compuertas lógicas índice por índice."""
    max_len = max(len(bin1), len(bin2))
    b1 = bin1.zfill(max_len)
    b2 = bin2.zfill(max_len)
    
    resultado = []
    for i in range(max_len):
        bit1 = int(b1[i])
        bit2 = int(b2[i])
        
        if operacion == "AND":
            res_bit = bit1 & bit2
        elif operacion == "OR":
            res_bit = bit1 | bit2
        elif operacion == "XOR":
            res_bit = bit1 ^ bit2
        else:
            res_bit = 0
            
        resultado.append(str(res_bit))
        
    return "".join(resultado)

# ==========================================
# INTERFAZ DE USUARIO (STREAMLIT)
# ==========================================

st.title("⚡ Calculadora de Arquitectura y Conversión de Bases")
st.caption("Asignatura: Electrónica Digital — Ingeniería de Sistemas (CUL)")

tabs = st.tabs(["Módulo de Conversión", "Módulo ALU (Lógica Bit a Bit)"])

# TAB 1: CONVERSIÓN Y REGISTROS
with tabs[0]:
    st.subheader("1. Entrada de Datos y Arquitectura")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        num_input = st.text_input("Número a procesar:", value="5")
    with col2:
        base_sel = st.selectbox("Base de Origen:", ["Decimal", "Binario", "Octal", "Hexadecimal"])
    with col3:
        bits_sel = st.selectbox("Tamaño de Palabra (Bits):", [8, 16, 32, 64], format_func=lambda x: f"{x} bits")
        
    map_bases = {"Binario": 2, "Octal": 8, "Decimal": 10, "Hexadecimal": 16}
    
    if st.button("Procesar y Convertir"):
        try:
            base_origen = map_bases[base_sel]
            # Paso 1: Convertir a decimal (Nodo Central)
            val_dec = a_decimal(num_input, base_origen)
            
            # Paso 2: Validar Overflow y aplicar Padding
            b_res, o_res, d_res, h_res = aplicar_padding_y_validar(val_dec, bits_sel)
            
            st.success(" Conversión realizada con éxito")
            st.subheader("2. Panel de Registros (Salida Multibase)")
            
            r_col1, r_col2 = st.columns(2)
            with r_col1:
                st.text_input(" Base 2 (Binario con Padding):", value=b_res, disabled=True)
                st.text_input(" Base 8 (Octal):", value=o_res, disabled=True)
            with r_col2:
                st.text_input(" Base 10 (Decimal):", value=d_res, disabled=True)
                st.text_input(" Base 16 (Hexadecimal):", value=h_res, disabled=True)
                
        except ValueError as e:
            st.error(f"⚠️ Error: {str(e)}")

# TAB 2: ALUM
with tabs[1]:
    st.subheader("Simulador de Compuertas Lógicas Bit a Bit")
    
    col_a, col_b = st.columns(2)
    with col_a:
        bin_a = st.text_input("Operando A (Binario):", value="1010")
    with col_b:
        bin_b = st.text_input("Operando B (Binario):", value="1100")
        
    op_sel = st.selectbox("Operación Lógica:", ["AND", "OR", "XOR"])
    
    if st.button("Calcular ALU"):
        if set(bin_a).issubset({'0', '1'}) and set(bin_b).issubset({'0', '1'}):
            res_alu = alu_bit_a_bit(bin_a, bin_b, op_sel)
            st.code(f"A:   {bin_a.zfill(max(len(bin_a), len(bin_b)))}\nB:   {bin_b.zfill(max(len(bin_a), len(bin_b)))}\nRES: {res_alu}", language="text")
        else:
            st.error("Ambos operandos deben ser cadenas binarias válidas (solo 0s y 1s).")