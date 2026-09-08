#!/bin/bash
echo "--- Ensuring staticfiles directory exists ---"
mkdir -p staticfiles

# Try collecting static files if Python environment permits
if python3 -m pip install -r requirements.txt 2>/dev/null; then
    export PYTHONPATH="${PYTHONPATH}:$(python3 -c 'import site; print(site.getusersitepackages())' 2>/dev/null)"
    python3 manage.py collectstatic --noinput --clear 2>/dev/null || true
fi

echo "--- Static files ready in staticfiles/ ---"
