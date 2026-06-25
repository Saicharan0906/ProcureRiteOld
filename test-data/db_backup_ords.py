#!/usr/bin/env python3
"""Snapshot all PDSC ORDS handler sources + referenced views to test-data/db_backups/<stamp>/.

ALWAYS run this BEFORE redefining any ORDS handler or view, so every DB change is recoverable:

    PDSC_PASS=*** python test-data/db_backup_ords.py            # snapshot everything
    PDSC_PASS=*** python test-data/db_backup_ords.py COSTTRACKER # snapshot matching templates only

Each handler -> db_backups/<UTC-stamp>/<module>__<template>__<METHOD>.sql
Each view    -> db_backups/<UTC-stamp>/VIEW__<view_name>.sql
Restore = paste the .sql back through ORDS.DEFINE_HANDLER / CREATE OR REPLACE VIEW.

Conn defaults: user/pass/dsn from PDSC_USER / PDSC_PASS / PDSC_DSN env (PDSC / PDSC / 129.158.228.138:1521/TIMERTPDB).
"""
import os, sys, re, datetime
import oracledb

FILTER = (sys.argv[1].upper() if len(sys.argv) > 1 else None)
HERE = os.path.dirname(os.path.abspath(__file__))
# Stamp must come from the wall clock; pass STAMP env for reproducible names if needed.
stamp = os.environ.get("STAMP") or datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
outdir = os.path.join(HERE, "db_backups", stamp)
os.makedirs(outdir, exist_ok=True)


def lob(v):
    return v.read() if hasattr(v, "read") else (v or "")


def safe(name):
    return re.sub(r"[^A-Za-z0-9_.-]", "_", str(name))


con = oracledb.connect(user=os.environ.get("PDSC_USER", "PDSC"),
                       password=os.environ.get("PDSC_PASS", "PDSC"),
                       dsn=os.environ.get("PDSC_DSN", "129.158.228.138:1521/TIMERTPDB"))
cur = con.cursor()

# 1) ORDS handlers
cur.execute("""
  SELECT m.name module_name, t.uri_template, h.method, h.source_type, h.items_per_page, h.source
  FROM user_ords_modules m
  JOIN user_ords_templates t ON t.module_id = m.id
  JOIN user_ords_handlers  h ON h.template_id = t.id
  ORDER BY m.name, t.uri_template, h.method
""")
handlers = cur.fetchall()
seen_views = set()
n_h = 0
for module, uri, method, stype, ipp, src in handlers:
    if FILTER and FILTER not in str(uri).upper():
        continue
    body = lob(src)
    fn = os.path.join(outdir, f"{safe(module)}__{safe(uri)}__{safe(method)}.sql")
    with open(fn, "w", encoding="utf-8") as f:
        f.write(f"-- module={module} template={uri} method={method} source_type={stype} items_per_page={ipp}\n")
        f.write(f"-- captured {stamp}\n\n{body}\n")
    n_h += 1
    for v in re.findall(r"[A-Z0-9_]+_VW", str(body).upper()):
        seen_views.add(v)

# 2) Views referenced by those handlers (so a handler+view pair restores together)
n_v = 0
for v in sorted(seen_views):
    try:
        cur.execute("SELECT text FROM all_views WHERE view_name = :v", v=v)
        row = cur.fetchone()
        if not row:
            continue
        with open(os.path.join(outdir, f"VIEW__{safe(v)}.sql"), "w", encoding="utf-8") as f:
            f.write(f"-- view {v} captured {stamp}\nCREATE OR REPLACE VIEW {v} AS\n{lob(row[0])}\n")
        n_v += 1
    except Exception as e:
        print("  ! view", v, "->", e)

cur.close(); con.close()
print(f"Backed up {n_h} handler(s) + {n_v} view(s) to {outdir}")
