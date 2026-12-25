"""Create or refresh the QA Excel workbook for an environment.

    python -m tools.excel_template --env staging          # create test_data/staging/expected_results.xlsx
    python -m tools.excel_template --env dev --refresh    # update dropdowns/reference sheets, keep QA rows

New workbooks get one sheet per module, pre-filled with a "Page loads" row for every screen.
An existing workbook's test rows are never changed; only "How to use", "Pages" and "Lists" are rebuilt.
"""
import argparse
import sys
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config.config import Config  # noqa: E402
from pages.base_page import alternatives  # noqa: E402
from pages.registry import MODULES, all_pages  # noqa: E402
from utils.excel_cases import CHECKS, COLUMNS, workbook_path  # noqa: E402

PREFIX = {"Dashboard": "DASH", "People": "PPL", "Attendance & Leaves": "ATT", "Payroll": "PAY",
          "Travel & Expenses": "TRV", "Performance": "PERF", "Learning & Development": "LND",
          "Recruitment & Onboarding": "REC", "Offboarding": "OFF", "Facilities & Inventory": "FAC",
          "Communication": "COM", "Settings": "SET"}

HEADER_HELP = {
    "Run": "Y = run this row, N = skip it. Empty means Y.",
    "Case ID": "Your ID for the case, unique within the sheet, e.g. PAY-010.",
    "Description": "What the case checks, in your words. Shown in reports.",
    "Role": "Which login to use: user, admin, ... Empty = the role given on the command line (default user).",
    "Page": "Screen to open. Pick from the list (see sheet 'Pages'), or type a URL path like /home/leave.",
    "Tab": "Optional. Tab to select after opening, e.g. Leave Balance.",
    "Search": "Optional. Text to type in the screen's search box.",
    "Open": "Optional. Button(s) to click BEFORE filling fields, e.g. Apply Leave (opens a form). Separate with ;",
    "Fill Fields": "Optional. Field=Value pairs, field = the label you see. e.g. Monthly Salary=50000; Gender=Male",
    "Click": "Optional. Button(s) to click AFTER filling, e.g. Calculate. Separate with ;",
    "Check": "What to verify. Pick from the list; see sheet 'How to use'.",
    "Target": "Depends on Check: which row (Column=Value; ...) or which field (its label).",
    "Expected": "The expected result. Supports: 6 | 600,000 | >=1 | <10 | != Rejected | contains: Approved | "
                "starts with: 2026 | any | empty",
    "Changes Data": "Y if this case creates/changes data (e.g. submits a request). Such rows are SKIPPED on "
                    "read-only environments (live, demo). Clicking Save/Submit/Apply Now/... counts as Y automatically.",
    "Notes": "Free text, ignored by the tests.",
}
WIDTHS = {"Run": 6, "Case ID": 11, "Description": 34, "Role": 8, "Page": 30, "Tab": 16, "Search": 14,
          "Open": 16, "Fill Fields": 34, "Click": 14, "Check": 15, "Target": 30, "Expected": 30,
          "Changes Data": 9, "Notes": 25}

# Worked examples, verified against dev (data-dependent, so only added to the dev workbook).
DEV_EXAMPLES = {
    "Dashboard": [
        ["Y", "DASH-101", "Dashboard shows the Application Status widget", "", "Dashboard", "", "", "", "", "",
         "Text visible", "", "Application Status", "N", "example"],
    ],
    "People": [
        ["Y", "PPL-101", "Profile has KYC and Payroll Details tabs", "", "Profile", "", "", "", "", "",
         "Tabs", "", "Basic Information; KYC; Payroll Details", "N", "example"],
        ["Y", "PPL-102", "Team Profiles table columns", "", "Team Profiles", "", "", "", "", "",
         "Columns", "", "Employee Name; Email; Gender", "N", "example"],
    ],
    "Attendance & Leaves": [
        ["Y", "ATT-101", "Sick leave on 31 Dec is approved", "", "My Leaves", "", "", "", "", "",
         "Row exists", "Leave Type=Sick Leave; Start Date=2026-12-31", "Status=Approved; Leave Category=Full", "N",
         "example"],
        ["Y", "ATT-102", "User has at least one leave record", "", "My Leaves", "", "", "", "", "",
         "Row count", "", ">=1", "N", "example"],
        ["Y", "ATT-103", "Leave Balance tab updates the URL", "", "My Leaves", "Leave Balance", "", "", "", "",
         "URL contains", "", "tab=leave-balance", "N", "example"],
        ["Y", "ATT-104", "At least one approved leave", "", "My Leaves", "", "", "", "", "",
         "Row count", "Status=Approved", ">=1", "N", "example"],
        ["Y", "ATT-106", "No leave request dated 2020", "", "My Leaves", "", "", "", "", "",
         "Row not exists", "Start Date=starts with: 2020", "", "N", "example"],
        ["Y", "ATT-105", "Apply Leave form opens with Leave Type field", "", "My Leaves", "", "", "Apply Leave", "",
         "", "Text visible", "", "Leave Urgency", "N", "opens the form only; nothing is submitted"],
    ],
    "Payroll": [
        ["Y", "PAY-101", "Annual income = monthly salary x months", "", "Tax Calculator", "", "", "",
         "Monthly Salary=50000; No of Months=12; Social Security Fund=66000", "Calculate",
         "Field value", "Total Annual Income", "600,000", "N", "example"],
        ["Y", "PAY-102", "Total deductions include SSF", "", "Tax Calculator", "", "", "",
         "Monthly Salary=50000; No of Months=12; Social Security Fund=66000", "Calculate",
         "Field value", "Total Annual Deductions", "66,000", "N", "example"],
        ["Y", "PAY-103", "SSF is required", "", "Tax Calculator", "", "", "",
         "Monthly Salary=50000; No of Months=12", "Calculate",
         "Message", "", "Total annual SSF amount must be greater than 0", "N", "example"],
        ["Y", "PAY-104", "Marital status defaults to Single", "", "Tax Calculator", "", "", "", "", "",
         "Field value", "Marital Status", "Single", "N", "example"],
    ],
    "Communication": [
        ["Y", "COM-101", "Notifications table columns", "", "Notifications", "", "", "", "", "",
         "Columns", "", "To User; From User; Subject; Status", "N", "example"],
    ],
    "Settings": [
        ["Y", "SET-101", "Change password form is shown", "", "Settings", "", "", "", "", "",
         "Text visible", "", "Confirm Password", "N", "example"],
    ],
}

