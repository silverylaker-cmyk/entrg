"""질환마다 작은 그림(96x96). 같은 바탕 조각을 돌려 써서 한 벌로 보이게 합니다."""
from pathlib import Path
OUT=Path(__file__).resolve().parent.parent / "assets" / "stops"
SK,SD,SH,HAIR="#eebfa3","#dda88b","#c4826a","#22312f"
MU,RED,AIR,PUS,CREAM="#e58a78","#d2453f","#bfe0f2","#ecce66","#fbeadb"
B1,B2,B3="#cfe2ee","#d5e9dd","#ead9ee"
def svg(name,body,bg):
    (OUT/f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" width="96" height="96"><rect width="96" height="96" fill="{bg}"/>{body}</svg>\n',encoding="utf-8")
def P(d,f="none",s="none",w=0,x=""):
    return f'<path d="{d}" fill="{f}"'+(f' stroke="{s}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"' if w else "")+f'{x}/>'
def C(x,y,r,f,s="",w=0): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}"'+(f' stroke="{s}" stroke-width="{w}"' if w else "")+'/>'
def E(x,y,a,b,f,x2=""): return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{f}"{x2}/>'

# ── 귀: 귓구멍에서 고막, 가운데귀까지의 단면 ──
def canal(wall=SD,cav=CREAM,drum="M53 30 L47 58",dc="#f7f3ea",dw=3.4,narrow=False,extra="",cavx=""):
    t=P("M0 0H96V96H0Z",SK)
    t+=P("M55 26C66 20 82 24 84 38C85 48 80 56 74 60C82 68 90 76 98 82V92C86 84 74 74 66 63C58 62 52 62 50 58Z",cav)+cavx
    t+=P("M58 32L66 35L70 44L78 46","none","#b9876c",3.2)
    c="M-2 28C16 30 34 28 54 30L47 59C32 58 14 60 -2 62Z"
    t+=P(c,"#fff6ee")
    if narrow: t+=P("M-2 26C12 27 34 25 54 28L53 34C46 37 42 42 34 41C24 40 20 34 10 36C5 37 2 36 -2 36Z",wall)+P("M-2 64C14 62 32 61 47 61L48 55C42 53 38 48 29 49C20 50 16 55 8 53C4 52 1 53 -2 54Z",wall)
    t+=extra+P(drum,"none",dc,dw)
    return t
svg("otitis-externa",canal(wall=RED,narrow=True,dc="#cdb9a6"),B1)
svg("acute-otitis-media",canal(cav="#e9a08c",drum="M53 30C42 36 40 50 47 58",dc=RED,dw=4,cavx=P("M50 44C62 41 72 44 83 43C82 52 78 57 74 60C72 62 68 63 66 63C58 62 52 62 50 58Z",PUS)),B1)
svg("otitis-media-effusion",canal(drum="M53 30C59 38 56 50 47 58",dc="#cdb9a6",cavx=P("M50 46C62 45 72 46 83 45C82 52 78 57 74 60C72 62 68 63 66 63C58 62 52 62 50 58Z","#e3b45c")+C(66,53,2.2,"#f6e2b4")+C(73,51,1.6,"#f6e2b4")),B1)
svg("chronic-otitis-media",canal(drum="M53 30L51 38",dc="#cdb9a6",extra=P("M48.6 50L47 58","none","#cdb9a6",3.4)+P("M50 57C42 54 36 57 28 59C20 61 14 60 10 60.5C20 57 30 51 40 50C45 49.5 49 51 50 57Z",PUS)),B1)

EAR=P("M35 24C40 12 62 10 70 24C78 40 70 54 64 66C60 76 54 86 45 84C35 82 36 72 36 62C36 50 31 36 35 24Z",SK)+P("M41 30C46 20 60 20 63 30C66 42 60 50 55 58","none",SD,4.5)+P("M46 42C52 36 58 42 54 50C50 56 44 54 44 62","none",SH,4.5)
svg("sudden-hearing-loss",f'<g transform="translate(12 0)">{EAR}</g>'+"".join(P(d,"none","#7d97a6",4) for d in ("M36 38C30 44 30 54 36 60","M26 32C16 42 16 56 26 66","M15 26C2 40 2 58 15 72"))+P("M8 78L42 20","none",B1,9)+P("M8 78L42 20","none",RED,4.5),B1)

