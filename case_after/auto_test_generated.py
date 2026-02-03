import os
import importlib.util
import sys

spec = importlib.util.spec_from_file_location('pt', 'case_after/src/prettytable/prettytable.py')
pt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pt)

p = pt.PrettyTable(['A','B'])
p.add_row([1,2])
# ensure methods no longer accept options param
failed = []
try:
    p._format_row([1,2], {'dummy':1})
    failed.append('_format_row still accepts options')
except TypeError:
    pass
try:
    p._format_rows([[1,2]], {'dummy':1})
    failed.append('_format_rows still accepts options')
except TypeError:
    pass
# check call sites
try:
    s = p.get_string()
    h = p.get_html_string()
    c = p.get_csv_string()
except Exception as e:
    failed.append('call sites error: '+str(e))

os.makedirs('logs', exist_ok=True)
with open('logs/test_run.log','w') as f:
    if failed:
        f.write('FAIL\n'+"\n".join(failed))
        print('FAIL')
    else:
        f.write('PASS')
        print('PASS')