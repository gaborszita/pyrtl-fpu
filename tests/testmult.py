a = 2151949919;
b = 2160953785;

exponent_1 = (a >> 23) & 0xFF
exponent_2 = (b >> 23) & 0xFF
mantissa_1 = a & 0x7FFFFF
mantissa_2 = b & 0x7FFFFF

#exponent_1 = 0b00100011
#exponent_2 = 0b00100100

#mantissa_1 = 0b11011111000011101100111
#mantissa_2 = 0b00001101100101010101101

mantissa_1 |= (1 << 23)
mantissa_2 |= (1 << 23)

mantissa_1 *= 8
mantissa_2 *= 8

diff = exponent_2 - exponent_1
print("Exponent Difference:", diff)

mantissa_1_shifted = mantissa_1 >> diff
print("Mantissa 1 Shifted:", bin(mantissa_1_shifted))
print("Mantissa 2:        ", bin(mantissa_2))

mantissa_sum = mantissa_2 + mantissa_1_shifted
print("Mantissa Sum:", bin(mantissa_sum))

#11100000110111110011000
#0001111101000111001100000

#Expected:
#11100000110111110011000
#1110000011011111010

# 

#11100000110111110010000

# expected:
#11100000110111110011000



# Python calculated result:
# 11100000110111110011000
# c++ calculated (correct) result:
# 11100000110111110011000