# 속귀: 반고리관 셋 + 달팽이관
def laby(c="#8fb7cd",w=6.5,coch="#8fb7cd"):
    t=P("M44 48C30 44 22 30 30 20C40 10 54 22 50 44","none",c,w)
    t+=P("M50 46C44 28 56 12 66 16C78 22 70 40 54 48","none",c,w)
    t+=P("M46 52C30 46 14 50 14 60C16 70 36 66 48 56","none",c,w)
    t+=E(52,53,10,9,c)
    t+=P("M58 56C70 50 86 56 86 68C86 80 70 84 64 76C60 70 66 62 73 65C79 68 76 74 72 73","none",coch,w)
    return t
svg("bppv",laby()+"".join(C(x,y,2.5,"#d18a2f") for x,y in ((19,64),(25,66.5),(31,66),(23,60.5),(28,61.5))),B1)
svg("vestibular-neuritis",laby()+P("M54 60C54 72 46 78 40 98","none","#f2cf9a",9)+P("M54 60C54 72 46 78 40 98","none",RED,4.5)+P("M44 82L40 98M52 74L50 88","none",RED,2.6),B1)
svg("menieres-disease",laby("#5b8fb0",12,"#5b8fb0")+laby("#a9dbf3",6.5,"#a9dbf3"),B1)

# ── 코 ──
FRONT=P("M14 98V34C14 8 82 8 82 34V98Z",SK)
def nose(ex=""):
    return FRONT+P("M39 26C40 40 34 50 28 58C23 66 29 74 37 72C42 78 54 78 59 72C67 74 73 66 68 58C62 50 56 40 57 26Z",SD)+E(38,69,5.4,3.6,"#8a4f3f",' transform="rotate(-14 38 69)"')+E(58,69,5.4,3.6,"#8a4f3f",' transform="rotate(14 58 69)"')+ex
svg("nosebleed",P("M0 0H96V96H0Z",SK)+'<g transform="translate(-14.4 -24) scale(1.3)">'+nose(P("M54 70H61.5C62 78 62.5 84 60 92C59 95.5 55.5 95.5 55 92C54 84 54 78 54 70Z",RED)).replace(FRONT,"")+"</g>",B2)

# 콧속을 앞에서 본 단면
def coronal(turb=1.0,inner="",sin=SD):
    t=P("M0 0H96V96H0Z",SK)+C(16,24,11,"#f8e2d3")+C(80,24,11,"#f8e2d3")
    t+=P("M4 44H20C23 54 22 66 16 74C8 72 3 60 4 44Z",sin)+P("M92 44H76C73 54 74 66 80 74C88 72 93 60 92 44Z",sin)
    t+=P("M42 12C44 9 52 9 54 12C56 26 62 36 68 48C73 60 76 72 72 82C70 87 66 88 62 88H34C30 88 26 87 24 82C20 72 23 60 28 48C34 36 40 26 42 12Z",AIR,MU,3)
    m=""
    for sx in (1,-1):
        k=turb
        g=P("M-21 -14C-14 -14 -9 -8 -10 0C-11 5 -16 4 -18 -2Z",MU)
        g+=P(f"M-24 8C{-14} 6 {-9+4*k-4} 12 {-8+5*(k-1)} 20C{-8+5*(k-1)} {27+4*(k-1)} {-17} {29+5*(k-1)} -20 {22+3*(k-1)}C-21 17 -24 18 -26 20Z",MU)
        m+=f'<g transform="translate(48 50) scale({sx} 1)">{g}</g>'
    return t+m+P("M48 12V87","none",MU,6)+P("M48 13V86","none",CREAM,2.6)+inner
svg("turbinate-hypertrophy",coronal(2.0),B2)
pol=lambda pts:"".join(E(x,y,a,b,"#d9dfe6",' stroke="#9fb0bf" stroke-width="1.6"') for x,y,a,b in pts)
svg("nasal-polyps",coronal(1.0,pol([(38,42,4.5,6.5),(41,53,5,7),(35,55,4.5,6),(58,42,4.5,6.5),(55,52,4.6,7),(61,55,4.5,6)])),B2)

