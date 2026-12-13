"""Dial-8 assembler and bytecode simulator. Python 3.8+."""
import argparse
import operator
from pathlib import Path
import re
import sys

NAMES = "HALT SET LD ST ADDI SUBI ADD ANDI XORI JMP JZ JNZ OUT IN".split()
OPCODE = {name: index for index, name in enumerate(NAMES)}
NO_OPERAND = {"HALT", "OUT", "IN"}
BRANCH = {"JMP", "JZ", "JNZ"}
LABEL = re.compile(r"([A-Za-z_][A-Za-z_0-9]*):")
ALU = {"ADDI": operator.add, "ADD": operator.add, "SUBI": operator.sub,
       "ANDI": operator.and_, "XORI": operator.xor}


class DialError(ValueError):
    pass


def parse_byte(token, message):
    digits = token.lstrip("0") or "0"
    if not re.fullmatch("[0-9]+", token) or len(digits) > 3 or int(digits) > 255:
        raise DialError(message)
    return int(digits)


def assemble(source):
    labels = {}
    instructions = []
    for number, line in enumerate(source.splitlines(), 1):
        line = line.partition(";")[0].strip()
        label = LABEL.match(line)
        if label:
            name = label[1]
            if name in labels:
                raise DialError(f"line {number}: duplicate label {name}")
            labels[name] = len(instructions)
            line = line[label.end():].strip()
        if line:
            if len(instructions) == 256:
                raise DialError(f"line {number}: program too long")
            instructions.append((number, line.split()))
    if not instructions:
        raise DialError("empty program")
    binary = bytearray()
    for number, tokens in instructions:
        prefix = f"line {number}: "
        name = tokens[0].upper()
        if name not in OPCODE:
            raise DialError(prefix + "unknown instruction " + name)
        count = int(name not in NO_OPERAND)
        if len(tokens) != count + 1:
            raise DialError(prefix + ("expected 1 operand" if count else "expected 0 operands"))
        operand = 0
        if count:
            token = tokens[1]
            if name in BRANCH and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", token):
                if token not in labels:
                    raise DialError(prefix + "undefined label " + token)
                operand = labels[token]
            else:
                operand = parse_byte(token, prefix + "expected byte 0..255")
            if name in BRANCH and operand >= len(instructions):
                raise DialError(prefix + "target outside program")
        binary.extend((OPCODE[name], operand))
    return bytes(binary)


def decode(binary):
    if not 2 <= len(binary) <= 512 or len(binary) % 2:
        raise DialError("invalid binary length")
    program = []
    for pc, (opcode, operand) in enumerate(zip(binary[::2], binary[1::2])):
        prefix = f"pc {pc}: "
        if opcode >= len(NAMES):
            raise DialError(prefix + "invalid opcode")
        name = NAMES[opcode]
        if name in NO_OPERAND and operand:
            raise DialError(prefix + "reserved operand must be zero")
        if name in BRANCH and operand >= len(binary) // 2:
            raise DialError(prefix + "target outside program")
        program.append((name, operand))
    return program


def execute(binary, stdin, stdout, limit=100000):
    program = decode(binary)
    ram = [0] * 256
    acc = pc = 0
    for _ in range(limit):
        if pc >= len(program):
            raise DialError(f"pc {pc}: fetch outside program")
        name, operand = program[pc]
        next_pc = pc + 1
        if name == "HALT":
            return
        if name == "SET":
            acc = operand
        elif name == "LD":
            acc = ram[operand]
        elif name == "ST":
            ram[operand] = acc
        elif name in ALU:
            value = ram[operand] if name == "ADD" else operand
            acc = ALU[name](acc, value) % 256
        elif name == "IN":
            acc = parse_byte(stdin.readline().strip(), f"pc {pc}: expected input byte 0..255")
        elif name == "OUT":
            print(acc, file=stdout)
        elif name == "JMP" or (name == "JZ" and acc == 0) or (name == "JNZ" and acc != 0):
            next_pc = operand
        pc = next_pc
    raise DialError(f"pc {pc}: step limit reached")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("run", "asm", "exec"):
        command = commands.add_parser(name)
        command.add_argument("input", type=Path)
        if name == "asm":
            command.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "exec":
            binary = args.input.read_bytes()
        else:
            binary = assemble(args.input.read_text(encoding="utf-8"))
        if args.command == "asm":
            args.output.write_bytes(binary)
        else:
            execute(binary, sys.stdin, sys.stdout)
    except (DialError, OSError, UnicodeError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
