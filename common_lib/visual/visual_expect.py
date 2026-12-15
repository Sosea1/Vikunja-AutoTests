from pathlib import Path

import allure
from playwright.sync_api import Page

from common_lib.visual.image_comparator import compare


class VisualExpect:
    def __init__(self, directory: Path, update: bool):
        self.directory = directory
        self.update = update

    @allure.step("Проверить страницу {name}")
    def __call__(self, page: Page, name: str):
        page.wait_for_load_state("load")
        page.evaluate("document.fonts.ready")
        page.wait_for_function("Array.from(document.images).every(img => img.complete)")
        actual = page.screenshot(full_page=True, animations="disabled", caret="hide")
        baseline = self.directory / f"{name}.png"
        if self.update:
            self.directory.mkdir(exist_ok=True)
            baseline.write_bytes(actual)
        else:
            compare(actual, baseline)