# 옆얼굴(왼쪽을 봄)
PROF="M98 -2H40C32 6 30 14 29 24C28 30 18 40 13 47C11 51 14 54 21 54C23 56 20 59 19 62C18 65 22 66 22 68C20 70 20 73 23 75C22 82 26 87 36 87C46 88 50 90 52 98H98Z"
def flower(x,y): return "".join(C(x+dx,y+dy,5,"#f2a7b8") for dx,dy in ((0,-6),(5.7,-1.9),(3.5,4.9),(-3.5,4.9),(-5.7,-1.9)))+C(x,y,3.6,PUS)
svg("smell-loss",f'<g transform="translate(16 -8)">{P(PROF,SK)}{P("M18 53.5C21 50 25 50 27 52","none","#8a4f3f",3)}</g>'+P("M12 78V96","none","#6fa287",3.4)+flower(12,70)+"".join(P(d,"none","#8fae9e",3,' stroke-dasharray="1 6.5"') for d in ("M13 58C8 50 18 46 13 38","M23 62C19 55 28 52 25 46"))+P("M4 38L30 62","none",B2,8)+P("M4 38L30 62","none",RED,4),B2)

def face(ex): 
    return P("M18 30C14 4 82 4 78 30Z",HAIR)+E(16.5,50,5,8,SD)+E(79.5,50,5,8,SD)+P("M18 28C30 20 66 20 78 28C80 60 72 98 48 98C24 98 16 60 18 28Z",SK)+P("M26 40C30 43 36 43 40 40M56 40C60 43 66 43 70 40","none",HAIR,2.6)+P("M44 66C46 69 50 69 52 66","none",SH,2.6)+ex
mx=lambda f,s:P("M22 51H39C41 58 40 68 34 72C27 72 22 62 22 51Z",f,s,2)+P("M74 51H57C55 58 56 68 62 72C69 72 74 62 74 51Z",f,s,2)
fl=P("M23.4 60C28 58.5 34 61.5 40.2 60C39.6 66 37.5 70 34 72C28.5 72 24.5 67 23.4 60Z",PUS)+P("M72.6 60C68 58.5 62 61.5 55.8 60C56.4 66 58.5 70 62 72C67.5 72 71.5 67 72.6 60Z",PUS)
svg("acute-sinusitis",face(mx("#f0a493",RED)+fl+P("M40 82C44 79 52 79 56 82","none",SH,2.6)),B2)


def tooth(x,y,c="#fff"):  # 위쪽이 뿌리, 아래쪽이 씹는 면
    return P(f"M{x} {y}C{x} {y-9} {x+1} {y-20} {x+4} {y-22}C{x+7} {y-20} {x+7} {y-10} {x+10} {y-10}C{x+13} {y-10} {x+13} {y-20} {x+16} {y-22}C{x+19} {y-20} {x+20} {y-9} {x+20} {y}C{x+21} {y+8} {x+19} {y+15} {x+15} {y+14}C{x+12} {y+12} {x+8} {y+12} {x+5} {y+14}C{x+1} {y+15} {x-1} {y+8} {x} {y}Z",c,"#c3ab97",1.8)
svg("odontogenic-sinusitis",P("M0 0H96V96H0Z",SK)+P("M14 12H82C88 30 82 50 72 54C62 57 56 54 48 53C38 52 28 58 20 52C10 44 10 26 14 12Z",CREAM,SD,3)+P("M11.6 34C28 30 44 38 60 34C70 32 78 33 84.6 34C83 44 78 52 72 54C62 57 56 54 48 53C38 52 28 58 20 52C15 48 12.5 42 11.6 34Z",PUS)+P("M0 68C20 64 76 64 96 68V80C76 76 20 76 0 80Z",MU)+tooth(8,74)+tooth(38,74,"#f4d9c2")+tooth(68,74)+C(48,78,4.5,"#6b4a3a")+C(42,51,4.5,RED)+C(54,51,4.5,RED),B2)

