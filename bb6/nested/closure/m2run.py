# run a check script with macro2.step (macro rules + proved (H)/(H1)) in place of macro.step everywhere
import sys, runpy, full, macro, macro2
full.step=macro2.step; macro.step=macro2.step
sys.argv=sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
