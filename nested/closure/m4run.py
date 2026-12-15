# run a check script with macro4.step everywhere, and with the raw-TM fallback DISABLED
import sys, runpy, full, macro, macro4
full.step=macro4.step; macro.step=macro4.step
def nofb(*a,**k): raise RuntimeError('raw TM fallback called')
full.tm_to_C=nofb
sys.argv=sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
