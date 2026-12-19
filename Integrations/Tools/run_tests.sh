#!/bin/bash
# Runs every automated test in MasterRun. Needs no network and no accounts.
cd "$(dirname "$0")/../.." || exit 1
set -e
python3 -m unittest discover -s Integrations/Tools/tests
python3 -m unittest Skills/09-Scheduling-Publishing/Scripts/test_publish.py
python3 -m unittest Skills/10-Analytics-Insights/Scripts/test_analytics.py
for s in Styles/*/; do python3 Skills/04-Style-Management/Scripts/validate_style.py "$s" >/dev/null && echo "style ok: $s"; done
echo "all tests passed"
