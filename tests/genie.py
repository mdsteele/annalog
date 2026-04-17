#=============================================================================#
# Copyright 2022 Matthew D. Steele <mdsteele@alum.mit.edu>                    #
#                                                                             #
# This file is part of Annalog.                                               #
#                                                                             #
# Annalog is free software: you can redistribute it and/or modify it under    #
# the terms of the GNU General Public License as published by the Free        #
# Software Foundation, either version 3 of the License, or (at your option)   #
# any later version.                                                          #
#                                                                             #
# Annalog is distributed in the hope that it will be useful, but WITHOUT ANY  #
# WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS   #
# FOR A PARTICULAR PURPOSE.  See the GNU General Public License for more      #
# details.                                                                    #
#                                                                             #
# You should have received a copy of the GNU General Public License along     #
# with Annalog.  If not, see <http://www.gnu.org/licenses/>.                  #
#=============================================================================#

import sys

#=============================================================================#

GENIE_CODES = [
    'PAXEKUTZ',  # prevent death from damage
    'ATXASLSZ',  # prevent all damage
    'GZXEVLAX',  # don't drop flowers when injured
    'ZLXEELIA',  # die in one hit
    'AAOZAAGA',  # allow use of unpowered machines
    'AVUZLPVZ',  # ignore machine errors
    'AAKXTAZA',  # start with B register available
    'APXZKZEL',  # machines always have maximum RAM
    'AAKXOGPA',  # most machines move faster
    'APOXLTAT',  # rapid-fire cannon machines
    'AEOXKOYL',  # launcher machines have infinite ammo
    'UYSZLXKN',  # super jump
    'XYSZLXKN',  # mega-jump
    'OYSZLXKN',  # super mega-jump
    'AAUZGXYX',  # jump in mid-air
    'AVKZYZSA',  # dive deeper underwater
    'ENVZUYEI',  # reveal entire minimap
    'AAKLAUZA',  # reveal all papers
    'OAEZLAPA',  # reverse gravity
    'YAXXZPAO',  # coyote physics
    'AVEONPXZ',  # freeze speedrun timer
    'AONXIIEI',  # crabs don't turn around randomly
    'OYOZYEOL',  # remove all crabs from the game
]

GENIE_CHARS = 'APZLGITYEOXUKSVN'
GENIE_VALUES = {char: index for index, char in enumerate(GENIE_CHARS)}

INES_HEADER_SIZE = 0x10

NUM_PRG_BANKS = 0x20
PRG_BANK_SIZE = 0x2000
PRG_BANK_NAMES = [
    'PRGC_00',
    'PRGA_01',
    'PRGC_02',
    'PRGA_03',
    'PRGC_04',
    'PRGA_05',
    'PRGC_06',
    'PRGA_07',
    'PRGC_08',
    'PRGA_09',
    'PRGC_0A',
    'PRGA_0B',
    'PRGC_0C',
    'PRGA_0D',
    'PRGC_0E',
    'PRGA_0F',
    'PRGC_10',
    'PRGA_11',
    'PRGC_12',
    'PRGA_13',
    'PRGC_14',
    'PRGA_15',
    'PRGC_16',
    'PRGA_17',
    'PRGC_18',
    'PRGA_19',
    'PRGC_1A',
    'PRGA_1B',
    'PRGC_1C',
    'PRGA_1D',
    'PRG8',
    'PRGE',
]
assert len(PRG_BANK_NAMES) == NUM_PRG_BANKS

NUM_CHR_BANKS = 0x80
CHR_BANK_SIZE = 0x400

#=============================================================================#

def bank_start_addr(bank_name):
    if bank_name.startswith('PRG8'):
        return 0x8000
    elif bank_name.startswith('PRGA'):
        return 0xa000
    elif bank_name.startswith('PRGC'):
        return 0xc000
    elif bank_name.startswith('PRGE'):
        return 0xe000
    else: assert False

def load_bank_datas():
    with open('out/annalog.nes', 'rb') as file:
        rom_data = file.read()
    assert len(rom_data) == (INES_HEADER_SIZE +
                             PRG_BANK_SIZE * NUM_PRG_BANKS +
                             CHR_BANK_SIZE * NUM_CHR_BANKS)
    bank_starts = [INES_HEADER_SIZE + PRG_BANK_SIZE * i
                   for i in range(NUM_PRG_BANKS)]
    return [rom_data[s:s + PRG_BANK_SIZE] for s in bank_starts]

def decode_genie(code):
    assert len(code) == 8
    nibbles = [GENIE_VALUES[char] for char in code]
    assert nibbles[2] & 8 != 0
    address = (((nibbles[1] & 8) <<  4) |
               ((nibbles[2] & 7) <<  4) |
               ((nibbles[3] & 8) <<  0) |
               ((nibbles[3] & 7) << 12) |
               ((nibbles[4] & 8) <<  8) |
               ((nibbles[4] & 7) <<  0) |
               ((nibbles[5] & 7) <<  8) |
               0x8000)
    old_byte = (((nibbles[5] & 8) << 0) |
                ((nibbles[6] & 8) << 4) |
                ((nibbles[6] & 7) << 0) |
                ((nibbles[7] & 7) << 4))
    new_byte = (((nibbles[0] & 8) << 4) |
                ((nibbles[0] & 7) << 0) |
                ((nibbles[1] & 7) << 4) |
                ((nibbles[7] & 8) << 0))
    return (address, old_byte, new_byte)

def validate_genie_code(code, bank_datas):
    (address, old_byte, new_byte) = decode_genie(code)
    valid_targets = []
    for (index, bank_data) in enumerate(bank_datas):
        bank_name = PRG_BANK_NAMES[index]
        bank_start = bank_start_addr(bank_name)
        if not (bank_start <= address < bank_start + PRG_BANK_SIZE):
            continue
        actual_byte = bank_data[address - bank_start]
        if actual_byte == old_byte:
            valid_targets.append(bank_name)
    if not valid_targets:
        print(f"GENIE: Code {code} did not match anything")
        return True  # failure
    if len(valid_targets) > 1:
        print(f"GENIE: Code {code} matched against multiple banks:")
        for bank in valid_targets:
            print(f"    {bank}")
        return True  # failure
    return False  # success

def run_tests():
    failed = False
    bank_datas = load_bank_datas()
    for code in GENIE_CODES:
        failed |= validate_genie_code(code, bank_datas)
    return failed

#=============================================================================#

if __name__ == '__main__':
    sys.exit(run_tests())

#=============================================================================#