BLUE = PatternFill("solid", fgColor="305496")
LIGHT = PatternFill("solid", fgColor="D9E1F2")


def _style_header(ws, comments=True):
    for i, name in enumerate(COLUMNS, start=1):
        c = ws.cell(row=1, column=i, value=name)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = BLUE
        c.alignment = Alignment(wrap_text=True, vertical="center")
        if comments and name in HEADER_HELP:
            c.comment = Comment(HEADER_HELP[name], "Automation")
            c.comment.width, c.comment.height = 320, 120
        ws.column_dimensions[c.column_letter].width = WIDTHS.get(name, 15)
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:{ws.cell(row=1, column=len(COLUMNS)).column_letter}1"


def _add_validations(ws, n_pages):
    ws.data_validations.dataValidation = []
    col = {name: ws.cell(row=1, column=i + 1).column_letter for i, name in enumerate(COLUMNS)}
    yn = DataValidation(type="list", formula1="=Lists!$B$2:$B$3", allow_blank=True)
    check = DataValidation(type="list", formula1=f"=Lists!$A$2:$A${len(CHECKS) + 1}", allow_blank=True,
                           showErrorMessage=True, error="Pick a Check from the list (see 'How to use').")
    page = DataValidation(type="list", formula1=f"=Lists!$C$2:$C${n_pages + 1}", allow_blank=True,
                          showErrorMessage=False)   # allow typing a URL path too
    for dv, cols in ((yn, ("Run", "Changes Data")), (check, ("Check",)), (page, ("Page",))):
        ws.add_data_validation(dv)
        for c in cols:
            dv.add(f"{col[c]}2:{col[c]}1000")


