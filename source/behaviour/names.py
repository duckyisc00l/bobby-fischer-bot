# proper names for everyone in the game records, in the order of games2.json
import re,json
from people import load
FIX={'Kortschnoj, Viktor':'Viktor Korchnoi','Tal, Mihail':'Mikhail Tal','Smyslov, Vassily':'Vasily Smyslov','Smyslov, Vassily V':'Vasily Smyslov','Huebner, Robert':'Robert Hübner','Kalme, G.':'Charles Kalme','Geller, Efim P':'Efim Geller','NN':'NN','Greenblatt Programm':"Greenblatt's computer",
 'Cardoso, Radolfo Tan':'Rodolfo Tan Cardoso','Reshevsky, Samuel Herman':'Samuel Reshevsky','Evans, Larry Melvyn':'Larry Evans','Bisguier, Arthur Bernard':'Arthur Bisguier','Lehmann, Heinz Dr':'Heinz Lehmann',"O'Kelly de Galway, Alberic":"Albéric O'Kelly",'De Souza Mendes, Joao':'João de Souza Mendes','Von Oettingen, S.':'S. von Oettingen','Johannsson, Ingi Randver':'Ingi Jóhannsson',
 'Sillars,K/Manter,L':'Sillars and Manter','Mott Smith, KO.':'K. O. Mott-Smith','Smith, Kenneth R':'Ken Smith','Neikirkh, Oleg':'Oleg Neikirch','Najdorf, Miguel':'Miguel Najdorf','Olafsson, Fridrik':'Fridrik Olafsson','Botvinnik, Mikhail':'Mikhail Botvinnik','Larsen, Bent':'Bent Larsen'}
KEEP={'Donner, Jan Hein','Agdamus, Jose Luis'}
FIX.update({'Flores Alvarez, Rodrigo':'Rodrigo Flores','Jauregui Andrade, Carlos':'Carlos Jauregui','Cuellar Gacharna, Miguel':'Miguel Cuellar','Jimenez Zerquera, Eleazar':'Eleazar Jimenez','Perez Perez, Francisco Jose':'Francisco Perez','Pomar Salamanca, Arturo':'Arturo Pomar','Maciel German, Eugenio':'Eugenio German','Carrean Balinas, Rosendo':'Rosendo Balinas','Gadia, Okicio':'Olicio Gadia','De Greiff, Boris':'Boris de Greiff'})
def show(n):
    n=n.strip()
    if n in FIX:return FIX[n]
    if ',' not in n:return n
    l,f=[x.strip() for x in n.split(',',1)];f=re.sub(r'\d+','',f).strip();f=re.sub(r'\bDr\.?$','',f).strip()
    p=f.split();q=[x for x in p if len(x.strip('.'))>2 or len(p)==1]          # middle initials go, unless there is nothing else
    if not q:q=p[:1]
    g=' '.join(q) if n in KEEP else q[0]
    if re.fullmatch(r'[A-Z]{1,3}\.?',g):g=' '.join(c+'.' for c in g.strip('.'))
    return (g+' '+l).strip()
if __name__=='__main__':
    P=load();G=[x.split('|') for x in json.load(open('games2.json'))];key=lambda y,r,s:(y,str(r),s)
    # games2.json leaves two of the 827 out, the order is the same
    out=[];j=0
    for g in G:
        while not (P[j]['opp'].split(',')[0].strip()==g[0] and P[j]['year']==g[1] and str(P[j]['res'])==g[2] and P[j]['side']==g[3]):print('left out:',P[j]['opp'],P[j]['year'],P[j]['mv'][:30]);j+=1
        out.append(show(P[j]['opp']));j+=1
    print(len(out),'of',len(G),'| rest',len(P)-j);json.dump(out,open('names.json','w'),ensure_ascii=False)
    U=sorted(set(out),key=lambda x:x.split()[-1]);print(len(U));print('; '.join(U))
