BB(6) holdout #2 cycle runs. Pure Python 3 (stdlib only), CPU-bound, single-threaded, a few GB RAM.
Run from this folder:
  python cycreal.py 30    > cycreal.txt   2>&1   # top-level cycles of the real run from blank
  python cycmargin.py 30  > cycmargin.txt 2>&1   # same, plus margin of every depth-1 fuel stretch
Both run until done or killed; output is flushed line by line. Each cycle gets slower (minutes -> hours).
