def bfloat16_to_float(bf16):
    s = (bf16 >> 15) & 1
    e = (bf16 >> 7) & 0xFF
    f = bf16 & 0x7F
    if e == 0xFF: return float('nan') if f else (-1)**s * float('inf')
    if e == 0: return (-1)**s * (f/128) * 2**-126
    return (-1)**s * (1 + f/128) * 2**(e-127)