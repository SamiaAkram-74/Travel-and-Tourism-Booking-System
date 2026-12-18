#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
fi
.venv/bin/python -c 'import sys; assert sys.version_info >= (3, 10), "Python 3.10 or newer is required"'
if ! .venv/bin/python -c "import flask; from importlib.metadata import version; assert version('Flask') == '3.1.2'" >/dev/null 2>&1; then
  echo 'Installing project dependencies for the first run...'
  .venv/bin/python -m pip install -r requirements.txt
fi
echo 'Open http://127.0.0.1:5000/ in your browser. Press Ctrl+C to stop.'
exec .venv/bin/python app.py
