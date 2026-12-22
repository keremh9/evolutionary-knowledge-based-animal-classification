"""Execute the notebook in a single in-process IPython shell (no sockets).
The output is captured as notebook output; all cells run in order."""
from pathlib import Path
import os, sys
os.environ['MPLBACKEND']='Agg'
import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output
from IPython.core.pylabtools import select_figure_formats
import matplotlib.pyplot as plt

p=Path(sys.argv[1]).resolve()
os.chdir(p.parent)
nb=nbformat.read(p,as_version=4)
nbformat.validate(nb)
shell=InteractiveShell.instance()
select_figure_formats(shell, {'png'}, dpi=100)
shell.user_ns['display']=__import__('IPython.display',fromlist=['display']).display
count=0
for i,cell in enumerate(nb.cells):
    if cell.cell_type != 'code':
        continue
    count+=1
    print(f"RUN cell {i} #{count}",flush=True)
    with capture_output() as captured:
        result=shell.run_cell(cell.source, store_history=True, silent=False)
    outputs=[]
    for name in ('stdout','stderr'):
        stream=getattr(captured,name)
        if stream:
            outputs.append(nbformat.v4.new_output('stream',name=name,text=stream))
    for item in captured.outputs:
        outputs.append(nbformat.v4.new_output('display_data',data=item.data,metadata=item.metadata or {}))
    if result.error_before_exec or result.error_in_exec:
        cell.outputs=outputs
        cell.execution_count=count
        nbformat.write(nb,p)
        print(captured.stdout,captured.stderr)
        raise RuntimeError(f"Cell {i} failed: {result.error_before_exec or result.error_in_exec}")
    cell.outputs=outputs
    cell.execution_count=count
nbformat.validate(nb)
nbformat.write(nb,p)
print(f'EXECUTED {count} code cells with zero errors',flush=True)
