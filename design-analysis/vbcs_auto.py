#!/usr/bin/env python3
"""
Fully-automatic VBCS import + run for ProcureRiteAi.

Credentials come from ENV VARS (never hardcoded):
    VBCS_USER, VBCS_PASS
Optional:
    VBCS_BUILDER  (builder home URL)
    VBCS_ZIP      (path to app zip)
    VBCS_APPNAME  (imported app name)

If the tenancy enforces MFA, the script cannot complete sign-in unattended; it will
wait (poll) for up to MFA_WAIT_SECS for a human to finish MFA in the open browser,
then continue. Selectors for the Oracle login + VBCS import dialog are best-effort
with fallbacks and are logged so we can harden them from the run log.

Run headed (a real Chrome window) — required for any MFA and most reliable for VBCS.
"""

import os
import sys
import time
import traceback

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.common.keys import Keys
    from selenium.webdriver.chrome.options import Options
except ImportError:
    sys.exit("Selenium missing. Run: pip install selenium")

BUILDER = os.environ.get("VBCS_BUILDER",
    "https://oic-vbcs-riteoicdev-vb-idjm2yj32zav.builder.us-ashburn-1.ocp.oraclecloud.com/ic/builder/")
ZIP = os.path.abspath(os.environ.get("VBCS_ZIP", r"E:/ProcureRiteVbs/Rework/ProcureRiteAi-latest.zip"))
APPNAME = os.environ.get("VBCS_APPNAME", "ProcureRiteAi_test")
USER = os.environ.get("VBCS_USER", "")
PASS = os.environ.get("VBCS_PASS", "")
MFA_WAIT_SECS = 240


def log(m):
    print("[%s] %s" % (time.strftime("%H:%M:%S"), m), flush=True)


def visible(driver, locators, timeout=10):
    end = time.time() + timeout
    while time.time() < end:
        for by, val in locators:
            try:
                for e in driver.find_elements(by, val):
                    if e.is_displayed():
                        return e
            except Exception:
                pass
        time.sleep(0.4)
    return None


