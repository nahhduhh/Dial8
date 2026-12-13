"""Run the specification vectors against a Dial-8 command-line implementation."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def check(tool):
    cases = json.loads((ROOT / "cases.json").read_text())
    with tempfile.TemporaryDirectory() as folder:
        for case in cases:
            source = Path(folder) / "case.asm"
            if "file" in case:
                source = ROOT / "examples" / case["file"]
            else:
                source.write_text(case["source"])
            result = subprocess.run([sys.executable, tool, "run", source],
                                    input=case.get("input", ""), capture_output=True, text=True)
            actual = (result.returncode, result.stdout, result.stderr)
            expected = (1, "", case["error"] + "\n") if "error" in case else (0, case["output"], "")
            if actual != expected:
                raise AssertionError((case["name"], actual, expected))
            if "hex" in case:
                binary = Path(folder) / "case.bin"
                subprocess.run([sys.executable, tool, "asm", source, binary], check=True)
                if binary.read_bytes().hex() != case["hex"]:
                    raise AssertionError(case["name"] + ": encoding mismatch")
            print("PASS", case["name"])


if __name__ == "__main__":
    check(sys.argv[1])
