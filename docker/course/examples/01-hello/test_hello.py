# Run with:  agc test test_hello.py
import sys
from agctest import AGC
program = sys.argv[1] if len(sys.argv) > 1 else "hello.agc"
bad = 0
def check(name, ok, detail=""):
    global bad; bad += not ok
    print(("PASS  " if ok else "FAIL  ") + name + (f"   {detail}" if not ok else ""))

with AGC(program) as agc:
    agc.wait(3)
    check("R1 shows 22692", agc.r1.strip() == "22692", f"R1 shows '{agc.r1}'")
    check("Runs 3 seconds with no hardware alarm", not agc.alarms, "; ".join(agc.alarms[:2]))
    v = agc.relay_violations()
    check("Leaves the DSKY relays time to latch", not v,
          f"{len(v)} display words came right after another. The real DSKY needs about 20 ms each.")
print("GO" if not bad else "NO-GO"); sys.exit(bool(bad))
