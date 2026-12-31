"""Adds two test hooks to yaAGC. Neither does anything unless its environment
variable is set, so the DSKY and the Virtual AGC simulator behave as before.
  CSF_WAIT=1        do not start the clock until a test has connected
  CSF_RELAYLOG=f    log each display (channel 10) word with its exact AGC cycle
"""
import sys
def sub(path, old, new):
    t = open(path, errors="surrogateescape").read()
    assert t.count(old) == 1, (path, old, t.count(old))
    open(path, "w", errors="surrogateescape").write(t.replace(old, new))
d = sys.argv[1]
sub(f"{d}/agc_simulator.c", "\t/* Initialize realtime and cycle counters */\n",
"""\tif (getenv ("CSF_WAIT"))
	{
		setvbuf (stdout, NULL, _IOLBF, 0);	/* so tests see alarms at once */
		while (Clients[0].Socket <= 0)
		{
			ChannelRoutine (&Simulator.State);
			usleep (2000);
		}
	}

	/* Initialize realtime and cycle counters */
""")
sub(f"{d}/SocketAPI.c", "  // Most output channels are simply transmitted to clients representing\n",
"""  if (Channel == 010)
    {
      static FILE *RelayLog = NULL;
      static int Checked = 0;
      if (!Checked)
	{
	  Checked = 1;
	  if (getenv ("CSF_RELAYLOG"))
	    RelayLog = fopen (getenv ("CSF_RELAYLOG"), "w");
	}
      if (RelayLog)
	{
	  fprintf (RelayLog, "%llu %05o\\n", (unsigned long long) State->CycleCounter, Value);
	  fflush (RelayLog);
	}
    }
  // Most output channels are simply transmitted to clients representing
""")