def main():
    if not os.path.exists(ZIP):
        sys.exit("Zip not found: %s" % ZIP)
    if not USER or not PASS:
        log("WARNING: VBCS_USER / VBCS_PASS not set — will open the browser for manual login.")

    log("zip=%s" % ZIP)
    log("builder=%s" % BUILDER)

    opts = Options()
    opts.add_argument("--start-maximized")
    opts.add_argument("--no-first-run")
    opts.add_argument("--no-default-browser-check")
    opts.add_experimental_option("detach", True)
    log("launching Chrome ...")
    driver = webdriver.Chrome(options=opts)

    try:
        driver.get(BUILDER)
        log("opened builder; current url: %s" % driver.current_url)

        # ---- AUTO LOGIN (IDCS) — scan actual inputs (robust to JET ids with '|') ----
        def vis_inputs():
            out = []
            for e in driver.find_elements(By.CSS_SELECTOR, "input"):
                try:
                    if e.is_displayed() and (e.get_attribute("type") or "text") != "hidden":
                        out.append(e)
                except Exception:
                    pass
            return out

        def by_id(_id):
            try:
                e = driver.find_element(By.ID, _id)   # getElementById handles '|' etc.
                return e if e.is_displayed() else None
            except Exception:
                return None

        def find_pw():
            return (by_id("idcs-signin-basic-signin-form-password|input") or by_id("password")
                    or next((e for e in vis_inputs() if (e.get_attribute("type") or "") == "password"), None))

        if USER and PASS:
            time.sleep(3)  # let the IDCS sign-in SPA settle
            log("login: %d visible inputs on %s" % (len(vis_inputs()), driver.current_url))
            ufield = (by_id("idcs-signin-basic-signin-form-username|input") or by_id("username")
                      or next((e for e in vis_inputs() if (e.get_attribute("type") or "text") != "password"), None))
            if ufield:
                log("login: filling username")
                try: ufield.clear()
                except Exception: pass
                ufield.send_keys(USER)
            else:
                log("login: NO username input found")

            pfield = find_pw()
            if not pfield and ufield:
                log("login: no password yet — pressing Enter to advance")
                ufield.send_keys(Keys.ENTER); time.sleep(3)
                pfield = find_pw()
            if pfield:
                log("login: filling password")
                try: pfield.clear()
                except Exception: pass
                pfield.send_keys(PASS)
                btn = by_id("idcs-signin-basic-signin-form-submit") or visible(driver, [
                    (By.CSS_SELECTOR, "button[type='submit']"),
                    (By.XPATH, "//*[normalize-space(text())='Sign In' or normalize-space(text())='Sign in' or normalize-space(text())='Next']"),
                ], timeout=4)
                if btn:
                    try: btn.click()
                    except Exception: pfield.send_keys(Keys.ENTER)
                else:
                    pfield.send_keys(Keys.ENTER)
                log("login: submitted")
            else:
                log("login: NO password field found")

        # ---- WAIT FOR DESIGNER HOME (handles MFA by polling) ----
        log("waiting for VBCS Designer home (Visual Applications list) ... (MFA-aware)")
        deadline = time.time() + MFA_WAIT_SECS
        home = None
        while time.time() < deadline:
            home = visible(driver, [
                (By.XPATH, "//*[contains(normalize-space(.),'Visual Application')]"),
                (By.XPATH, "//*[normalize-space(text())='Import']"),
                (By.XPATH, "//*[contains(@title,'Import')]"),
                (By.XPATH, "//*[normalize-space(text())='New' or contains(@title,'New')]"),
            ], timeout=5)
            if home:
                break
            log("  ... not home yet (url=%s) — if MFA prompt is showing, approve it in the browser" % driver.current_url)
        if not home:
            log("TIMEOUT waiting for Designer home. Likely MFA or a different landing page. Leaving browser open.")
            return
        log("Designer home detected.")

        def dump_ui(tag):
            log("---- UI INVENTORY (%s) ----" % tag)
            seen = set()
            for sel in ["button", "oj-button", "a", "[role='menuitem']", "oj-option",
                        "oj-menu-item", "[role='button']", "oj-menu-button"]:
                for e in driver.find_elements(By.CSS_SELECTOR, sel):
                    try:
                        if not e.is_displayed():
                            continue
                        t = (e.text or "").strip().replace("\n", " ")
                        title = e.get_attribute("title") or ""
                        aria = e.get_attribute("aria-label") or ""
                        lbl = (t or title or aria).strip()
                        if lbl and lbl not in seen:
                            seen.add(lbl)
                            log("  <%s> text=%r title=%r aria=%r" % (sel, t[:50], title[:40], aria[:40]))
                    except Exception:
                        pass
            log("---- END INVENTORY (%s) ----" % tag)

        def click(locators, label, t=12):
            el = visible(driver, locators, timeout=t)
            if el:
                try:
                    el.click(); log("clicked: %s" % label); return True
                except Exception as ex:
                    log("found but click failed (%s): %s" % (label, ex))
            log("NOT FOUND: %s" % label); return False

        # Diagnostic first: what does the home page actually offer?
        dump_ui("home page")

        # Try to open the import flow (best-effort), then inventory again so we can see the dialog.
        click([(By.XPATH, "//*[normalize-space(text())='Import']"),
               (By.XPATH, "//*[contains(@title,'Import')]"),
               (By.XPATH, "//*[normalize-space(text())='New' or contains(@title,'New')]")], "New/Import")
        time.sleep(2)
        dump_ui("after New/Import click")
        click([(By.XPATH, "//*[contains(normalize-space(.),'Application from File')]"),
               (By.XPATH, "//*[contains(normalize-space(.),'from File')]"),
               (By.XPATH, "//*[contains(normalize-space(.),'Import')]")], "Application from File")
        time.sleep(2)
        dump_ui("after submenu click")

        finput = visible(driver, [(By.CSS_SELECTOR, "input[type='file']")], timeout=8)
        if not finput:
            log("STOP: no file <input> found — NOT filling name / NOT clicking import (avoid touching the home page). "
                "Use the inventories above to identify the real Import control.")
            time.sleep(3)
            return

        try:
            driver.execute_script("arguments[0].style.cssText='display:block;visibility:visible;opacity:1';", finput)
        except Exception:
            pass
        finput.send_keys(ZIP); log("uploaded zip into file input")

        namef = visible(driver, [
            (By.CSS_SELECTOR, "input[aria-label*='Name'], input[id*='name'], oj-input-text[id*='name'] input"),
        ], timeout=5)
        if namef:
            try:
                namef.clear(); namef.send_keys(APPNAME); log("set app name=%s" % APPNAME)
            except Exception:
                pass

        click([(By.XPATH, "//oj-button[normalize-space(.)='Import']"),
               (By.XPATH, "//button[normalize-space(.)='Import']"),
               (By.XPATH, "//*[normalize-space(text())='Create']")], "Confirm Import")

        log("waiting ~20s for import to open the app ...")
        time.sleep(20)
        click([(By.XPATH, "//*[normalize-space(text())='Preview']"),
               (By.XPATH, "//*[contains(@title,'Preview') or contains(@title,'Run')]")], "Preview/Run", t=20)
        log("DONE. If Preview opened, it is in a new tab.")
        time.sleep(5)
    except Exception:
        log("ERROR:\n" + traceback.format_exc())
    finally:
        log("script finished; browser left open (detach=True)")


if __name__ == "__main__":
    main()
