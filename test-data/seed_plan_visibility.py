#!/usr/bin/env python3
"""
Make a Fusion-created ProcureAI test project VISIBLE in the ProcureRite UI grids.

WHY THIS IS NEEDED
------------------
The plan-lines screen reads through ORDS (PDSCBUDetails/PDSCPlanDetails GET), whose SQL is:

    FROM   rite_pdsc_plan_details plan, RITE_PDSC_PJF_PROJECTS_ALL prj
    WHERE  plan.project_id = prj.project_id
    AND    prj.project_number = NVL(:P_PROJECT_NUMBER, prj.project_number)
    AND    pdsc_user_access(:P_USERNAME,'BUSINESS UNIT',TO_CHAR(plan.BUSINESS_UNIT),NULL) = 'YES'

So a plan line only shows when:
  1. its project exists in the ORDS projects CACHE  RITE_PDSC_PJF_PROJECTS_ALL, and
  2. plan.project_id is set (= the cache row's PROJECT_ID), and
  3. the app user has pdsc_user_access to the line's BUSINESS_UNIT.

A project created directly in Fusion is NOT in that cache (the cache is normally filled
by the OIC PDSC_REQ_PO_REC_DETAILS sync, which never runs for ad-hoc test projects). As a
result the plan row saves fine but is invisible, and its PROJECT_ID is NULL (the app reads
ProjectId from that same cache on select, so it has nothing to persist).

This script seeds the cache row and back-fills plan.project_id. Once the project is in the
cache, the app's own header lookup returns its project_id too, so NEW lines added from the UI
get project_id automatically. Access (#3) already passes for the default app user 'ProcureRite'
on US1; the script verifies and warns if it doesn't.

It is IDEMPOTENT and resolves the Fusion ProjectId / Org automatically (Fusion REST) when not
given, so you can just run it after creating a test project.

USAGE
-----
  # creds (ATP is required; Fusion only needed to auto-resolve ProjectId/Org)
  export PDSC_DSN="129.158.228.138:1521/TIMERTPDB"   # host:port/service
  export PDSC_USER="PDSC"
  export PDSC_PASS="PDSC"
  export FUSION_BASE="https://fa-etao-dev20-saasfademo1.ds-fa.oraclepdemos.com"
  export FUSION_USER="john.dunbar"
  export FUSION_PASS="..."                            # rotate; never hardcode
  python seed_plan_visibility.py --project PAITEST001
  # or skip Fusion lookup by passing ids explicitly:
  python seed_plan_visibility.py --project PAITEST001 --project-id 300000334060198 --org-id 300000046987012

Requires: oracledb  (pip install --user oracledb). Fusion lookup uses stdlib urllib only.
"""
import argparse
import base64
import gzip
import json
import os
import sys
import urllib.request

FUSION_REST = "/fscmRestApi/resources/11.13.18.05"
APP_USER = os.environ.get("PDSC_APP_USER", "ProcureRite")  # $application.variables.user default


def fusion_get(path, params):
    base = os.environ.get("FUSION_BASE")
    user = os.environ.get("FUSION_USER")
    pwd = os.environ.get("FUSION_PASS")
    if not (base and user and pwd):
        return None
    qs = urllib.parse.urlencode(params)
    url = base.rstrip("/") + FUSION_REST + path + "?" + qs
    req = urllib.request.Request(url)
    req.add_header("Authorization", "Basic " + base64.b64encode(f"{user}:{pwd}".encode()).decode())
    req.add_header("Accept-Encoding", "identity")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            if r.headers.get("Content-Encoding") == "gzip":
                raw = gzip.decompress(raw)
            return json.loads(raw.decode())
    except Exception as e:
        print(f"  ! Fusion lookup failed: {str(e)[:160]}")
        return None


def resolve_project(project_number, project_id, org_id):
    """Fill project_id / org_id from Fusion if not supplied."""
    if project_id and org_id:
        return project_id, org_id, None
    data = fusion_get("/projects", {
        "q": f"ProjectNumber='{project_number}'",
        "fields": "ProjectId,ProjectName,ProjectNumber,CarryingOutOrganizationId,BusinessUnitId",
        "onlyData": "true", "limit": 1,
    })
    name = None
    if data and data.get("items"):
        it = data["items"][0]
        project_id = project_id or it.get("ProjectId")
        org_id = org_id or it.get("BusinessUnitId") or it.get("CarryingOutOrganizationId")
        name = it.get("ProjectName")
    return project_id, org_id, name


