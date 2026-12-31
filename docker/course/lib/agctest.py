"""agctest - Test Like You Fly tools for Apollo Guidance Computer programs.

Runs your program on yaAGC (the same simulator the DSKY uses), without a
window, and gives a Python test two ways in:

  AGC(program)              start a program, press DSKY keys, read the display
  run_vectors(sub, cases)   call one of your subroutines with many inputs

plus one's complement helpers and a constrained random generator.
"""
import os, random, re, socket, subprocess, sys, tempfile, time

BIN = "/opt/agc/bin"
MAXPOS = 0o37777                       # +16383, the largest single-precision value

# ------------------------------------------------------------------ numbers
def to_word(n):
    """Python integer -> 15-bit one's complement word (+0 for zero)."""
    if not -MAXPOS <= n <= MAXPOS:
        raise ValueError(f"{n} does not fit in an AGC word")
    return n if n >= 0 else 0o77777 ^ -n

def to_int(w):
    """15-bit one's complement word -> Python integer (+0 and -0 both give 0)."""
    return w if w <= MAXPOS else -(0o77777 ^ w)

# --------------------------------------------------------------- assembling
class AssemblyError(Exception):
    pass

class TestStopped(Exception):
    pass

def _show(kind, err, trace):
    """Problems with the AGC program get a plain message, not a Python traceback."""
    if issubclass(kind, (AssemblyError, TestStopped)):
        print(f"{err}\nNO-GO", file=sys.stderr)
    else:
        sys.__excepthook__(kind, err, trace)
sys.excepthook = _show

def _must_exist(path):
    if not os.path.isfile(path):
        raise TestStopped(f"No such file: {path}")

def assemble(path):
    _must_exist(path)
    d, b = os.path.split(os.path.abspath(path))
    r = subprocess.run([f"{BIN}/yaYUL", b], cwd=d, capture_output=True, text=True, errors="replace")
    if r.returncode or "Fatal Error" in r.stdout + r.stderr:
        msg = [l for l in (r.stdout + r.stderr).splitlines() if "Fatal Error" in l]
        raise AssemblyError(f"{b} did not assemble\n" + "\n".join(sorted(set(msg))[:10]))
    return os.path.join(d, b + ".bin")

# ------------------------------------------------------------ the simulator
SEG = {0: " ", 21: "0", 3: "1", 25: "2", 27: "3", 15: "4", 30: "5", 28: "6", 19: "7", 29: "8", 31: "9"}
KEYS = {**{str(i): i for i in range(1, 10)}, "0": 0o20, "V": 0o21, "RSET": 0o22, "KEYREL": 0o31,
        "+": 0o32, "-": 0o33, "E": 0o34, "C": 0o36, "N": 0o37}
# relay word -> (left digit, right digit, sign) as positions on the display
PAIRS = {11: ("P1", "P2", None), 10: ("V1", "V2", None), 9: ("N1", "N2", None),
         8: (None, "R11", None), 7: ("R12", "R13", "R1+"), 6: ("R14", "R15", "R1-"),
         5: ("R21", "R22", "R2+"), 4: ("R23", "R24", "R2-"), 3: ("R25", "R31", None),
         2: ("R32", "R33", "R3+"), 1: ("R34", "R35", "R3-")}

def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); return s.getsockname()[1]

