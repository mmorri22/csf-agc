# average_flight.agc - average.agc, corrected.
# Test it with:  agc test test_average.py average_flight.agc
#
# TS skips the next word when A has overflowed, and leaves
# +1 or -1 in A, so the lost half of full scale can be put back.
SRREG	=	21

AVERAGE	AD	L
	TS	SRREG		# overflow: skips one word, A = +1 or -1
	CAF	AVGZERO		# no overflow: A = 0
	INDEX	A
	CAF	AVGFIX
	AD	SRREG
	RETURN
AVGZERO	OCT	0
	DEC	-8192
AVGFIX	DEC	0
	DEC	8192
