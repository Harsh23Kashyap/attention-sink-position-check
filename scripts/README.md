# scripts

- run_baseline.py: baseline on development books 0 and 1 (results/baseline).
- run_protocol.py, eval_book.py, analyze.py, mechanism.py: the sealed runner for 16 books under 6 policies. It stopped after 4 books (results/protocol) and refuses to run while that folder exists.
- run_amendment1.py, a1_eval_book.py, a1_analyze.py: the AMENDMENT-1 run, rows 6 to 9 under 3 policies plus the mechanism check on rows 2 to 9 (results/protocol-a1).
- drive.py: shared paths and the clean environment for child runs.

Every runner checks the seal and refuses to overwrite an existing results folder. The toolkit path at the top of run_protocol.py, run_amendment1.py and drive.py is absolute; change it on another machine.
