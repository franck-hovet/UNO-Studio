import sys, json, os
sys.argv=['x']
import V34_main as V
from PySide6.QtWidgets import QApplication
app=QApplication(sys.argv)
w=V.Main()
scs=json.load(open('scenarios.json',encoding='utf-8'))
out=[]
for si,sc in enumerate(scs):
    data={'version':'12','project':'t','thumbnail':None,'nodes':sc['nodes'],'connections':sc['connections'],'custom':[],'repeat_groups':sc['repeat_groups']}
    try:
        w.restore(data)
        w.generate()
        code=w.code.toPlainText()
        pos={}
        for idx,n in enumerate(w.canvas.nodes()):
            pass
        # mapping id -> index via position
        byxy={(d['x'],d['y']):i for i,d in enumerate(sc['nodes'])}
        for n in w.canvas.nodes():
            i=byxy[(int(n.x()),int(n.y()))]
            code=code.replace(str(id(n)),'U%d'%i)
        out.append({'ok':True,'code':code})
    except Exception as e:
        import traceback
        out.append({'ok':False,'err':repr(e)[:200]})
json.dump(out,open('py_out.json','w',encoding='utf-8'),ensure_ascii=False)
print('done',len(out), sum(1 for o in out if not o['ok']),'erreurs Python')
