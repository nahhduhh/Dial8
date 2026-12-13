# Dial-8 | Module 2 prototype

## Run the demonstration

Extract the ZIP, open a terminal in the prototype folder, and run:

    python demo.py

Use Python 3.8 or newer. On Windows, py can replace python. On macOS or Linux, use python3 if needed. The project uses the Python standard library and runs from source without a build step.

The demo assembles each example into a temporary binary, prints its bytes, executes that file, and checks the output. In parity.asm, the input 13 is binary 00001101. ANDI 1 retains the rightmost bit, so OUT prints 1. To demonstrate the difference live, run:

    python dial8.py run examples/parity.asm

Type 12 and press Enter at the blank input line. The program prints 0.

## Assemble and execute separately

    python dial8.py asm examples/sum.asm sum.bin
    python dial8.py exec sum.bin

These commands produce a 24-byte program and print 10. The branch at index 8 encodes as 0B 02. After the counter falls to zero, JNZ falls through to the final LD, OUT and HALT.

## Repeat the tests

    python -m unittest -v
    python check_cases.py dial8.py

The first command runs the prototype tests. The second checks the seven Module 1 acceptance cases through the public CLI. A failing test returns a nonzero process status. results.txt contains the recorded test results and example outputs.

## Progress report

**Completed.** The two-pass assembler resolves forward and backward labels, checks operands and emits raw bytes for all 14 instructions. The simulator validates and decodes those bytes, executes branches and arithmetic, reads decimal input and prints output. All three example binaries produced their expected output. All 12 unit tests and seven specification cases passed.

**Design decisions and deviations.** The separate instruction and data memories let a program use RAM address 0 without overwriting its first instruction. The instruction-index branch operand lets one byte address every instruction. The simulator caps execution at 100000 steps to make infinite loops diagnosable. These behaviors match the supplied Dial-8 Module 1 design. This prototype uses the custom simulator option.


**Remaining.** Confirm the design, implementation route and allowed collaboration against course requirements before submission.

**Sources and collaboration.** The supplied Modules 14–15 assignment defined the deliverables. OpenAI ChatGPT (Codex) assisted in brainstorming the proposed design, source code, tests and documentation, and ran the recorded checks. No third-party simulator code was incorporated.