def _build_reference(wb):
    for name in ("How to use", "Pages", "Lists"):
        if name in wb.sheetnames:
            del wb[name]
    # Lists (hidden): dropdown sources
    ls = wb.create_sheet("Lists")
    ls.append(["Check", "YesNo", "Page"])
    pages = all_pages()
    rows = max(len(CHECKS), len(pages), 2)
    checks, yn = list(CHECKS), ["Y", "N"]
    for i in range(rows):
        ls.append([checks[i] if i < len(checks) else None, yn[i] if i < 2 else None,
                   pages[i][1].display_name() if i < len(pages) else None])
    ls.sheet_state = "hidden"

    # Pages: what QA can refer to
    ps = wb.create_sheet("Pages", 0)
    ps.append(["Module", "Page (use in 'Page' column)", "URL path", "Tabs", "Key columns", "Buttons"])
    for c in ps[1]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), BLUE
    fmt = lambda items: "; ".join(alternatives(x)[0] for x in items)  # noqa: E731
    for module, p in pages:
        ps.append([module, p.display_name(), p.PATH, fmt(p.TABS), fmt(p.COLUMNS), fmt(p.BUTTONS)])
    for letter, w in zip("ABCDEF", (24, 36, 38, 40, 60, 50)):
        ps.column_dimensions[letter].width = w
    ps.freeze_panes = "A2"

    # How to use
    hs = wb.create_sheet("How to use", 0)
    hs.column_dimensions["A"].width = 22
    hs.column_dimensions["B"].width = 110
    lines = [
        ("HRIS test cases", None),
        ("", "Each row in a module sheet is one test case. Fill a row, save the file, run the tests."),
        ("", "The tests open the Page, then (if filled) select Tab, Search, click Open, fill the fields, "
             "click Click, and finally run the Check against Expected."),
        ("Run the tests", None),
        ("All cases", "pytest tests/excel --env staging"),
        ("One module", 'pytest tests/excel --env staging -k "Payroll"'),
        ("One case", 'pytest tests/excel --env staging -k "PAY-101"'),
        ("Results", "A copy of this workbook with Result / Actual / Details is written to reports/<env>/ "
                    "(file name expected_results_RESULT_<date>.xlsx). Green = passed, red = failed, grey = skipped."),
        ("Columns", None),
        *[(k, v) for k, v in HEADER_HELP.items()],
        ("Check types", None),
        *[(k, v) for k, v in CHECKS.items()],
        ("Expected values", None),
        ("6  /  600,000", "Exact value. Numbers are compared as numbers (600000 = 600,000.00). Text ignores upper/lower case."),
        (">=1  <10  >5  <=3", "Number comparisons."),
        ("!= Rejected", "Anything except this value."),
        ("contains: Approved", "Value contains the text."),
        ("starts with: 2026", "Value starts with the text."),
        ("any  /  empty", "Has some value / has no value."),
        ("Lists", "Columns, Tabs, Buttons, Fill Fields, Target, Expected (for rows) take several items "
                  "separated by ;  e.g.  Leave Type=Sick Leave; Status=Approved"),
        ("Safety", None),
        ("Live and demo", "Read-only. Rows with Changes Data = Y, or that click Save / Submit / Apply Now / Create / "
                          "Delete / Approve / Reject / Send / Update ..., are skipped there automatically."),
        ("Pages per role", "If the chosen role can't see a Page in its menu, the row is skipped (not failed)."),
        ("Environments", "Each environment has its own workbook: test_data/<env>/expected_results.xlsx, "
                         "because data differs (employees, balances, ...)."),
        ("New screens", "Not in the 'Pages' list? Use its URL path in the Page column, e.g. /home/leave."),
    ]
    for key, text in lines:
        hs.append([key, text])
        r = hs.max_row
        if text is None:
            hs.cell(row=r, column=1).font = Font(bold=True, size=12, color="FFFFFF")
            hs.cell(row=r, column=1).fill = BLUE
            hs.cell(row=r, column=2).fill = BLUE
        else:
            hs.cell(row=r, column=1).font = Font(bold=True)
            hs.cell(row=r, column=1).fill = LIGHT
            hs.cell(row=r, column=2).alignment = Alignment(wrap_text=True, vertical="top")
    hs["A1"].font = Font(bold=True, size=14, color="FFFFFF")
    return len(pages)


def build(env: str, refresh: bool = False) -> Path:
    Config.load(env)
    path = workbook_path(env)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if not refresh:
            raise SystemExit(f"{path} already exists. Use --refresh to update its reference sheets "
                             f"(your test rows are kept).")
        wb = load_workbook(path)
    else:
        wb = Workbook()
        wb.remove(wb.active)
        for module, pages in MODULES.items():
            ws = wb.create_sheet(module)
            _style_header(ws)
            for i, p in enumerate(pages, start=1):
                ws.append(["Y", f"{PREFIX[module]}-{i:03d}", f"{p.display_name()} opens", "", p.display_name(),
                           "", "", "", "", "", "Page loads", "", "", "N", ""])
            if env == "dev":
                for row in DEV_EXAMPLES.get(module, []):
                    ws.append(row)
    for module in MODULES:   # add sheets for modules added since the workbook was created
        if module not in wb.sheetnames:
            _style_header(wb.create_sheet(module))
    n_pages = _build_reference(wb)
    for ws in wb.worksheets:
        if ws.title in MODULES:
            _style_header(ws)
            _add_validations(ws, n_pages)
            for row in ws.iter_rows(min_row=2):
                for c in row:
                    c.alignment = Alignment(wrap_text=True, vertical="top")
    order = ["How to use"] + [m for m in MODULES if m in wb.sheetnames] + \
            [s for s in wb.sheetnames if s not in MODULES and s not in ("How to use", "Pages", "Lists")] + ["Pages", "Lists"]
    wb._sheets = [wb[s] for s in order]
    wb.active = 0
    wb.save(path)
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--env", default="dev")
    ap.add_argument("--refresh", action="store_true", help="update dropdowns/reference sheets of an existing workbook")
    ap.add_argument("--all", action="store_true", help="every environment in config/environments")
    a = ap.parse_args()
    from config.config import available_envs
    for env in (available_envs() if a.all else [a.env]):
        p = workbook_path(env)
        if p.exists() and not a.refresh:
            print(f"exists, left unchanged: {p}  (use --refresh to update its reference sheets)")
            continue
        print(("refreshed " if p.exists() else "created ") + str(build(env, p.exists())))


if __name__ == "__main__":
    main()
