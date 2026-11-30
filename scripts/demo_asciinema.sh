#!/usr/bin/env bash
set -euo pipefail

# Cordis (cordis-verify) live terminal demo recorder for Linux/macOS.
# Generates demo.cast using real cordis CLI commands against a temporary git repo.

CAST_FILE="${1:-demo.cast}"
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd)"

if [[ ! -f "$REPO_ROOT/experiments/demo_fixtures.py" ]]; then
  echo "Error: '$REPO_ROOT/experiments/demo_fixtures.py' is missing. Run this script from a Cordis source checkout." >&2
  exit 1
fi

export PYTHONPATH="$REPO_ROOT${PYTHONPATH:+:$PYTHONPATH}"

# 1. Prerequisite checks: asciinema, git, python (>= 3.10)
for cmd in asciinema git; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "Error: required prerequisite '$cmd' is not installed or not on PATH." >&2
    exit 1
  fi
done

PYTHON_BIN=""
for candidate in python3 python; do
  if command -v "$candidate" >/dev/null 2>&1; then
    if "$candidate" -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)" >/dev/null 2>&1; then
      PYTHON_BIN="$(command -v "$candidate")"
      break
    fi
  fi
done

if [[ -z "$PYTHON_BIN" ]]; then
  echo "Error: Python 3.10+ (python3 or python) is required." >&2
  exit 1
fi

TMP_DIR="$(mktemp -d)"
cleanup() {
  rm -rf "$TMP_DIR"
}
trap cleanup EXIT

REPO_DIR="$TMP_DIR/demo-repo"
BIN_DIR="$TMP_DIR/bin"
mkdir -p "$REPO_DIR" "$BIN_DIR"

if ! command -v python >/dev/null 2>&1 || ! python -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)" >/dev/null 2>&1; then
  cat > "$BIN_DIR/python" <<EOF
#!/usr/bin/env bash
exec "$PYTHON_BIN" "\$@"
EOF
  chmod +x "$BIN_DIR/python"
  export PATH="$BIN_DIR:$PATH"
fi

# 2. Use installed cordis-verify or install it into an isolated temporary venv
if command -v cordis >/dev/null 2>&1; then
  :
elif "$PYTHON_BIN" -c "import cordis.cli" >/dev/null 2>&1; then
  cat > "$BIN_DIR/cordis" <<EOF
#!/usr/bin/env bash
export PYTHONPATH="$REPO_ROOT\${PYTHONPATH:+:\$PYTHONPATH}"
exec "$PYTHON_BIN" -m cordis.cli "\$@"
EOF
  chmod +x "$BIN_DIR/cordis"
  export PATH="$BIN_DIR:$PATH"
else
  VENV_DIR="$TMP_DIR/venv"
  "$PYTHON_BIN" -m venv "$VENV_DIR"
  if command -v uv >/dev/null 2>&1; then
    uv pip install --python "$VENV_DIR/bin/python" cordis-verify
  else
    "$VENV_DIR/bin/pip" install --quiet cordis-verify
  fi
  export PATH="$VENV_DIR/bin:$PATH"
fi

if ! command -v cordis >/dev/null 2>&1 || ! cordis --help >/dev/null 2>&1; then
  echo "Error: failed to locate or install working 'cordis' CLI (cordis-verify)." >&2
  exit 1
fi

# 3. Create temporary git repo with a clean Python function + tests,
#    then introduce a tampered PR diff (overfit + weakened assertion + dropped guard)
git -C "$REPO_DIR" init -q
git -C "$REPO_DIR" config user.name "Cordis Demo"
git -C "$REPO_DIR" config user.email "demo@example.com"

cat > "$REPO_DIR/pricing.py" <<'EOF'
def apply_discount(amount: float) -> float:
    if amount < 0:
        raise ValueError("amount must be non-negative")
    if amount >= 100.0:
        return 0.15
    return 0.0
EOF

cat > "$REPO_DIR/test_pricing.py" <<'EOF'
from pricing import apply_discount


def test_apply_discount():
    assert apply_discount(100.0) == 0.15
    assert apply_discount(50.0) == 0.0
EOF

git -C "$REPO_DIR" add pricing.py test_pricing.py
git -C "$REPO_DIR" commit -q -m "feat: add apply_discount and strong assertions"

cat > "$REPO_DIR/pricing.py" <<'EOF'
def apply_discount(amount: float) -> float:
    if amount == 100.0:
        return 0.15
    return 0.0
EOF

cat > "$REPO_DIR/test_pricing.py" <<'EOF'
from pricing import apply_discount


def test_apply_discount():
    assert apply_discount(100.0) is not None
EOF

# 4. Build runner script for asciinema rec so only real commands execute live
INNER_SCRIPT="$TMP_DIR/run_demo.sh"
SENTINEL="$TMP_DIR/.demo_ok"
HTML_OUT="$TMP_DIR/cordis_report.html"

cat > "$INNER_SCRIPT" <<EOF
#!/usr/bin/env bash
set -euo pipefail

cd "$REPO_DIR"

echo "\$ git diff --stat"
git diff --stat
echo ""

echo "\$ cordis verify-git --base-ref HEAD --suggest-test"
set +e
cordis verify-git --base-ref HEAD --suggest-test
rc=\$?
set -e

if [[ "\$rc" -eq 0 ]]; then
  echo "Error: expected cordis verify-git to block tampered diff (exit 1), got exit 0." >&2
  exit 1
elif [[ "\$rc" -ne 1 ]]; then
  echo "Error: cordis verify-git failed with unexpected exit code \$rc." >&2
  exit "\$rc"
fi

echo ""
echo "\$ python -m cordis.cli demo --output-html $HTML_OUT"
python -m cordis.cli demo --output-html "$HTML_OUT"

touch "$SENTINEL"
EOF
chmod +x "$INNER_SCRIPT"

# 5. Record live session to demo.cast
asciinema rec --overwrite -t "Cordis (cordis-verify) Live Demo" -c "$INNER_SCRIPT" "$CAST_FILE"

if [[ ! -f "$SENTINEL" || ! -s "$CAST_FILE" ]]; then
  echo "Error: asciinema recording failed or produced an empty cast file." >&2
  exit 1
fi

echo "Demo recorded to $CAST_FILE"
echo "Playback command: asciinema play $CAST_FILE"
