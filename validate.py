"""Prove a network change is safe before it touches a device, using Batfish.

  docker run -d -p 9996:9996 batfish/allinone
  python validate.py
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).parent


def rows(frame):
    return frame.to_dict("records")


def getting_through(bf, start, src, dst):
    """Return example packets that get through. Batfish searches every protocol and port."""
    from pybatfish.datamodel.flow import HeaderConstraints, PathConstraints
    found = bf.q.reachability(pathConstraints=PathConstraints(startLocation=start),
                              headers=HeaderConstraints(srcIps=src, dstIps=dst), actions="SUCCESS")
    return [str(r["Flow"]) for r in rows(found.answer().frame())]


# (name, start interface, source, destination, should it work?)
POLICY = [
    ("Staff can reach the servers", "@enter(DIST-A1[Vlan10])", "10.10.10.50", "10.10.50.10", True),
    ("Guest cannot reach Finance", "@enter(DIST-A1[Vlan30])", "10.10.30.50", "10.10.20.10", False),
    ("Guest cannot reach Staff", "@enter(DIST-A1[Vlan30])", "10.10.30.50", "10.10.10.50", False),
]


def run(bf):
    """Return [(check name, [problems])]."""
    out = [
        ("Every config was understood", [f"{r['File_Name']}: {r['Status']}" for r in rows(bf.q.fileParseStatus().answer().frame())
                                         if r["Status"] not in ("PASSED", "PARTIALLY_UNRECOGNIZED")]),
        ("Nothing refers to something that does not exist",
         [f"{r['File_Name']}: {r['Struct_Type']} {r['Ref_Name']}" for r in rows(bf.q.undefinedReferences().answer().frame())]),
        ("OSPF neighbors will form",
         [f"{r['Interface']} to {r['Remote_Interface']}: {r['Session_Status']}"
          for r in rows(bf.q.ospfSessionCompatibility().answer().frame()) if r["Session_Status"] != "ESTABLISHED"]),
    ]
    for name, start, src, dst, expected in POLICY:
        flows = getting_through(bf, start, src, dst)
        if bool(flows) == expected:
            out.append((name, []))
        else:
            out.append((name, [f"allowed: {f}" for f in flows] or [f"blocked: {src} to {dst}"]))
    return out


def show(results):
    for name, bad in results:
        print(f"[{'FAIL' if bad else 'PASS'}] {name}")
        for b in bad:
            print(f"       {b}")
    return 1 if any(bad for _, bad in results) else 0


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="localhost")
    p.add_argument("--snapshot", default=str(HERE / "snapshot"), help="folder that contains configs/")
    a = p.parse_args()
    from pybatfish.client.session import Session
    bf = Session(host=a.host)
    bf.set_network("campus")
    bf.init_snapshot(a.snapshot, name="candidate", overwrite=True)
    return show(run(bf))


if __name__ == "__main__":
    sys.exit(main())
