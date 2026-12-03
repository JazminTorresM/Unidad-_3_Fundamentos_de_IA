import re, pathlib, shutil, json
root=pathlib.Path.cwd()
src=pathlib.Path('/home/gina/Descargas/reference.bib').read_text()
# Parse balanced BibTeX values, preserving all LaTeX accents and grouping.
entries=[]
for m in re.finditer(r'(?m)^@(\w+)\s*\{([^,]+),',src):
    pos=m.end(); fields={}
    while True:
        n=re.match(r'\s*,?\s*(\w+)\s*=\s*',src[pos:])
        if not n: break
        key=n[1].lower(); pos+=n.end(); start=pos
        if src[pos]=='{':
            depth=1; pos+=1; start=pos
            while depth:
                if src[pos]=='{' and src[pos-1]!='\\': depth+=1
                if src[pos]=='}' and src[pos-1]!='\\': depth-=1
                pos+=1
            value=src[start:pos-1]
        elif src[pos]=='"':
            pos+=1; start=pos
            while src[pos]!='"' or src[pos-1]=='\\': pos+=1
            value=src[start:pos]; pos+=1
        else:
            while src[pos] not in ',\n}': pos+=1
            value=src[start:pos].strip()
        fields[key]=value
    entries.append((m[1],m[2],fields))
assert len(entries)==len(re.findall(r'(?m)^@',src))
assert all(f.get('doi') or f.get('url') for _,_,f in entries)
shutil.copyfile('/home/gina/Descargas/reference.bib',root/'docs/Referencias_Investigacion.bib')
head=r'''% Compilar desde la raíz: pdflatex -output-directory=output/pdf docs/Referencias_Investigacion.tex
% Bibliografía completa de Referencias_Investigacion.bib; no requiere biber.
\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage[spanish]{babel}
\usepackage[margin=2.4cm]{geometry}
\usepackage{xcolor}
\usepackage{microtype}
\usepackage{url}
\usepackage{hyperref}
\hypersetup{colorlinks=true,urlcolor=blue!55!black,linkcolor=blue!55!black,pdftitle={Referencias de la investigación: Metaheurísticas FHCP}}
\urlstyle{same}
\makeatletter
\g@addto@macro\UrlBreaks{\do\a\do\b\do\c\do\d\do\e\do\f\do\g\do\h\do\i\do\j\do\k\do\l\do\m\do\n\do\o\do\p\do\q\do\r\do\s\do\t\do\u\do\v\do\w\do\x\do\y\do\z\do\0\do\1\do\2\do\3\do\4\do\5\do\6\do\7\do\8\do\9}
\makeatother
\setlength{\parindent}{0pt}
\setlength{\emergencystretch}{3em}
\newcommand{\referencia}[1]{\par\addvspace{0.8\baselineskip}\noindent\hangindent=1.1cm\hangafter=1 #1\par\nopagebreak}
\begin{document}
\begin{center}
{\LARGE\bfseries Referencias de la investigación}\par\medskip
{\large Algoritmos heurísticos y metaheurísticas\\para el ciclo hamiltoniano (FHCP)}
\end{center}
\medskip
Bibliografía completa de las fuentes proporcionadas, organizada por área de investigación. Cada referencia incluye un enlace directo mediante DOI o URL. Las obras marcadas como segunda mano conservan esa indicación del archivo original.
\par\medskip
'''
areas={'area1':'Área 1. Ciclos hamiltonianos, complejidad y conjuntos de prueba','area2':'Área 2. Representación del espacio de búsqueda y metaheurísticas','area4':'Área 4. Métricas de desempeño y evaluación experimental','area5':'Área 5. FHCP Challenge: estándares, formatos y benchmarking'}
out=[head,fr'\textbf{{Total: {len(entries)} referencias.}}'+'\n']
num=0
for area,title in areas.items():
    out.append('\\section*{'+title+'}\n')
    for typ,key,f in entries:
        if area not in f.get('keywords','').split(',')[0]: continue
        num+=1
        author=f.get('author',f.get('editor','Autor no indicado')).replace(' and ','; ')
        text=author+' ('+f.get('year',f.get('date','s. f.'))+'). '+r'\textit{'+f['title']+'}.'
        details=[]
        for name in ['journaltitle','booktitle','edition','series','volume','number','pages','publisher','institution','organization','titleaddon','note']:
            if name in f:
                v=f[name]
                if name=='volume': v='vol. '+v
                if name=='number': v='núm. '+v
                if name=='pages': v='pp. '+v
                if name=='edition': v=v+'. ed.'
                details.append(v)
        if details: text+=' '+', '.join(details)+'.'
        if 'segundamano' in f.get('keywords',''): text+=r' \textbf{[Referencia de segunda mano.]}'
        out.append('\\referencia{\\textbf{['+str(num)+']} '+text+'}\n')
        urls=[]
        if f.get('doi'): urls.append('https://doi.org/'+f['doi'])
        if f.get('url') and f['url'] not in urls: urls.append(f['url'])
        for u in urls: out.append(' {\\small\\url{'+u+'}}\\par\n')
out.append('\\end{document}\n')
assert num==len(entries)
(root/'docs/Referencias_Investigacion.tex').write_text(''.join(out))
(root/'tmp/pdfs/referencias/entries.json').write_text(json.dumps(entries,ensure_ascii=False))
print('Referencias incluidas:',num)
