# AVERAGE - combine two readings of the same sensor.
#   In:   A and L, two single-precision words
#   Out:  A = (A + L) / 2, rounded toward zero
#   Call: TC AVERAGE
#
# This is one subroutine, not a whole program, so "agc run" cannot run it.
# Test it with:  agc test test_average.py

SRREG	=	21		# shift-right register: writing it shifts one place

AVERAGE	AD	L
	TS	SRREG
	CA	SRREG
	RETURN
