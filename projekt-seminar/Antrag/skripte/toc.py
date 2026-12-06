import docx,sys,json,subprocess,re
d=docx.Document(sys.argv[1]); pdf=sys.argv[2]
n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',pdf],capture_output=True,text=True).stdout).group(1))
pages=[re.sub(r'\s+','',subprocess.run(['pdftotext','-f',str(i),'-l',str(i),pdf,'-'],capture_output=True,text=True).stdout) for i in range(1,n+1)]
H=[(p.text.strip(),int(p.style.name[-1])-1) for p in d.paragraphs if p.style.name.startswith('Heading') and p.text.strip()]
tocp=[i for i,pg in enumerate(pages) if pg.startswith('Inhaltsverzeichnis')][0]
out=[];cur=1
for t,l in H:
    if t not in ("Adressen und Ansprechpartner der Verbundpartner","Arbeitseinteilung") and cur<=tocp: cur=tocp+1
    key=re.sub(r'\s+','',t)[:35]
    for i in range(cur,n):
        if key in pages[i]: cur=i; out.append([t,l,i+1]); break
    else: out.append([t,l,'?'])
json.dump(out,open(sys.argv[3],'w'),ensure_ascii=False,indent=0)
for x in out: print(x)
