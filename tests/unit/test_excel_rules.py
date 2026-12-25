"""Fast checks (no browser) of how Excel 'Expected' values are compared and how rows are read."""
import pytest

from utils.excel_cases import Case, matches, split_pairs


@pytest.mark.parametrize("actual, expected, ok", [
    ("600,000", "600000", True), ("600,000.00", "600,000", True), ("Rs. 1,200", "1200", True),
    ("Approved", "approved", True), ("Approved", "Rejected", False),
    ("  Sick   Leave ", "Sick Leave", True),
    ("11", ">=1", True), ("0", ">=1", False), ("5", "<10", True), ("10", "<10", False), ("3", ">2", True),
    ("Approved", "!= Rejected", True), ("Rejected", "!= Rejected", False),
    ("Leave Approved by HR", "contains: approved", True), ("Pending", "contains: approved", False),
    ("2026-12-31", "starts with: 2026", True), ("2025-01-01", "starts with: 2026", False),
    ("x", "any", True), ("", "any", False), ("", "empty", True), ("x", "empty", False),
    ("abc", ">=1", False),
])
def test_matches(actual, expected, ok):
    assert matches(actual, expected) is ok


def test_split_pairs():
    assert split_pairs("Leave Type=Sick Leave; Status = Approved") == [("Leave Type", "Sick Leave"), ("Status", "Approved")]
    assert split_pairs("A=x=y") == [("A", "x=y")]
    with pytest.raises(ValueError):
        split_pairs("no equals sign")


@pytest.mark.parametrize("open_, click, flag, writes", [
    ("", "Calculate", False, False), ("Apply Leave", "Apply Now", False, True), ("", "Save", False, True),
    ("Create New Travel Request", "", False, True), ("", "Apply Filter", False, False), ("", "", True, True),
])
def test_rows_that_change_data_are_detected(open_, click, flag, writes):
    assert Case("S", 2, "X", open=open_, click=click, changes_data=flag).writes_data is writes
