#!/usr/bin/env python3
"""
Semi-automated VBCS import + run for ProcureRiteAi.

WHY SEMI-AUTOMATED:
  Oracle Cloud sign-in is federated (IDCS, usually with MFA). Fully scripting the
  login is brittle and unsafe (and would need your password in code). Instead this
  script opens a real browser, lets YOU log in manually (SSO/MFA and all), and then
  automates the boring part: Import the zip -> Open the app -> click Run/Preview.

  => No credentials are stored or typed by this script.

PREREQS:
  pip install selenium
  # Chrome + a matching chromedriver on PATH (Selenium 4.6+ auto-manages it via Selenium Manager).

USAGE:
  python vbcs_import_and_run.py
  # optional overrides:
  python vbcs_import_and_run.py --zip "E:/ProcureRiteVbs/Rework/ProcureRiteAi-latest.zip" \
                                --builder "https://oic-vbcs-riteoicdev-vb-idjm2yj32zav.builder.us-ashburn-1.ocp.oraclecloud.com/ic/builder/"

NOTE ON SELECTORS:
  The VBCS Designer import dialog markup is not public/stable, so the selectors below are
  BEST-EFFORT with several fallbacks. If a step can't find its control, the script pauses and
  asks you to do that one click manually, then continue. Nothing here is destructive.
"""

import argparse
import os
import sys
import time

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import TimeoutException, NoSuchElementException
except ImportError:
    sys.exit("Selenium not installed. Run:  pip install selenium")

DEFAULT_ZIP = r"E:/ProcureRiteVbs/Rework/ProcureRiteAi-latest.zip"
# Builder home (from your preview URL host). Adjust if your tenancy host differs.
DEFAULT_BUILDER = ("https://oic-vbcs-riteoicdev-vb-idjm2yj32zav.builder."
                   "us-ashburn-1.ocp.oraclecloud.com/ic/builder/")


def pause(msg):
    input("\n>>> %s\n    Press ENTER here when done... " % msg)


def find_first(driver, locators, timeout=8):
    """Return the first element matching any (By, value) locator, else None."""
    end = time.time() + timeout
    while time.time() < end:
        for by, val in locators:
            try:
                els = driver.find_elements(by, val)
                for e in els:
                    if e.is_displayed():
                        return e
            except Exception:
                pass
        time.sleep(0.4)
    return None


def click_or_manual(driver, locators, label):
    el = find_first(driver, locators)
    if el:
        try:
            el.click()
            print("    clicked: %s" % label)
            return True
        except Exception as ex:
            print("    found but couldn't click %s (%s)" % (label, ex))
    pause("Couldn't auto-find '%s'. Please click it manually in the browser." % label)
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default=DEFAULT_ZIP, help="Path to the VBCS app zip")
    ap.add_argument("--builder", default=DEFAULT_BUILDER, help="VBCS builder home URL")
    ap.add_argument("--app-name", default="ProcureRiteAi_test", help="Name for the imported app")
    args = ap.parse_args()

    zip_path = os.path.abspath(args.zip)
    if not os.path.exists(zip_path):
        sys.exit("Zip not found: %s" % zip_path)
    print("Importing zip: %s" % zip_path)

    opts = Options()
    opts.add_argument("--start-maximized")
    # Keep the browser open after the script ends so you can keep working.
    opts.add_experimental_option("detach", True)
    driver = webdriver.Chrome(options=opts)
    wait = WebDriverWait(driver, 30)

    try:
        # 1) Open the builder and let the user log in (SSO/MFA) manually.
        driver.get(args.builder)
        pause("Log in to VBCS in the opened browser. Wait until the Visual Applications "
              "list (Designer home) is fully loaded.")

        # 2) Start the import flow.
        #    VBCS home usually has a "+ New" / kebab with "Import" -> "Application from File".
        click_or_manual(driver, [
            (By.XPATH, "//*[normalize-space(text())='Import']"),
            (By.XPATH, "//*[contains(@title,'Import')]"),
            (By.CSS_SELECTOR, "oj-button[title*='Import'], a[title*='Import']"),
        ], "Import menu/button")

        click_or_manual(driver, [
            (By.XPATH, "//*[contains(normalize-space(.),'Application from File')]"),
            (By.XPATH, "//*[contains(normalize-space(.),'from File')]"),
        ], "Import > Application from File")

        # 3) Upload the zip into the (often hidden) <input type=file>.
        file_input = find_first(driver, [(By.CSS_SELECTOR, "input[type='file']")], timeout=10)
        if file_input:
            try:
                driver.execute_script("arguments[0].style.display='block';"
                                      "arguments[0].style.visibility='visible';"
                                      "arguments[0].style.opacity=1;", file_input)
            except Exception:
                pass
            file_input.send_keys(zip_path)
            print("    sent zip path to file input")
        else:
            pause("Couldn't find the file <input>. Please choose the zip manually:\n    %s" % zip_path)

        # 4) Optional: set the app name (if the dialog exposes a name field).
        name_field = find_first(driver, [
            (By.CSS_SELECTOR, "oj-input-text[id*='name'] input, input[aria-label*='Name'], input[id*='name']"),
        ], timeout=5)
        if name_field:
            try:
                name_field.clear()
                name_field.send_keys(args.app_name)
                print("    set app name: %s" % args.app_name)
            except Exception:
                pass

        # 5) Confirm the import.
        click_or_manual(driver, [
            (By.XPATH, "//oj-button[normalize-space(.)='Import']"),
            (By.XPATH, "//button[normalize-space(.)='Import']"),
            (By.XPATH, "//*[normalize-space(text())='Create' or normalize-space(text())='Import']"),
        ], "Confirm Import button")

        pause("Wait for the import to finish and the application to open in the Designer.")

        # 6) Run / Preview the app.
        click_or_manual(driver, [
            (By.XPATH, "//*[normalize-space(text())='Preview']"),
            (By.XPATH, "//*[contains(@title,'Preview') or contains(@title,'Run')]"),
            (By.CSS_SELECTOR, "oj-button[title*='Preview'], oj-button[title*='Run']"),
        ], "Preview/Run button")

        print("\nDone. The preview opens in a NEW TAB — switch to it to use the running app.")
        print("Tip: navigate to the Project Procurement Plan page to test Add/Edit/Save.")
        pause("Leave this open. Press ENTER to end the script (browser stays open).")

    finally:
        # Browser stays open (detach=True); we don't quit so your session survives.
        print("Script finished. Browser left open.")


if __name__ == "__main__":
    main()
