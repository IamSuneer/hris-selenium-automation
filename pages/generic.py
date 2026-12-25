"""Generic actions that work on ANY screen, driven by what a person sees (labels, button texts,
column headers). Used by the Excel test runner, so QA can describe tests without code."""
import time

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import Select, WebDriverWait

from config.config import Config
from pages.base_page import BasePage, button

MESSAGE_SELECTORS = (".input-label-invalid, .invalid-feedback, .toast-message, .toast-body, .toast-title, "
                     "[role='alert'], .alert, .swal2-title, .swal2-html-container, .error-message, "
                     ".text-danger:not(label *)")


class FieldNotFound(Exception):
    pass


# Finds the control that belongs to a visible label. The control is looked up inside the label's own
# container, not via label[for], because some labels in the app point at the wrong field.
_FIND_FIELD_JS = r"""
const want = arguments[0].replace(/\s+/g, ' ').replace(/\*/g, '').trim().toLowerCase();
const norm = s => (s || '').replace(/\s+/g, ' ').replace(/\*/g, '').trim().toLowerCase();
const visible = e => !!(e && (e.offsetParent !== null || e.getClientRects().length));
const inContent = e => !e.closest('header') && !e.closest('nav.sidebar__nav');
const CONTROLS = 'input:not([type=hidden]), select, textarea, ng-select';

function controlNear(label) {
  let box = label.parentElement;
  for (let i = 0; i < 3 && box; i++, box = box.parentElement) {
    const found = [...box.querySelectorAll(CONTROLS)].filter(c => !c.closest('ng-select') || c.tagName === 'NG-SELECT');
    if (found.length) {
      if (found.every(c => c.type === 'radio')) return {el: box, kind: 'radio'};
      return {el: found[0], kind: found[0].tagName === 'NG-SELECT' ? 'ngselect' : (found[0].type || found[0].tagName).toLowerCase()};
    }
  }
  return null;
}
for (const label of document.querySelectorAll('label, .form-label')) {
  if (!visible(label) || !inContent(label) || norm(label.textContent) !== want) continue;
  // skip the "Yes"/"No" labels of radio options: they are values, not field names
  const own = label.htmlFor && document.getElementById(label.htmlFor);
  if (own && own.type === 'radio') continue;
  const hit = controlNear(label);
  if (hit) return hit;
}
for (const c of document.querySelectorAll(CONTROLS)) {
  if (!visible(c) || !inContent(c)) continue;
  const names = [c.placeholder, c.getAttribute('formcontrolname'), c.name, c.id, c.getAttribute('aria-label')];
  if (names.some(n => norm(n) === want))
    return {el: c, kind: c.tagName === 'NG-SELECT' ? 'ngselect' : (c.type || c.tagName).toLowerCase()};
}
return null;
"""

_READ_TABLE_JS = r"""
const visible = e => !!(e && (e.offsetParent !== null || e.getClientRects().length));
const t = [...document.querySelectorAll('table')].find(x => visible(x) && !x.closest('header'));
if (!t || !t.tHead || !t.tHead.rows.length) return null;
const headers = [...t.tHead.rows[0].cells].map((c, i) => c.innerText.replace(/\s+/g, ' ').trim() || ('Column ' + (i + 1)));
const rows = [];
for (const tbody of t.tBodies) for (const r of tbody.rows) {
  if (!visible(r)) continue;
  const cells = [...r.cells];
  if (cells.length === 1 && cells[0].colSpan > 1) continue;            // "no records" row
  const row = {};
  cells.forEach((c, i) => row[headers[i] || ('Column ' + (i + 1))] = c.innerText.replace(/\s+/g, ' ').trim());
  rows.push(row);
}
return {headers, rows, body: t.tBodies[0] ? t.tBodies[0].innerText : ''};
"""

EMPTY_TEXTS = ("record(s) not found", "no data found", "no trainings created yet", "no record")


