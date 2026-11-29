import pytest
import uvicorn
import threading
import time
from playwright.sync_api import sync_playwright

PORT = 8099
BASE_URL = f"http://127.0.0.1:{PORT}"

@pytest.fixture(scope="module", autouse=True)
def run_server():
    # Ephemeral server for E2E browser tests
    config = uvicorn.Config(app="app.main:app", host="127.0.0.1", port=PORT, log_level="warning")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    time.sleep(1)
    yield
    server.should_exit = True
    thread.join(timeout=2)

def test_browser_e2e_journey():
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                "--disable-gpu",
                "--disable-dev-shm-usage",
                "--disable-extensions",
                "--disable-background-networking",
                "--no-first-run"
            ]
        )
        context = browser.new_context()
        page = context.new_page()

        page.on("console", lambda msg: print(f"CONSOLE: {msg.text}"))
        page.on("pageerror", lambda err: errors.append(str(err)))

        # 1. Load page
        response = page.goto(BASE_URL)
        assert response.status == 200

        # 2. Test Tab switching
        page.click("#btn-kanban")
        page.wait_for_selector("#tab-kanban.active")

        # 3. Test Modals submit twice (to verify clearing)
        # Content Modal
        page.click("button:has-text('New Content Item')")
        page.wait_for_selector("#content-modal:not(.hidden)")
        page.fill("#c-title", "Browser Test Documentary")
        page.click("#content-modal button:has-text('Save')")
        time.sleep(0.5)

        # Open content modal second time
        page.click("button:has-text('New Content Item')")
        page.wait_for_selector("#content-modal:not(.hidden)")
        assert page.input_value("#c-title") == "" # verify form reset
        page.click("#content-modal button:has-text('Cancel')")

        page.click("#btn-study")
        page.wait_for_selector("#tab-study.active")
        page.click("button:has-text('Add Study Topic')")
        page.wait_for_selector("#study-modal:not(.hidden)")
        page.fill("#s-topic", "Playwright Automation Testing")
        page.fill("#s-progress", "75")
        page.click("#study-modal button:has-text('Save')")
        time.sleep(0.5)

        page.click("#btn-schedule")
        page.wait_for_selector("#tab-schedule.active")
        page.click("button:has-text('Repack Schedule')")
        time.sleep(0.5)

        page.click("#btn-telemetry")
        page.wait_for_selector("#tab-telemetry.active")

        # 5. Page Reload persistence check
        page.reload()
        assert page.url == f"{BASE_URL}/"

        context.close()
        browser.close()

    assert len(errors) == 0, f"Browser console errors encountered: {errors}"
