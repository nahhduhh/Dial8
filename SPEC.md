# Dial-8 | Module 1 language specification

Dial-8 is a teaching machine for tracing how a loop changes a register and memory. An accumulator keeps arithmetic instructions short enough to encode and decode by hand. Programs can read a byte, transform it and print the result.

## Machine model

A is the only programmer-visible data register. A and each of the 256 data RAM cells hold an unsigned 8-bit word. All start at zero. Program memory is separate, read-only during execution, and holds 1 to 256 instructions. PC starts at instruction index 0. After a normal instruction PC advances one index. A taken jump replaces that next index. HALT ends execution immediately. Fetching past the program is an error, including falling through instruction 255. There is no stack or status register. Both conditional jumps inspect A directly and preserve it. Arithmetic stores the low eight bits of the result. Memory changes only on ST.

## Source and binary format

Use one instruction per line. A semicolon begins a comment. Blank lines are ignored. A label starts with an ASCII letter or underscore, continues with letters, digits or underscores, and ends with a colon. It may stand alone or precede an instruction. It names the index of the next instruction. Labels are case-sensitive and unique. Mnemonics are case-insensitive. Separate a mnemonic and its single operand with whitespace. Byte operands are unsigned decimal digits, including leading zeros. Branches accept a label or decimal instruction index. Every branch target must identify an instruction in this program.

Each instruction is two bytes in file order: opcode first, operand second. No header or padding occurs between instructions. In the table, n is an immediate byte, m a RAM address, t an absolute instruction index. All range from 0 to 255. For operand-free instructions the second byte must be zero. Distinct opcode bytes distinguish every instruction.

| Source syntax | Opcode bits | Operand byte | Effect |
|---|---|---|---|
| HALT | 00000000 | 0 | Stop successfully. |
| SET n | 00000001 | n | A ← n. |
| LD m | 00000010 | m | A ← RAM[m]. |
| ST m | 00000011 | m | RAM[m] ← A. Preserve A. |
| ADDI n | 00000100 | n | A ← (A + n) mod 256. |
| SUBI n | 00000101 | n | A ← (A − n) mod 256. |
| ADD m | 00000110 | m | A ← (A + RAM[m]) mod 256. |
| ANDI n | 00000111 | n | A ← bitwise A AND n. |
| XORI n | 00001000 | n | A ← bitwise A XOR n. |
| JMP t | 00001001 | t | Continue at t. Preserve A. |
| JZ t | 00001010 | t | Continue at t if A equals zero. |
| JNZ t | 00001011 | t | Continue at t if A differs from zero. |
| OUT | 00001100 | 0 | Print A in unsigned decimal followed by a newline. Preserve A. |
| IN | 00001101 | 0 | Read one decimal byte on its own input line into A. Surrounding whitespace is ignored. |

For example, SET 13 is 00000001 00001101 (hex 01 0D). A jump to instruction 2 encodes 09 02 even though that instruction starts at byte offset 4.

## Example programs and expected console output

The examples directory contains the full listings. Each starts on a fresh machine.

| File | Input | Expected output, one value per line | Why |
|---|---|---|---|
| sum.asm | None | 10 | RAM[1] accumulates 4 + 3 + 2 + 1. ST preserves the decremented counter for JNZ. |
| parity.asm | 13 | 1 | ANDI 1 retains only the low bit. With input 12 it prints 0. |
| wrap.asm | None | 255, then 0 | Adding one to 255 wraps to zero. |

## Required errors

Diagnostics go to standard error and the process exits with status 1. Assembly line numbers start at 1. Runtime PCs start at 0. A loader validates the entire binary before execution.

| Invalid case | Exact diagnostic for this case |
|---|---|
| SET -1 or SET 256 on line 1 | line 1: expected byte 0..255 |
| OUT 1 on line 1 | line 1: expected 0 operands |
| SET alone on line 1 | line 1: expected 1 operand |
| MUL on line 1 | line 1: unknown instruction MUL |
| JMP absent on line 1 | line 1: undefined label absent |
| JMP 1 in a one-instruction program | line 1: target outside program |
| Label x defined again on line 2 | line 2: duplicate label x |
| Empty source | empty program |
| A 257th instruction on line 257 | line 257: program too long |
| Binary with zero, odd, or over 512 bytes | invalid binary length |
| FF 00 | pc 0: invalid opcode |
| 00 01 | pc 0: reserved operand must be zero |
| 09 01 as the entire binary | pc 0: target outside program |
| IN at PC 0 with input x, 256, or EOF | pc 0: expected input byte 0..255 |
| SET 1 as the entire program | pc 1: fetch outside program |
| JMP 0 running for 100000 instructions without halting | pc 0: step limit reached |

## Initial automated checks

cases.json records expected results independently of the simulator. check_cases.py drives an implementation through its CLI, compares exact output or diagnostics, and checks the bytes of wrap.asm. From this directory run the following after extracting Module 2 alongside Module 1:

    python check_cases.py ../prototype/dial8.py

Sources and collaboration: Requirements came from the supplied Modules 14–15 assignment. OpenAI ChatGPT (Codex) assisted in brainstorming this proposed ISA, documentation, code, examples and tests. No third-party simulator code was incorporated.