class GenericPage(BasePage):

    # ---------- waiting ----------
    def settle(self, seconds: float = 1.0):
        """Let the SPA finish its requests after an action."""
        self.wait_ready()
        time.sleep(seconds)
        try:
            WebDriverWait(self.driver, Config.EXPLICIT_WAIT).until(lambda d: not self._is_loading())
        except TimeoutException:
            pass

    def _is_loading(self) -> bool:
        return bool(self.driver.execute_script(
            "const t=[...document.querySelectorAll('table tbody')].find(b=>b.offsetParent!==null);"
            "return !!(t && /^\\s*Loading\\.\\.\\.\\s*$/i.test(t.innerText));"))

    # ---------- buttons ----------
    def click_button(self, text: str):
        self.click(button(text))
        self.settle()

    # ---------- fields ----------
    def _field(self, label: str):
        hit = self.driver.execute_script(_FIND_FIELD_JS, label)
        if not hit:
            raise FieldNotFound(f"No field labelled '{label}' on this screen")
        return hit["el"], hit["kind"]

    def fill(self, label: str, value: str):
        el, kind = self._field(label)
        value = "" if value is None else str(value)
        if kind == "select-one" or el.tag_name == "select":
            Select(el).select_by_visible_text(value)
        elif kind == "radio":
            option = el.find_elements(By.XPATH, f".//label[normalize-space()={_q(value)}]")
            if not option:
                raise FieldNotFound(f"'{label}' has no option '{value}'")
            self.driver.execute_script("arguments[0].click();", option[0])
        elif kind == "checkbox":
            want = value.strip().lower() in ("y", "yes", "true", "1", "checked", "on")
            if el.is_selected() != want:
                self.driver.execute_script("arguments[0].click();", el)
        elif kind == "ngselect":
            el.click()
            box = el.find_element(By.CSS_SELECTOR, "input")
            box.send_keys(value)
            time.sleep(0.8)
            box.send_keys(Keys.ENTER)
        else:
            if el.get_attribute("readonly"):
                # date pickers etc.: set the value the way Angular listens for it
                self.driver.execute_script(
                    "arguments[0].value=arguments[1];"
                    "arguments[0].dispatchEvent(new Event('input',{bubbles:true}));"
                    "arguments[0].dispatchEvent(new Event('change',{bubbles:true}));", el, value)
            else:
                el.clear()
                el.send_keys(Keys.CONTROL, "a")
                el.send_keys(Keys.DELETE)
                el.send_keys(value)

    def field_value(self, label: str) -> str:
        el, kind = self._field(label)
        if kind == "select-one" or el.tag_name == "select":
            return Select(el).first_selected_option.text.strip()
        if kind == "radio":
            return self.driver.execute_script("""
                const r=[...arguments[0].querySelectorAll('input[type=radio]')].find(i=>i.checked);
                if(!r) return '';
                const l=document.querySelector('label[for="'+r.id+'"]')||r.parentElement;
                return l.textContent.trim();""", el)
        if kind == "checkbox":
            return "Yes" if el.is_selected() else "No"
        if kind == "ngselect":
            return " ".join(e.text.strip() for e in el.find_elements(By.CSS_SELECTOR, ".ng-value-label"))
        return (el.get_attribute("value") or "").strip()

    # ---------- table ----------
    def show_all_rows(self):
        """Pick the biggest 'Rows per page' option so checks see every row, not just page 1."""
        sizes = [e for e in self.driver.find_elements(By.CSS_SELECTOR, "select[name$='_length']") if e.is_displayed()]
        if sizes:
            sel = Select(sizes[0])
            last = sel.options[-1].text
            if sel.first_selected_option.text != last:
                sel.select_by_visible_text(last)
                self.settle()

    def table(self) -> dict | None:
        self.settle(0.5)
        try:
            WebDriverWait(self.driver, Config.EXPLICIT_WAIT).until(
                lambda d: d.execute_script(_READ_TABLE_JS) is not None)
        except TimeoutException:
            return None
        return self.driver.execute_script(_READ_TABLE_JS)

    def search(self, text: str):
        from pages.components.data_table import DataTable
        DataTable(self.driver).search(text)
        self.settle(1.5)

    # ---------- page text ----------
    def messages(self) -> list[str]:
        out = []
        for e in self.driver.find_elements(By.CSS_SELECTOR, MESSAGE_SELECTORS):
            try:
                if e.is_displayed() and e.text.strip():
                    out.append(" ".join(e.text.split()))
            except Exception:  # noqa: BLE001 - toast vanished
                pass
        return out

    def body_text(self) -> str:
        """All visible text except the top header and sidebar, including side panels and pop-ups."""
        text = self.driver.execute_script("""
            let text = document.body.innerText || '';
            for (const sel of ['header#header', 'nav.sidebar__nav'])
                for (const e of document.querySelectorAll(sel)) text = text.replace(e.innerText || '', '');
            return text;""")
        return " ".join((text or "").split())


def _q(s: str) -> str:
    from pages.base_page import _xpath_str
    return _xpath_str(s)
