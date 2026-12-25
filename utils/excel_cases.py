"""Excel-driven test cases: QA writes rows (screen, steps, check, expected result) in
test_data/<env>/expected_results.xlsx; each row becomes one pytest test. After the run, a copy
of the workbook with Result / Actual / Details filled in is written to reports/<env>/.
"""
import re
import shutil
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from config.config import Config

# ---- workbook layout (shared with tools/excel_template.py) ----
COLUMNS = ["Run", "Case ID", "Description", "Role", "Page", "Tab", "Search", "Open", "Fill Fields",
           "Click", "Check", "Target", "Expected", "Changes Data", "Notes"]
RESULT_COLUMNS = ["Result", "Actual", "Details"]
REFERENCE_SHEETS = ("How to use", "Pages", "Lists", "Summary")

CHECKS = {
    "Page loads":       "Screen opens without login redirect, blank page or error message. Expected: (empty)",
    "Text visible":     "Expected text appears on the screen. Expected: the text",
    "Text not visible": "Expected text does NOT appear on the screen. Expected: the text",
    "Heading":          "Screen heading. Expected: heading text",
    "Columns":          "Table has these columns. Expected: Col A; Col B",
    "Tabs":             "Screen has these tabs. Expected: Tab A; Tab B",
    "Buttons":          "Screen has these buttons. Expected: Button A; Button B",
    "Row exists":       "A table row matches Target. Expected (optional): values in that row, Col=Value; Col=Value",
    "Row not exists":   "No table row matches Target. Expected: (empty)",
    "Row count":        "Number of rows (matching Target if given). Expected: 5, >=1, <10 ...",
    "Field value":      "Value of a form field. Target: field label. Expected: value",
    "Message":          "A validation / success / error message is shown. Expected: the message (or part of it)",
    "URL contains":     "Browser address contains text. Expected: e.g. tab=leave-balance",
}

# Buttons whose click usually creates/changes data. Rows that click them count as "Changes Data".
RISKY_CLICK = re.compile(r"\b(save|submit|apply now|create|delete|remove|approve|reject|send|update|confirm|"
                         r"upload|publish|assign|cancel request|withdraw|resign|request now)\b", re.I)


OVERRIDE_PATH: Path | None = None   # set by `pytest --excel <file>`


def workbook_path(env: str | None = None) -> Path:
    if OVERRIDE_PATH and env is None:
        return OVERRIDE_PATH
    return Config.TEST_DATA_DIR / (env or Config.ENV) / "expected_results.xlsx"


@dataclass
class Case:
    sheet: str
    row: int
    case_id: str
    description: str = ""
    role: str = ""
    page: str = ""
    tab: str = ""
    search: str = ""
    open: str = ""
    fill: str = ""
    click: str = ""
    check: str = ""
    target: str = ""
    expected: str = ""
    changes_data: bool = False
    run: bool = True
    problems: list = field(default_factory=list)

    @property
    def ref(self) -> str:
        return f"{self.sheet}!{self.row}"

    @property
    def test_id(self) -> str:
        return f"{self.sheet} | {self.case_id}"

    @property
    def writes_data(self) -> bool:
        return self.changes_data or bool(RISKY_CLICK.search(f"{self.open} ; {self.click}"))


def _cell(v) -> str:
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    if isinstance(v, datetime):
        return v.strftime("%Y-%m-%d")
    return str(v).strip()


def _yes(v: str, default: bool) -> bool:
    v = v.strip().lower()
    if not v:
        return default
    return v in ("y", "yes", "true", "1", "x")


def load_cases(path: Path | None = None) -> list[Case]:
    from openpyxl import load_workbook
    path = path or workbook_path()
    if not path.exists():
        return []
    wb = load_workbook(path, data_only=True)
    cases, seen = [], {}
    for ws in wb.worksheets:
        if ws.title in REFERENCE_SHEETS or ws.sheet_state != "visible":
            continue
        header = [_cell(c.value) for c in ws[1]]
        if "Case ID" not in header or "Check" not in header:
            continue
        col = {name: header.index(name) for name in COLUMNS if name in header}
        for row in ws.iter_rows(min_row=2):
            values = [_cell(c.value) for c in row]
            get = lambda name: values[col[name]] if name in col and col[name] < len(values) else ""  # noqa: E731
            if not get("Case ID") and not get("Page") and not get("Check"):
                continue
            c = Case(sheet=ws.title, row=row[0].row, case_id=get("Case ID") or f"row {row[0].row}",
                     description=get("Description"), role=get("Role").lower(), page=get("Page"), tab=get("Tab"),
                     search=get("Search"), open=get("Open"), fill=get("Fill Fields"), click=get("Click"),
                     check=get("Check"), target=get("Target"), expected=get("Expected"),
                     changes_data=_yes(get("Changes Data"), False), run=_yes(get("Run"), True))
            if not c.page:
                c.problems.append("'Page' is empty")
            if c.check not in CHECKS:
                c.problems.append(f"unknown Check '{c.check}'. Use one of: {', '.join(CHECKS)}")
            key = (c.sheet, c.case_id)
            if key in seen:
                c.problems.append(f"duplicate Case ID (also in row {seen[key]})")
            seen[key] = c.row
            cases.append(c)
    return cases


# ---------- parsing & comparing ----------

def split_list(text: str) -> list[str]:
    """'A; B' or one item per line -> ['A', 'B']"""
    return [p.strip() for p in re.split(r"[;\n]", text or "") if p.strip()]


