"""Tests the pass/fail logic with a stand-in for Batfish. CI also runs validate.py against the real one."""
import sys
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).parents[1]))
import validate as v


def fake(monkeypatch, reachable, refs=(), ospf="ESTABLISHED"):
    ans = lambda rows: NS(answer=lambda: NS(frame=lambda: NS(to_dict=lambda _: list(rows))))
    monkeypatch.setattr(v, "getting_through", lambda bf, start, src, dst, **headers: ["a packet"] if (src, dst) in reachable else [])
    return NS(q=NS(fileParseStatus=lambda: ans([{"File_Name": "a.cfg", "Status": "PASSED"}]),
                   undefinedReferences=lambda: ans(refs),
                   ospfSessionCompatibility=lambda: ans([{"Interface": "a", "Remote_Interface": "b", "Session_Status": ospf}])))


STAFF_TO_SERVER = ("10.10.10.50", "10.10.50.10")
GUEST_DHCP = ("10.10.30.50", "10.10.254.1")
GUEST_TO_FINANCE = ("10.10.30.50", "10.10.20.10")


def test_safe_change_passes(monkeypatch):
    assert v.show(v.run(fake(monkeypatch, {STAFF_TO_SERVER, GUEST_DHCP}))) == 0


def test_guest_leak_blocks_the_change(monkeypatch, capsys):
    assert v.show(v.run(fake(monkeypatch, {STAFF_TO_SERVER, GUEST_DHCP, GUEST_TO_FINANCE}))) == 1
    assert "[FAIL] Guest cannot reach Finance" in capsys.readouterr().out


def test_outage_blocks_the_change(monkeypatch):
    assert v.show(v.run(fake(monkeypatch, set()))) == 1


def test_missing_acl_and_broken_ospf_block_the_change(monkeypatch):
    ref = {"File_Name": "a.cfg", "Struct_Type": "extended ipv4 access-list", "Ref_Name": "GONE"}
    assert v.show(v.run(fake(monkeypatch, {STAFF_TO_SERVER, GUEST_DHCP}, refs=[ref]))) == 1
    assert v.show(v.run(fake(monkeypatch, {STAFF_TO_SERVER, GUEST_DHCP}, ospf="AREA_MISMATCH"))) == 1