class AGC:
    """with AGC("prog.agc") as agc: agc.press("V", "3", "5", "E"); agc.wait(1); agc.r1"""
    def __init__(self, program, alarms=True):
        core = assemble(program) if program.endswith(".agc") else os.path.abspath(program)
        self.digits, self.raw, self.outputs = {}, {}, []
        self.lamps = 0
        self._buf = b""
        self.port = _free_port()
        self._dir = tempfile.TemporaryDirectory()
        self.proc = subprocess.Popen(
            [f"{BIN}/yaAGC", f"--core={core}", f"--port={self.port}", "--no-resume", "--nodebug",
             "--show-alarms" if alarms else "--inhibit-alarms"],
            cwd=self._dir.name, stdout=open(os.path.join(self._dir.name, "log"), "w"), stderr=subprocess.STDOUT,
            env={**os.environ, "CSF_WAIT": "1", "CSF_RELAYLOG": os.path.join(self._dir.name, "relays")})
        for _ in range(100):
            try:
                self.sock = socket.create_connection(("127.0.0.1", self.port), 1); break
            except OSError:
                time.sleep(0.02)
        else:
            raise RuntimeError("yaAGC did not start")
        self.sock.settimeout(0.002)
        self.t0 = time.monotonic()

    def __enter__(self): return self
    def __exit__(self, *a): self.close()

    def close(self):
        self.sock.close(); self.proc.kill(); self.proc.wait(); self._dir.cleanup()

    def send(self, channel, value):
        self.sock.sendall(bytes([channel >> 3, 0x40 | (channel << 3) & 0x38 | value >> 12 & 7,
                                 0x80 | value >> 6 & 0x3F, 0xC0 | value & 0x3F]))

    def press(self, *keys, gap=0.1):
        for k in keys:
            self.send(0o15, KEYS[k]); self.wait(gap)

    def poll(self):
        try:
            data = self.sock.recv(65536)
        except (socket.timeout, TimeoutError):
            return False
        now = time.monotonic() - self.t0
        self._buf += data
        while len(self._buf) >= 4:
            p = self._buf[:4]
            if [b >> 6 for b in p] != [0, 1, 2, 3]:
                self._buf = self._buf[1:]; continue
            self._buf = self._buf[4:]
            ch = (p[0] & 0x3F) << 3 | p[1] >> 3 & 7
            val = (p[1] & 7) << 12 | (p[2] & 0x3F) << 6 | p[3] & 0x3F
            self._output(now, ch, val)
        return bool(data)

    def _output(self, now, ch, val):
        self.outputs.append((now, ch, val))
        if ch == 0o163: self.lamps = val
        if ch == 0o10:
            row = val >> 11
            self.raw[row] = val
            if row in PAIRS:
                left, right, sign = PAIRS[row]
                if left: self.digits[left] = SEG.get(val >> 5 & 31, "?")
                self.digits[right] = SEG.get(val & 31, "?")
                if sign: self.digits[sign] = bool(val & 0o2000)

    def wait(self, seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end: self.poll()

    def wait_until(self, condition, timeout=3.0):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            self.poll()
            if condition(): return True
        return False

    def _get(self, *names): return "".join(self.digits.get(n, " ") for n in names)
    def _reg(self, r):
        s = "+" if self.digits.get(f"R{r}+") else "-" if self.digits.get(f"R{r}-") else " "
        return s + self._get(*[f"R{r}{i}" for i in range(1, 6)])
    r1 = property(lambda s: s._reg(1)); r2 = property(lambda s: s._reg(2)); r3 = property(lambda s: s._reg(3))
    prog = property(lambda s: s._get("P1", "P2")); verb = property(lambda s: s._get("V1", "V2"))
    noun = property(lambda s: s._get("N1", "N2"))

    @property
    def alarms(self):
        """Hardware alarms the simulator reported (Night Watchman and others)."""
        with open(os.path.join(self._dir.name, "log"), errors="replace") as f:
            return [l.strip() for l in f if "Alarm" in l]

    def relay_violations(self, hold=0.020):
        """Display words written less than `hold` seconds after the one before.

        The real DSKY latches relays, and Luminary holds each word for 20 ms.
        yaDSKY2 updates instantly, so a program can look right in the simulator
        and lose digits on the hardware. Times come from the AGC's own cycle
        count (11.72 microseconds each), so this check is exact.
        """
        try:
            with open(os.path.join(self._dir.name, "relays")) as f:
                log = [(int(c) * 1.171875e-5, int(v, 8)) for c, v in (l.split() for l in f if l.count(" ") == 1)]
        except FileNotFoundError:
            return []
        return [(oct(a[1]), oct(b[1]), b[0] - a[0]) for a, b in zip(log, log[1:]) if b[0] - a[0] < hold]

# --------------------------------------------------- testing one subroutine
_HARNESS = """\
TBTMP	=	1370
TBTMPL	=	1371
TBINDX	=	1372
TBWDOG	=	67
	SETLOC	4000
	TCF	TBSTART
	NOOP
	NOOP
	NOOP
{vectors}
TBCNT	DEC	{last}
TBSTART	CAF	TBCNT
	TS	TBINDX
TBLOOP	CA	TBWDOG
	CA	TBINDX
	DOUBLE
	EXTEND
	INDEX	A
	DCA	TBDATA
	TC	{sub}
	DXCH	TBTMP
	CA	TBTMP
	EXTEND
	WRITE	{cha}
	CA	TBTMPL
	EXTEND
	WRITE	{chl}
	CCS	TBINDX
	TCF	TBNEXT
TBHALT	CA	TBWDOG
	TCF	TBHALT
TBNEXT	TS	TBINDX
	TCF	TBLOOP
$SUBJECT.agc
TBDATA	EQUALS
{data}
"""
_CHA, _CHL = 0o160, 0o161              # output channels no Apollo hardware used
_BATCH = 400

def run_vectors(program, sub, cases):
    """Call subroutine `sub` from file `program` once per (a, l) pair of words.

    Returns a list of (a, l) words. Your file holds only the subroutine and its
    data: no SETLOC, and no interrupt table. A, L and Q are defined for you if you
    do not define them.
    """
    src = os.path.abspath(program); out = []
    _must_exist(src)
    for i in range(0, len(cases), _BATCH):
        out += _run_batch(src, sub, cases[i:i + _BATCH])
    return out

def _run_batch(src, sub, cases):
    with tempfile.TemporaryDirectory() as d:
        with open(src) as f: body = f.read()
        with open(os.path.join(d, "SUBJECT.agc"), "w") as f: f.write(body)
        have = set(re.findall(r"^(\w+)[ \t]+(?:=|EQUALS)[ \t]", body, re.M))
        text = "".join(f"{n}\t=\t{v}\n" for n, v in (("A", 0), ("L", 1), ("Q", 2)) if n not in have) + _HARNESS
        for k, v in dict(vectors="\n".join("\tRESUME\n\tNOOP\n\tNOOP\n\tNOOP" for _ in range(10)), last=len(cases) - 1, sub=sub,
                         cha=f"{_CHA:04o}", chl=f"{_CHL:04o}",
                         data="\n".join(f"\tOCT\t{a:05o}\n\tOCT\t{l:05o}" for a, l in cases)).items():
            text = text.replace("{%s}" % k, str(v))
        with open(os.path.join(d, "TB.agc"), "w") as f: f.write(text)
        try:
            core = assemble(os.path.join(d, "TB.agc"))
        except AssemblyError as e:                  # name the student's file, not our copy
            name = os.path.basename(src)
            raise AssemblyError(str(e).replace("TB.agc", name).replace("SUBJECT.agc", name)) from None
        with AGC(core, alarms=False) as agc:
            def got(ch): return [v for _, c, v in agc.outputs if c == ch]
            if not agc.wait_until(lambda: len(got(_CHL)) >= len(cases), 5 + len(cases) / 50):
                raise TestStopped(f"{sub} returned {len(got(_CHL))} of {len(cases)} results. "
                                   "Does it loop forever, or lose its return address (Q)?")
            return list(zip(got(_CHA), got(_CHL)))[:len(cases)][::-1]

# ------------------------------------------------------- constrained random
CORNERS = [0o00000, 0o77777, 0o00001, 0o77776, 0o37777, 0o40000, 0o20000, 0o57777]   # +0 -0 +1 -1 max min

def random_word(rng, low=-MAXPOS, high=MAXPOS, corners=0.2):
    """A word inside [low, high]. One in five is a corner case that fits."""
    if rng.random() < corners:
        ok = [w for w in CORNERS if low <= to_int(w) <= high]
        if ok: return rng.choice(ok)
    return to_word(rng.randint(low, high))

def new_seed():
    """Use CSF_SEED if it is set, so any failing run can be flown again exactly."""
    return int(os.environ.get("CSF_SEED") or random.SystemRandom().randrange(10**6))
