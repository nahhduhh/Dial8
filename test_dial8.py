import io
import unittest
from dial8 import DialError, assemble, decode, execute


class DialTests(unittest.TestCase):
    def output(self, source, data=""):
        out = io.StringIO()
        execute(assemble(source), io.StringIO(data), out)
        return out.getvalue()

    def test_all_opcodes(self):
        source = """halt
set 1
ld 2
st 3
addi 4
subi 5
add 6
andi 7
xori 8
jmp 9
jz 10
jnz 11
out
in"""
        expected = "0000 0101 0202 0303 0404 0505 0606 0707 0808 0909 0a0a 0b0b 0c00 0d00"
        self.assertEqual(assemble(source), bytes.fromhex(expected))

    def test_address_255(self):
        self.assertEqual(self.output("SET 42\nST 255\nSET 0\nLD 255\nOUT\nHALT"), "42\n")

    def test_negative_wrap(self):
        self.assertEqual(self.output("SUBI 1\nOUT\nHALT"), "255\n")

    def test_logic(self):
        self.assertEqual(self.output("SET 15\nANDI 6\nXORI 3\nOUT\nHALT"), "5\n")

    def test_branch_paths(self):
        src = "IN\nJZ zero\nJNZ end\nzero: SET 9\nJNZ end\nSET 8\nend: OUT\nHALT"
        self.assertEqual(self.output(src, "0"), "9\n")
        self.assertEqual(self.output(src, "7"), "7\n")
        self.assertEqual(self.output("JNZ end\nSET 5\nend: OUT\nHALT"), "5\n")

    def test_last_instruction(self):
        self.assertEqual(self.output("jmp 255\n" + "out\n" * 254 + "halt"), "")

    def test_fallthrough(self):
        with self.assertRaisesRegex(DialError, "^pc 1: fetch outside program$"):
            self.output("set 0")

    def test_assembly_errors(self):
        cases = [("", "empty program"), ("x: in\nx: out", "line 2: duplicate label x"),
                 ("OUT 1", "line 1: expected 0 operands"), ("SET", "line 1: expected 1 operand"),
                 ("MUL", "line 1: unknown instruction MUL"), ("JMP 1", "line 1: target outside program"),
                 ("JMP end\nend:", "line 1: target outside program"),
                 ("halt\n" * 257, "line 257: program too long")]
        for source, message in cases:
            with self.subTest(message=message), self.assertRaises(DialError) as caught:
                assemble(source)
            self.assertEqual(str(caught.exception), message)

    def test_binary_length(self):
        for binary in [b"", b"x", bytes(514)]:
            with self.subTest(size=len(binary)), self.assertRaisesRegex(DialError, "^invalid binary length$"):
                decode(binary)

    def test_binary_fields(self):
        for raw, message in [("ff00", "invalid opcode"), ("0001", "reserved operand must be zero"),
                             ("0901", "target outside program")]:
            with self.subTest(raw=raw), self.assertRaises(DialError) as caught:
                decode(bytes.fromhex(raw))
            self.assertEqual(str(caught.exception), "pc 0: " + message)

    def test_missing_input(self):
        with self.assertRaisesRegex(DialError, "^pc 0: expected input byte 0..255$"):
            self.output("in\nhalt")

    def test_loop_limit(self):
        with self.assertRaisesRegex(DialError, "^pc 0: step limit reached$"):
            execute(assemble("jmp 0"), io.StringIO(), io.StringIO(), limit=3)
