"""Assemble each example to disk, then run its binary through the CLI."""
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent
cli = [sys.executable, str(root / "dial8.py")]
with tempfile.TemporaryDirectory() as folder:
    for name, data, expected in [("sum", "", "10\n"), ("parity", "13\n", "1\n"),
                                 ("wrap", "", "255\n0\n")]:
        binary = Path(folder) / (name + ".bin")
        subprocess.run(cli + ["asm", root / "examples" / (name + ".asm"), binary], check=True)
        result = subprocess.run(cli + ["exec", binary], input=data, capture_output=True,
                                text=True, check=True)
        print(f"{name}.asm | input {data.strip() or '(none)'}")
        print("Machine bytes:", binary.read_bytes().hex(" "))
        print("Output:")
        print(result.stdout, end="")
        if result.stdout != expected:
            raise SystemExit("Unexpected output")
        print()