def main():
    ap = argparse.ArgumentParser(description="Seed ORDS projects cache so a Fusion test project shows in ProcureRite.")
    ap.add_argument("--project", required=True, help="Project NUMBER (e.g. PAITEST001)")
    ap.add_argument("--project-id", type=int, default=None, help="Fusion ProjectId (auto-resolved if omitted)")
    ap.add_argument("--org-id", type=int, default=None, help="BU/Org id for ORG_ID (auto-resolved if omitted)")
    ap.add_argument("--name", default=None, help="Project name for the cache row")
    ap.add_argument("--dry-run", action="store_true", help="Show what would change; make no writes")
    args = ap.parse_args()

    try:
        import oracledb
    except ImportError:
        sys.exit("oracledb not installed — run: pip install --user oracledb")

    pid, org, name = resolve_project(args.project, args.project_id, args.org_id)
    name = args.name or name or (args.project + " (ProcureAI Test)")
    if not pid:
        sys.exit("Could not determine ProjectId — pass --project-id (and --org-id), or set FUSION_* env to auto-resolve.")
    if not org:
        print("  ! No org id resolved; the read join uses project_id only, but ORG_ID is normally the BU id. "
              "Pass --org-id if the project still doesn't show.")

    dsn = os.environ.get("PDSC_DSN", "129.158.228.138:1521/TIMERTPDB")
    con = oracledb.connect(user=os.environ.get("PDSC_USER", "PDSC"),
                           password=os.environ.get("PDSC_PASS", "PDSC"), dsn=dsn)
    cur = con.cursor()

    print(f"Project {args.project}: ProjectId={pid}, OrgId={org}, name={name!r}")

    # 1) projects cache (idempotent)
    cur.execute("SELECT COUNT(*) FROM RITE_PDSC_PJF_PROJECTS_ALL WHERE PROJECT_NUMBER=:n", n=args.project)
    in_cache = cur.fetchone()[0] > 0
    if in_cache:
        print("  - already in RITE_PDSC_PJF_PROJECTS_ALL")
    elif args.dry_run:
        print("  [dry-run] would INSERT project into RITE_PDSC_PJF_PROJECTS_ALL")
    else:
        cur.execute(
            """INSERT INTO RITE_PDSC_PJF_PROJECTS_ALL
               (PROJECT_ID, PROJECT_NUMBER, PROJECT_NAME, ORG_ID, PROJECT_STATUS_CODE, PROJECT_START_DATE, PROJECT_END_DATE)
               VALUES (:pid,:num,:nm,:org,'ACTIVE',SYSDATE,SYSDATE+365)""",
            pid=pid, num=args.project, nm=name, org=org)
        print("  + inserted into projects cache")

    # 2) back-fill plan.project_id
    if args.dry_run:
        cur.execute("SELECT COUNT(*) FROM RITE_PDSC_PLAN_DETAILS WHERE PROJECT_NUMBER=:n AND (PROJECT_ID IS NULL OR PROJECT_ID<>:p)",
                    n=args.project, p=pid)
        print(f"  [dry-run] would set PROJECT_ID on {cur.fetchone()[0]} plan row(s)")
    else:
        cur.execute("UPDATE RITE_PDSC_PLAN_DETAILS SET PROJECT_ID=:p WHERE PROJECT_NUMBER=:n AND (PROJECT_ID IS NULL OR PROJECT_ID<>:p)",
                    p=pid, n=args.project)
        print(f"  ~ set PROJECT_ID on {cur.rowcount} plan row(s)")
        con.commit()

    # 3) verify access + the exact ORDS read
    cur.execute("SELECT pdsc_user_access(:u,'BUSINESS UNIT','US1 Business Unit',NULL) FROM dual", u=APP_USER)
    print(f"  access({APP_USER}, 'US1 Business Unit') = {cur.fetchone()[0]}")
    cur.execute(
        """SELECT plan.line_number, plan.item_number, plan.status
           FROM rite_pdsc_plan_details plan, RITE_PDSC_PJF_PROJECTS_ALL prj
           WHERE plan.project_id=prj.project_id AND prj.project_number=:n
           AND pdsc_user_access(:u,'BUSINESS UNIT',TO_CHAR(plan.BUSINESS_UNIT),NULL)='YES'
           ORDER BY plan.line_number""",
        n=args.project, u=APP_USER)
    rows = cur.fetchall()
    print(f"  ORDS read returns {len(rows)} line(s): {rows}")
    con.close()
    print("Done." if rows else "WARNING: read still returns 0 — check ORG_ID / BUSINESS_UNIT / user access.")


if __name__ == "__main__":
    main()
