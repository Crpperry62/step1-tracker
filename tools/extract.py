import openpyxl,json,re,datetime,sys
wb=openpyxl.load_workbook(sys.argv[1])
out={}
def d(x): return x.strftime('%Y-%m-%d') if isinstance(x,datetime.datetime) else x
res={'micro':'Sketchy Micro','pharm':'Sketchy Pharm','pathoma':'Pathoma','bootcamp':'Bootcamp'}
out['res']={}
for k,t in res.items():
    ws=wb[t]; rows=[]
    for i,r in enumerate(ws.iter_rows(min_row=6,values_only=True),start=6):
        typ=r[7]
        if typ is None: continue
        if typ=='v':
            rows.append([i,'v',r[0],r[2],r[3],r[4],(r[5] or '').strip('"')])
        elif typ=='e':
            rows.append([i,'e',r[0],r[2] if isinstance(r[2],(int,float)) else None,r[3],r[4],(r[5] or '').strip('"')])
        else:
            rows.append([i,typ,r[0]])
    out['res'][k]={'name':t,'note':ws['A3'].value,'rows':rows}
ws=wb['First Aid']; fa=[]
for i,r in enumerate(ws.iter_rows(min_row=6,values_only=True),start=6):
    if r[7] is None: continue
    fa.append([i,r[7],(r[0] or '').strip(),r[4],r[5],(r[6] or '').strip('"')])
out['fa']={'note':ws['A3'].value,'rows':fa}
ws=wb['Daily Plan']; plan=[]
for i in range(5,129):
    r=[c.value for c in ws[i]]
    plan.append([d(r[0]),r[2],r[3],r[4],r[5],r[6],r[7],r[8],r[19] or 0])
out['plan']=plan; out['planNote']=ws['A2'].value
out['unscheduled']=ws['A131'].value
out['lists']={'subjects':[c.value for c in wb['Lists']['A'] if c.value],'modes':[c.value for c in wb['Lists']['B'] if c.value]}
ws=wb['Practice Tests']; out['tests']=[[r[0],r[1],r[2],r[3],d(r[4])] for r in ws.iter_rows(min_row=5,max_row=22,values_only=True)]
out['testsNote']=ws['A2'].value
ws=wb['Weak Areas']; weak=[]
kmap={v:k for k,v in res.items()}
for i in range(5,23):
    name=ws.cell(i,1).value; f=ws.cell(i,6).value; g=ws.cell(i,7).value
    rng=[]
    for s,a,b in re.findall(r"COUNTIFS\('([^']+)'!\$B\$(\d+):\$B\$(\d+),\"✓\"",f):
        rng.append([kmap[s],int(a),int(b)])
    fr=re.search(r"'First Aid'!\$H\$(\d+):\$H\$(\d+)",g)
    weak.append([name,rng,[int(fr.group(1)),int(fr.group(2))]])
out['weak']=weak
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False,separators=(',',':'))
