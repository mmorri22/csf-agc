# hello_flight.agc - hello.agc, corrected: no restarts, and it waits 20 ms
# after each relay word.
# Test it with:  agc test test_hello.py hello_flight.agc
# Shows 22692 in R1 on the DSKY.
# Bare metal: nothing else is in the computer, so this file does everything.

A	=	0		# registers have to be named before they are used
L	=	1
Q	=	2
NEWJOB	=	67		# read this often, or the Night Watchman restarts us
TIME3	=	26
ARUPT	=	10
LAMP163	=	0163
TIME1	=	25
T0	=	100

	SETLOC	4000		# power-up: every AGC program starts here

	TCF	START		# each entry in this table is exactly 4 words
	NOOP
	NOOP
	NOOP

	RESUME			# T6RUPT
	NOOP
	NOOP
	NOOP

	RESUME			# T5RUPT
	NOOP
	NOOP
	NOOP

	XCH	ARUPT		# T3RUPT: save A, then go to the handler
	TCF	T3RUPT
	NOOP
	NOOP

	RESUME			# T4RUPT
	NOOP
	NOOP
	NOOP

	RESUME			# KEYRUPT1 (a DSKY key was pressed)
	NOOP
	NOOP
	NOOP

	RESUME			# KEYRUPT2
	NOOP
	NOOP
	NOOP

	RESUME			# UPRUPT
	NOOP
	NOOP
	NOOP

	RESUME			# DOWNRUPT
	NOOP
	NOOP
	NOOP

	RESUME			# RADAR RUPT
	NOOP
	NOOP
	NOOP

	RESUME			# HAND CONTROLLER RUPT
	NOOP
	NOOP
	NOOP

# Every 100 ms: set the timer again and reset the Night Watchman.
T3RUPT	CAF	100MS
	TS	TIME3
	CAE	NEWJOB
	XCH	ARUPT
	RESUME

100MS	OCT	37766		# TIME3 overflows 10 counts (100 ms) from here

START	CAF	100MS
	TS	TIME3
	CAF	NOLAMPS
	EXTEND
	WRITE	LAMP163

# Channel 10 word:  RRRR S LLLLL DDDDD
#   RRRR  which pair of digits    LLLLL  left digit    DDDDD  right digit
# Digit codes: 0=21 1=3 2=25 3=27 4=15 5=30 6=28 7=19 8=29 9=31 (decimal)
	CAF	PAIR8		# row 8:  _ 2
	EXTEND
	WRITE	10
	TC	HOLD20
	CAF	PAIR7		# row 7:  2 6
	EXTEND
	WRITE	10
	TC	HOLD20
	CAF	PAIR6		# row 6:  9 2
	EXTEND
	WRITE	10
	TC	HOLD20

# A loop of transfers alone trips the TC Trap after about 5 ms, so do other work.
LOOP	CA	NEWJOB
	TCF	LOOP

# Wait for 3 ticks of TIME1 (10 ms each), so at least 20 ms.
HOLD20	CAF	TWO
	TS	T0
NEXTTIC	CA	TIME1
	TS	T0 +1
SAMETIC	CS	TIME1
	AD	T0 +1
	EXTEND
	BZF	SAMETIC
	CCS	T0
	TCF	+2
	RETURN
	TS	T0
	TCF	NEXTTIC
TWO	OCT	2

NOLAMPS	OCT	0
PAIR8	OCT	40031		# 1000 0 00000 11001
PAIR7	OCT	35474		# 0111 0 11001 11100
PAIR6	OCT	31771		# 0110 0 11111 11001