# 옆에서 본 길: 코 뒤에서 목으로
def side(path=True):
    t=f'<g transform="translate(4 0)">'+P(PROF,SK)
    t+=P("M24 50C32 40 46 38 58 42C68 46 69 56 68 66V98H58V70C57 62 54 58 46 56C38 55 30 56 24 53Z",AIR)+P("M26 69C32 63 44 62 50 67C54 71 54 80 52 85C44 84 36 82 30 77Z",MU)+P("M28 58.5C38 58 48 59 54 64","none","#c98a6d",3.4)
    return t+"</g>"
svg("postnasal-drip",side()+P("M42 46C54 43 67 48 68.5 60V80","none","#7fb77a",5)+P("M68.5 78C65 85 64.5 88 68.5 90C72.5 88 72 85 68.5 78Z","#7fb77a"),B2)

# ── 목 ──
def mouth(tons,spots="",th="#c9574f",ton="#e0867a",a=8,b=11):
    t=P("M0 0H96V96H0Z",SK)+P("M48 8C74 8 86 26 86 48C86 74 70 90 48 90C26 90 10 74 10 48C10 26 22 8 48 8Z","#c96a60")
    t+=P("M48 15C70 15 80 30 80 48C80 70 66 84 48 84C30 84 16 70 16 48C16 30 26 15 48 15Z","#8e2f33")
    t+=P("M26 18H70C67 26 58 27 48 27C38 27 29 26 26 18Z","#fff")
    t+=P("M20 46C22 30 36 30 44 32C46 34 45 42 48 45C51 42 50 34 52 32C60 30 74 30 76 46C74 40 66 38 61 44C59 52 59 58 60 64H36C37 58 37 52 35 44C30 38 22 40 20 46Z",th)
    t+=E(35-0.2*a,55,a,b,ton)+E(61+0.2*a,55,a,b,ton)
    return t+spots+P("M24 76C26 64 38 62 48 65C58 62 70 64 72 76C66 82 58 84 48 84C38 84 30 82 24 76Z","#e79a92")+P("M48 68V80","none","#c96a60",2)
svg("tonsil-stones",mouth(1,"".join(C(x,y,r,"#f7ecc0","#c9b878",.8) for x,y,r in ((33,50,2.4),(36,57,2),(31,59,1.8),(62,51,2.2),(65,58,2.4))),ton="#dd8a7d"),B3)
svg("tonsillitis",mouth(1,"".join(E(x,y,r,r*.75,"#fbf3dc") for x,y,r in ((31,48,2.6),(36,55,3),(30,60,2.4),(65,48,2.6),(60,55,3),(66,61,2.4))),th="#d8504a",ton=RED,a=11,b=13.5),B3)


# 누워 자는 옆얼굴: 얼굴은 위, 머리는 오른쪽
def sleeper(ex="",inner=""):
    t=P("M44 98C44 84 54 78 66 77C82 75 98 80 100 98Z","#fff")
    g=P("M110 -4H50C34 0 30 9 30 20L62 22L70 46L110 60Z",HAIR)
    g+=P("M110 130V44C96 28 80 18 62 15C44 10 33 14 30 24C28 30 18 40 13 47C11 51 14 54 21 54C23 56 20 59 19 62C18 65 22 66 22 68C20 70 20 73 23 75C22 82 26 87 36 87C46 88 50 92 50 130Z",SK)
    g+=P("M32 31C36 34 36 39 33 42","none",HAIR,3.2)+inner
    return t+f'<g transform="translate(92 13) scale(.84) rotate(90)">{g}</g>'+ex
