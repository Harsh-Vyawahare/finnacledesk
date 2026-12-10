"""Simple test runner to work around terminal issues."""
import subprocess
import sys

# Run pytest
result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/test_module3b.py", "-v"],
    capture_output=True,
    text=True
)

print(result.stdout)
print(result.stderr)
sys.exit(result.returncode)