def split_pairs(text: str) -> list[tuple[str, str]]:
    """'Col=Value; Col2=Value2' -> [('Col', 'Value'), ...]"""
    pairs = []
    for part in split_list(text):
        if "=" not in part:
            raise ValueError(f"'{part}' should look like Name=Value")
        k, v = part.split("=", 1)
        pairs.append((k.strip(), v.strip()))
    return pairs


def _norm(s) -> str:
    return " ".join(str(s or "").split()).lower()


def _number(s):
    t = re.sub(r"(?i)^(rs\.?|npr|\$)\s*", "", str(s or "").strip()).replace(",", "")
    try:
        return float(t)
    except ValueError:
        return None


def matches(actual, expected: str) -> bool:
    """Compare a screen value with what QA wrote. Supports:
    any / not empty, empty, >N, >=N, <N, <=N, !=X, contains: X, starts with: X, plain equality
    (case-insensitive, numbers compared as numbers: 600000 == 600,000.00)."""
    exp = str(expected or "").strip()
    act = str(actual or "").strip()
    low = exp.lower()
    if low in ("any", "not empty"):
        return act != ""
    if low == "empty":
        return act == ""
    m = re.match(r"^(>=|<=|!=|>|<)\s*(.+)$", exp)
    if m:
        op, val = m.groups()
        a, b = _number(act), _number(val)
        if op == "!=":
            return (a != b) if (a is not None and b is not None) else _norm(act) != _norm(val)
        if a is None or b is None:
            return False
        return {">": a > b, ">=": a >= b, "<": a < b, "<=": a <= b}[op]
    m = re.match(r"(?i)^(contains|starts with)\s*:?\s*(.+)$", exp)
    if m:
        kind, val = m.groups()
        return _norm(act).startswith(_norm(val)) if kind.lower() == "starts with" else _norm(val) in _norm(act)
    a, b = _number(act), _number(exp)
    if a is not None and b is not None:
        return abs(a - b) < 1e-9
    return _norm(act) == _norm(exp)


def column(row: dict, name: str):
    """Value of a column by header text, case-insensitive. KeyError lists the available columns."""
    for k, v in row.items():
        if _norm(k) == _norm(name):
            return v
    raise KeyError(f"no column '{name}'. Columns: {', '.join(row)}")


# ---------- results workbook ----------

RESULTS: dict[str, dict] = {}   # ref -> {"status", "actual", "details"}


def record(ref: str, status: str, actual: str = "", details: str = ""):
    prev = RESULTS.get(ref, {})
    RESULTS[ref] = {"status": status, "actual": actual or prev.get("actual", ""),
                    "details": details or prev.get("details", "")}


def write_results(source: Path | None = None) -> Path | None:
    from openpyxl import load_workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    source = source or workbook_path()
    if not source.exists() or not RESULTS:
        return None
    Config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out = Config.REPORTS_DIR / f"expected_results_RESULT_{datetime.now():%Y%m%d_%H%M%S}.xlsx"
    shutil.copyfile(source, out)
    wb = load_workbook(out)
    fills = {"PASSED": "C6EFCE", "FAILED": "FFC7CE", "ERROR": "FFC7CE", "SKIPPED": "EDEDED", "NOT RUN": "EDEDED"}
    summary: dict[str, dict] = {}
    for ws in wb.worksheets:
        if ws.title in REFERENCE_SHEETS:
            continue
        header = [c.value for c in ws[1]]
        if "Case ID" not in header:
            continue
        start = header.index("Result") + 1 if "Result" in header else ws.max_column + 1
        for i, name in enumerate(RESULT_COLUMNS):
            h = ws.cell(row=1, column=start + i, value=name)
            h.font = Font(bold=True, color="FFFFFF")
            h.fill = PatternFill("solid", fgColor="305496")
        ws.column_dimensions[ws.cell(row=1, column=start).column_letter].width = 11
        ws.column_dimensions[ws.cell(row=1, column=start + 1).column_letter].width = 40
        ws.column_dimensions[ws.cell(row=1, column=start + 2).column_letter].width = 70
        counts = summary.setdefault(ws.title, {})
        for r in range(2, ws.max_row + 1):
            if not any(ws.cell(row=r, column=c).value for c in (2, 5, 11)):
                continue
            res = RESULTS.get(f"{ws.title}!{r}", {"status": "NOT RUN", "actual": "", "details": ""})
            cells = [ws.cell(row=r, column=start + i, value=v)
                     for i, v in enumerate((res["status"], res["actual"], res["details"]))]
            cells[0].fill = PatternFill("solid", fgColor=fills.get(res["status"], "FFFFFF"))
            cells[0].font = Font(bold=True)
            for c in cells:
                c.alignment = Alignment(wrap_text=True, vertical="top")
            counts[res["status"]] = counts.get(res["status"], 0) + 1
    # Summary sheet first
    if "Summary" in wb.sheetnames:
        del wb["Summary"]
    ws = wb.create_sheet("Summary", 0)
    ws.append([f"Results: {Config.ENV_LABEL} ({Config.BASE_URL})", "", "", "", "", ""])
    ws.append([f"Run at {datetime.now():%Y-%m-%d %H:%M}   role: {Config.ROLE}", "", "", "", "", ""])
    ws.append([])
    ws.append(["Module", "Passed", "Failed", "Error", "Skipped", "Not run"])
    for c in ws[4]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="305496")
    for module, counts in summary.items():
        ws.append([module, counts.get("PASSED", 0), counts.get("FAILED", 0), counts.get("ERROR", 0),
                   counts.get("SKIPPED", 0), counts.get("NOT RUN", 0)])
    ws["A1"].font = Font(bold=True, size=13)
    ws.column_dimensions["A"].width = 30
    wb.active = 0
    wb.save(out)
    return out
