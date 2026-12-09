import glob,re,sys
# 1) global theme-pill/title Russian -> Chuvash
glob_rep=[("Повседневная жизнь","Кунлӑх пурнӑҫ"),("Дом и город","Çурт тата хула"),
          ("Семья и люди","Çемье тата çынсем"),("Язык и речь","Чĕлхе тата сăмах"),
          ("Принадлежность","Парăнну"),("принадлежность","парăнну"),
          ("Прилагательное","Паллă ячĕ")]
n=0
for f in glob.glob("manuals/cv/grammar/**/*.html", recursive=True):
    t=open(f,encoding="utf-8").read(); o=t
    for a,b in glob_rep: t=t.replace(a,b)
    if t!=o: open(f,"w",encoding="utf-8").write(t); n+=1
print("global files:",n)

def edit(p,pairs):
    t=open(p,encoding="utf-8").read()
    for o,nw in pairs:
        if o not in t: print(f"  MISS {p.split('/')[-1]}: {o[:55]}"); sys.exit(1)
        t=t.replace(o,nw)
    open(p,"w",encoding="utf-8").write(t); print("  fixed",p.split('manuals/')[1])

edit("manuals/cv/grammar/a1/topics/suklokh-kalapashsem.html",[
 (">не студент<",">студент мар<"),(">не писал / не пришел<",">çырмарăм / килмерĕм<"),(">не читаю<",">вуламастăп<"),
 ("Тĕрĕс хурав: не читаю.","Тĕрĕс хурав: вуламастăп."),("Тĕрĕс хурав: не писал / не пришел.","Тĕрĕс хурав: çырмарăм / килмерĕм."),
])
edit("manuals/cv/grammar/a1/topics/kataratu-mestoimenisem.html",[
 (">та деревня<",">те ял<"),(">эта книга<",">ку кĕнеке<"),(">именно этот дом<",">тĕп çак çурт<"),
 ("Тĕрĕс хурав: именно этот дом.","Тĕрĕс хурав: тĕп çак çурт."),("Тĕрĕс хурав: эта книга.","Тĕрĕс хурав: ку кĕнеке."),
])
edit("manuals/cv/grammar/a1/topics/hisep-yachsem-tata-padezh.html",[
 (">в два часа, в 2026 году<",">икĕ сехетре, 2026 çулта<"),(">five books<",">пиллĕк кĕнеке<"),(">первый урок, второй дом<",">пĕрремĕш урок, иккĕмĕш çурт<"),
 ("Тĕрĕс хурав: первый урок, второй дом.","Тĕрĕс хурав: пĕрремĕш урок, иккĕмĕш çурт."),("Тĕрĕс хурав: five books.","Тĕрĕс хурав: пиллĕк кĕнеке."),
])
edit("manuals/cv/grammar/a1/topics/pur-suk.html",[
 (">У меня нет времени.<",">Манăн вăхăт çук.<"),(">На столе есть книга.<",">Стол çинче кĕнеке пур.<"),
 ("Тĕрĕс хурав: У меня нет времени..","Тĕрĕс хурав: Манăн вăхăт çук."),("Тĕрĕс хурав: На столе есть книга..","Тĕрĕс хурав: Стол çинче кĕнеке пур."),
])
edit("manuals/cv/grammar/a1/topics/tanlashtaru-darazhe.html",[
 ("Превосходная: чи + прилагательное.","Чи çӳллĕ дарăж: чи + паллă ячĕ."),
])
edit("manuals/cv/grammar/a2/topics/pashor-affixsen-vachary.html",[
 ("Какой падеж выражает аффикс «-ра»?","Хăш падеж «-ра» аффикса пĕлтерет?"),
 ("Аффикс -ра выражает местный падеж (урын).","«-ра» аффикс вырăн падежне (урын) пĕлтерет."),
 ("Аффиксы идут цепочкой: корень + принадлежность + падеж.","Аффикссем çыхăнчăкпа пыраççĕ: тымар + парăнну + падеж."),
])
edit("manuals/cv/grammar/a1/topics/ytu-kalapashsem.html",[
 ("Вопрос — с вопросительным словом или интонацией.","Ыйту — ыйту сăмахĕпе е интонаципе."),
])
edit("manuals/cv/grammar/a1/topics/soyuzsem.html",[
 ('<div class="qtext">«Анчах» мӗн пӗлтерет?</div><div class="qopts"><button class="qopt">и</button><button class="qopt">или</button><button class="qopt">но</button></div>',
  '<div class="qtext">«Анчах» мӗнле союз?</div><div class="qopts"><button class="qopt">çыхăнтару</button><button class="qopt">уйăру</button><button class="qopt">хирĕçлев</button></div>'),
 ('<div class="qtext">«Е» мӗн пӗлтерет?</div><div class="qopts"><button class="qopt">и</button><button class="qopt">или</button><button class="qopt">но</button></div>',
  '<div class="qtext">«Е» мӗнле союз?</div><div class="qopts"><button class="qopt">çыхăнтару</button><button class="qopt">уйăру</button><button class="qopt">хирĕçлев</button></div>'),
])
print("DONE")
