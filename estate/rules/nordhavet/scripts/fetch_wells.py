"""Refresh Nordhavet's well master from the well register's API.

QC runs this before it reads the dataset `wells` (fetch in pack.yaml), with
QC_DATASET_FILE naming the well master and QC_DATASET_OUT where a new version
goes, as docs/master-data.md describes. It ends at once, writing nothing, when
there is nothing new: when WELLS_API_URL is not set (the master in the
repository is then the one used), and when the API answers that nothing has
changed since the master was last taken.
"""

import csv
import email.utils
import json
import os
import sys
import urllib.error
import urllib.request

url = os.environ.get("WELLS_API_URL", "").strip()
if not url:
    print("WELLS_API_URL is not set: the well master in the repository is used", file=sys.stderr)
    sys.exit(0)

current = os.environ["QC_DATASET_FILE"]
request = urllib.request.Request(url)
token = os.environ.get("WELLS_API_TOKEN", "").strip()
if token:
    request.add_header("Authorization", "Bearer " + token)
if os.path.exists(current):
    # The file changes only when QC took a new version, so its time is the
    # time of the master data it holds.
    since = email.utils.formatdate(os.path.getmtime(current), usegmt=True)
    request.add_header("If-Modified-Since", since)
try:
    response = urllib.request.urlopen(request, timeout=100)
except urllib.error.HTTPError as error:
    if error.code == 304:
        sys.exit(0)  # nothing new: QC reads the file as it is
    raise

wells = json.load(response)["wells"]
columns = ["uwi", "name", "field", "licence", "operator", "kb_m", "td_m", "offshore", "status", "spud"]
with open(os.environ["QC_DATASET_OUT"], "w", newline="", encoding="utf-8") as out:
    writer = csv.writer(out)
    writer.writerow(["UWI", "WELL_NAME", "FIELD", "LICENCE", "OPERATOR", "KB_M", "TD_M", "OFFSHORE", "STATUS", "SPUD"])
    for well in wells:
        writer.writerow([well.get(column, "") for column in columns])