EARL=P("M72 48C80 44 88 50 84 60C81 67 76 66 75 60","none",SD,4.4)
waves="".join(P(d,"none","#7a6fa0",3.4) for d in ("M30 25C32 21 38 21 40 25","M25 18C29 11 41 11 45 18","M20 11C26 1 44 1 50 11"))
svg("snoring",sleeper(waves,EARL),B3)
AW=P("M24 50C32 40 46 38 58 42C68 46 69 56 68 66V130H58V70C57 62 54 58 46 56C38 55 30 56 24 53Z",AIR)+P("M26 69C32 63 44 62 52 67C62 70 66 78 64 88C52 86 36 82 30 77Z",MU)+P("M28 58.5C38 58 48 59 56 66","none","#c98a6d",3.4)+P("M57 68L70 80M70 68L57 80","none",RED,5)
svg("sleep-apnea",sleeper("",AW),B3)
kid=P("M0 98V60C10 40 86 40 96 60V98Z","#fff")+E(48,52,37,35,HAIR)+E(12.5,56,5,7,SD)+E(83.5,56,5,7,SD)+P("M15 48C24 34 40 40 50 30C58 40 74 36 81 48C84 74 68 88 48 88C28 88 12 74 15 48Z",SK)
kid+=P("M26 58C30 62 36 62 40 58M56 58C60 62 66 62 70 58","none",HAIR,2.8)+P("M46 64C47 66 49 66 50 64","none",SH,2.4)+E(48,75,5.5,4.6,"#8e2f33")+E(27,68,5,3.4,"#eda08c")+E(69,68,5,3.4,"#eda08c")+P("M84 6A10 10 0 1 0 92 20A12 12 0 0 1 84 6Z",PUS)
svg("pediatric-sleep-apnea",kid,B3)

# 목과 가슴 앞모습
def neck(ex): return P("M28 -2C28 4 32 10 34 14V40C34 50 22 54 -2 60V98H98V60C74 54 62 50 62 40V14C64 10 68 4 68 -2Z",SK)+P("M34 12C40 20 56 20 62 12","none",SD,3)+P("M40 60C34 58 26 60 18 63M56 60C62 58 70 60 78 63","none",SD,3)+ex
svg("laryngopharyngeal-reflux",neck(P("M50 26V68","none",CREAM,10)+P("M50 66C52 74 62 70 70 74C82 80 76 98 60 98H40C46 92 44 80 45 72Z",MU)+P("M50 84C62 82 70 86 74 86C73 94 68 98 60 98H41C45 94 45 90 45 86Z","#e3a03c")+P("M50 80V32M43 39L50 31L57 39","none","#d9822b",4.4)),B3)
svg("globus",neck(C(48,38,11,"#e9a898")+'<circle cx="48" cy="38" r="18" fill="none" stroke="#c9574f" stroke-width="3" stroke-dasharray="1 7.08" stroke-linecap="round"/>'+P("M41 40C43 34 47 34 48 38C49 42 53 42 55 36","none","#c9574f",3)),B3)
# 후두 내시경으로 본 성대
cord=lambda k:f'<g transform="translate(48 0) scale({k} 1)">'+P("M-1 24C-5 44 -13 62 -17 76C-24 76 -28 70 -27 62C-24 46 -14 32 -4 22Z","#fbf3ea","#d9b7a4",1.4)+P("M-6.2 42C-2.6 42.5 -2.2 48 -8.4 49.5Z","#f3d3c4","#c9826d",1.2)+"</g>"
svg("vocal-nodules",P("M0 0H96V96H0Z","#d9786b")+P("M48 10C68 12 84 36 82 62C80 82 64 90 48 88C32 90 16 82 14 62C12 36 28 12 48 10Z","#e9a394")+P("M48 24C54 44 62 62 66 78C56 84 40 84 30 78C34 62 42 44 48 24Z","#43181c")+cord(1)+cord(-1)+E(36,82,8,6,"#e58a78")+E(60,82,8,6,"#e58a78")+P("M26 16C36 6 60 6 70 16C62 22 34 22 26 16Z","#f0b9a8"),B3)
svg("neck-lump",P("M24 -2C24 6 28 12 32 16V44C32 54 20 58 -2 64V98H98V64C76 58 66 54 66 46C76 44 78 28 66 24V16C68 12 72 6 72 -2Z",SK)+P("M32 14C40 24 58 24 66 14","none",SD,3)+C(66,35,8.5,"#e79a92")+C(66,35,13.5,"none",RED,2.6)+P("M42 64C36 62 28 64 20 67M56 64C62 62 70 64 78 67","none",SD,3),B3)
