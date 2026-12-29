"""Script of the film. Every fact comes from the study sheet. Run to write project.json."""
import json, pathlib
S=[]
def scene(id,title): S.append(dict(id=id,title=title,lines=[]))
def L(t,v,s=None,card=None,pause=.45,sfx=None):
    S[-1]["lines"].append({k:x for k,x in dict(say=t,sub=s,visual=v if isinstance(v,list) else [v],card=card,pause=pause,sfx=sfx).items() if x is not None})
def year(y,sub): return dict(kind="year",text=y,sub=sub)
def name(n,sub): return dict(kind="name",text=n,sub=sub)
def quote(q): return dict(kind="quote",text=q,sub="اقتباس من الوثيقة")
def lst(h,*i): return dict(kind="list",text=h,items=list(i))

scene("open","المقدمة")
L("ثلاثون عامًا، وثلاثُ وثائق.",["jerusalem_old","jaffa_old"],pause=.9,sfx="boom")
L("رسالةٌ، ثم صكّ، ثم قرار.",["letter","mandate_doc","un_vote"],pause=1.0)
L("هذه قصةُ الطريق من وعد بلفور إلى قرار التقسيم.","jerusalem_old",card=dict(kind="title",text="من وعد بلفور إلى قرار التقسيم",sub="قصة فلسطين 1917 - 1947"),pause=2.2,sfx="boom")
L("سنتتبّع الأحداث واحدًا بعد الآخر، ثم نتعرّف إلى التبريرات التي قُدِّمت لقيام دولة إسرائيل، وإلى التعابير التي تدلّ على ديمقراطية الدولة.",["jaffa_old","village"],pause=.7)
L("ركّز في ثلاثة أشياء: السنوات، والأسماء، والمصطلحات.","village",card=lst("ركّز في","السنوات","الأسماء","المصطلحات"),pause=1.6)

scene("balfour","وعد بلفور")
L("البداية في سنة ألفٍ وتسعمئةٍ وسبعَ عشرة.","london",s="البداية في سنة 1917.",card=year("1917","وعد بلفور"),pause=1.4,sfx="boom")
L("في بريطانيا، يشغلُ منصبَ وزير الخارجية رجلٌ اسمُه بلفور.",["london","balfour"],card=name("بلفور","وزير الخارجية البريطاني"),pause=.7)
L("يكتب بلفور رسالة، ويرسلها إلى اللورد اليهودي روتشيلد.",["balfour","rothschild"],card=name("رسالة من بلفور","إلى اللورد روتشيلد"),pause=.8,sfx="paper")
L("في الرسالة، يُعلن بلفور قرارَ حكومة بريطانيا: العملُ من أجل إقامة وطنٍ قوميٍّ للشعب اليهودي في أرض فلسطين.","letter",card=dict(kind="term",text="وطن قومي للشعب اليهودي",sub="في أرض فلسطين"),pause=1.0)
L("هذه الرسالة هي التي نعرفها اليوم باسم: وعد بلفور.","letter",pause=.9)
L("احفظها هكذا. مَن أرسل؟ وزيرُ الخارجية البريطاني بلفور. إلى مَن؟ إلى اللورد روتشيلد. وماذا أعلن؟ العملَ على إقامة وطنٍ قوميٍّ للشعب اليهودي في أرض فلسطين.",["balfour","rothschild","letter"],card=lst("وعد بلفور 1917","المُرسِل: بلفور","المُستلِم: اللورد روتشيلد","المضمون: وطن قومي"),pause=1.0)
L("كان ذلك قرارَ حكومةٍ واحدة. لكنّ القصة لم تتوقف عند الرسالة.","london",pause=1.8)

scene("mandate","صك الانتداب")
L("بعد خمس سنوات، في سنة ألفٍ وتسعمئةٍ واثنتين وعشرين، انتقل الوعد إلى الساحة الدولية.","league",s="بعد خمس سنوات، في سنة 1922، انتقل الوعد إلى الساحة الدولية.",card=year("1922","صك الانتداب"),pause=1.3,sfx="boom")
L("عصبةُ الأمم تمنح بريطانيا تفويضًا على فلسطين، في وثيقةٍ اسمُها: صكُّ الانتداب.",["league","mandate_doc"],card=dict(kind="term",text="صك الانتداب",sub="تفويض لبريطانيا من عصبة الأمم"),pause=.8,sfx="paper")
L("والهدف: إقامةُ وطنٍ قوميٍّ للشعب اليهودي في أرض فلسطين. أي أنّ صكَّ الانتداب جاء تطبيقًا لوعد بلفور.",["british_troops","samuel"],card=dict(kind="term",text="تطبيق وعد بلفور",sub="من رسالة إلى تفويض دولي"),pause=.8)
L("وبحسب المادة، شمل التفويضُ جانبَي نهر الأردن.",["jordan_river","mandate_map"],card=dict(kind="term",text="على جانبَي نهر الأردن",sub="نطاق التفويض"),pause=.9)
L("لكنّ في الصكّ بندًا آخر لا يجوز أن تنساه.","british_police",pause=.6)
L("فقد أكّد ضرورةَ المحافظة على الحقوق المدنية والدينية لجميع الشعوب التي تُقيم في أرض فلسطين.",["village","market","jerusalem_street"],card=dict(kind="term",text="الحقوق المدنية والدينية",sub="لجميع الشعوب المقيمة في فلسطين"),pause=1.0)
L("إذن، في صكّ الانتداب فكرتان: وطنٌ قوميٌّ للشعب اليهودي، ومحافظةٌ على حقوق جميع السكان.",["mandate_doc","market"],card=lst("صك الانتداب 1922","تفويض من عصبة الأمم لبريطانيا","وطن قومي للشعب اليهودي","حفظ الحقوق المدنية والدينية للجميع"),pause=1.8)

scene("partition","قرار التقسيم 181")
L("ثم نصل إلى سنة ألفٍ وتسعمئةٍ وسبعٍ وأربعين.","un_building",s="ثم نصل إلى سنة 1947.",card=year("1947","قرار التقسيم 181"),pause=1.3,sfx="boom")
L("في التاسع والعشرين من تشرين الثاني، نوفمبر، تجتمع الجمعيةُ العامة للأمم المتحدة، وتُصدر القرارَ رقم مئةٍ وواحدٍ وثمانين.",["un_vote","un_building"],s="في 29 تشرين الثاني (نوفمبر)، تجتمع الجمعية العامة للأمم المتحدة، وتُصدر القرار رقم 181.",card=dict(kind="term",text="29.11.1947",sub="الجمعية العامة للأمم المتحدة"),pause=.9)
L("ينصّ القرار أوّلًا على إنهاء الانتداب البريطاني.","british_troops",card=dict(kind="term",text="إنهاء الانتداب البريطاني",sub="القرار 181"),pause=.8)
L("ويتحدث عن إقامة دولتين: دولةٍ عربية، ودولةٍ يهودية.","partition_map",card=lst("القرار 181","إنهاء الانتداب البريطاني","دولة عربية ودولة يهودية","القدس وبيت لحم: إشراف دولي"),pause=.8)
L("أما القدس وبيت لحم، فتكونان تحت الإشراف الدولي.",["jerusalem_old","bethlehem"],card=name("القدس وبيت لحم","تحت الإشراف الدولي"),pause=1.0)
L("كيف كان الردّ؟ القيادةُ اليهودية قَبِلت الخطة. والقيادةُ العربية رفضتها.",["un_vote","arab_leaders"],card=lst("الردّ على الخطة","القيادة اليهودية: قبلت","القيادة العربية: رفضت"),pause=1.0)
L("واندلعت مواجهاتٌ بين العرب واليهود، شكّلت البدايةَ لأحداث حرب عام ثمانيةٍ وأربعين.",["war48","jerusalem_street"],s="واندلعت مواجهات بين العرب واليهود، شكّلت البداية لأحداث حرب 48.",card=dict(kind="term",text="بداية أحداث حرب 48",sub="مواجهات بين العرب واليهود"),pause=2.0,sfx="boom")

scene("justify","تبريرات قيام دولة إسرائيل")
L("ننتقل الآن إلى سؤالٍ أساسي: ما التبريراتُ التي قُدّمت لقيام دولة إسرائيل؟","declaration",card=dict(kind="title",text="تبريرات قيام دولة إسرائيل",sub="تاريخي، طبيعي، دولي"),pause=1.2,sfx="boom")
L("هناك ثلاثة تبريرات: تاريخيّ، وطبيعيّ، ودوليّ.","declaration",pause=.9)
L("الأول: التبرير التاريخي. وهو مرتبطٌ بالأحداث التي حصلت في تاريخ الشعب اليهودي، والتي تُبيّن علاقةَ هذا الشعب بما تُسمّيه الوثيقة: أرضَ إسرائيل.",["western_wall","old_scroll"],card=dict(kind="term",text="1. التبرير التاريخي",sub="أحداث من تاريخ الشعب اليهودي"),pause=.7,sfx="whoosh")
L("وينصّ أيضًا على حنين الشعب اليهودي وشوقه، في الماضي والحاضر، إلى أرض الآباء والأجداد.",["western_wall","immigrants"],pause=.7)
L("وجاء في الوثيقة: نشأ الشعبُ اليهودي في أرض إسرائيل، وفيها اكتملت صورتُه الروحانية والدينية والسياسية.","old_scroll",card=quote("نشأ الشعب اليهودي في أرض إسرائيل، وفيها اكتملت صورته الروحانية والدينية والسياسية"),pause=1.2)
L("الثاني: التبرير الطبيعي. وهو مرتبطٌ بحقّ تقرير المصير. أي حقُّ الشعب اليهودي في إقامة دولته المستقلة، مثلَ باقي الشعوب.",["immigrants","telaviv_old"],card=dict(kind="term",text="2. التبرير الطبيعي",sub="حق تقرير المصير"),pause=.7,sfx="whoosh")
L("وجاء في الوثيقة: إنه من الحقّ الطبيعي أن يكون للشعب اليهودي دولة، أُسوةً بباقي الشعوب.","declaration",card=quote("إنه من الحق الطبيعي أن يكون للشعب اليهودي دولة أسوةً بباقي الشعوب"),pause=1.2)
L("الثالث: التبرير الدولي، أو القضائي. وهو الاعترافُ الدولي بحقّ الشعب اليهودي في إقامة دولة، من خلال قراراتٍ رسميةٍ لدولٍ وهيئاتٍ دولية.",["league","un_building"],card=dict(kind="term",text="3. التبرير الدولي (القضائي)",sub="قرارات رسمية لدول وهيئات دولية"),pause=.7,sfx="whoosh")
L("والأمثلة تعرفها الآن: وعدُ بلفور، وصكُّ الانتداب، وقرارُ الأمم المتحدة مئةٌ وواحدٌ وثمانون.",["letter","mandate_doc","un_vote"],s="والأمثلة تعرفها الآن: وعد بلفور، وصك الانتداب، وقرار الأمم المتحدة 181.",card=lst("أمثلة على التبرير الدولي","وعد بلفور","صك الانتداب","القرار 181"),pause=1.8)

scene("democracy","ديمقراطية الدولة")
L("وماذا عن طابع الدولة؟ في الوثيقة تعابيرُ تدلّ على ديمقراطية الدولة.","knesset_old",card=dict(kind="title",text="تعابير تدل على ديمقراطية الدولة",sub="احفظ اثنين منها"),pause=1.2,sfx="boom")
L("أولًا: ضمانُ المساواة في الحقوق الاجتماعية والسياسية لجميع المواطنين، دون تفرقةٍ في الدين أو العِرق أو الجنس.",["voting","market"],card=dict(kind="term",text="المساواة في الحقوق",sub="دون تفرقة في الدين والعرق والجنس"),pause=.6)
L("ومعها تأمينُ حرية الديانة والعبادة، والضمير، واللغة، والثقافة، والتعليم.",["school_old","jerusalem_street"],card=dict(kind="term",text="تأمين الحريات",sub="الديانة، الضمير، اللغة، الثقافة، التعليم"),pause=.8)
L("ثانيًا: دعوةُ العرب إلى المشاركة في بناء الدولة، على أساس المواطَنة والمساواة التامة.",["arab_voting","village"],card=dict(kind="term",text="دعوة العرب إلى المشاركة",sub="على أساس المواطنة والمساواة التامة"),pause=.8)
L("انتبه: هاتان الجملتان، الأولى والثانية، تُعبّران أيضًا عن التزام دولة إسرائيل تجاه العرب.","arab_voting",card=dict(kind="term",text="التزام الدولة تجاه العرب",sub="الجملتان الأولى والثانية"),pause=.9)
L("ثالثًا: المحافظةُ على الأماكن المقدسة لجميع الديانات.",["dome","sepulchre","western_wall"],card=dict(kind="term",text="حماية الأماكن المقدسة",sub="لجميع الديانات"),pause=.8)
L("رابعًا: تطويرُ البلاد لمصلحة جميع السكان.",["farming","telaviv_old"],card=dict(kind="term",text="تطوير البلاد",sub="لمصلحة جميع السكان"),pause=.8)
L("خامسًا: الإعلانُ عن إقامة مؤسساتٍ حكوميةٍ مؤقتة، وإجراءُ انتخاباتٍ ديمقراطية، ووضعُ دستور.",["knesset_old","voting"],card=dict(kind="term",text="مؤسسات حكومية مؤقتة",sub="انتخابات ديمقراطية ووضع دستور"),pause=1.8)

scene("recap","الملخص")
L("والآن، لنربط القصة كلَّها في دقيقةٍ واحدة.","jerusalem_old",card=dict(kind="title",text="الملخص",sub="ثلاث محطات في ثلاثين عامًا"),pause=1.0,sfx="boom")
L("ألفٌ وتسعمئةٍ وسبعَ عشرة. وعدُ بلفور: رسالةٌ من وزير الخارجية البريطاني إلى اللورد روتشيلد، تُعلن العمل على إقامة وطنٍ قومي.",["balfour","letter"],s="1917. وعد بلفور: رسالة من وزير الخارجية البريطاني إلى اللورد روتشيلد، تُعلن العمل على إقامة وطن قومي.",card=year("1917","وعد بلفور"),pause=.7,sfx="whoosh")
L("ألفٌ وتسعمئةٍ واثنتان وعشرون. صكُّ الانتداب: عصبةُ الأمم تفوّض بريطانيا بتطبيق الوعد، مع حفظ الحقوق المدنية والدينية للجميع.",["league","mandate_doc"],s="1922. صك الانتداب: عصبة الأمم تفوّض بريطانيا بتطبيق الوعد، مع حفظ الحقوق المدنية والدينية للجميع.",card=year("1922","صك الانتداب"),pause=.7,sfx="whoosh")
L("ألفٌ وتسعمئةٍ وسبعٌ وأربعون. القرارُ مئةٌ وواحدٌ وثمانون: إنهاءُ الانتداب، ودولتان عربيةٌ ويهودية، والقدسُ وبيت لحم تحت إشرافٍ دولي.",["un_vote","partition_map"],s="1947. القرار 181: إنهاء الانتداب، ودولتان عربية ويهودية، والقدس وبيت لحم تحت إشراف دولي.",card=year("1947","القرار 181"),pause=.9,sfx="whoosh")
L("رسالةٌ أعلنت، وصكٌّ فوّض، وقرارٌ قسّم.",["letter","mandate_doc","partition_map"],card=lst("الخط الزمني","1917: وعد بلفور","1922: صك الانتداب","1947: القرار 181"),pause=1.0)
L("احفظ هذا التسلسل، وستعرف القصة كلَّها. بالتوفيق في امتحان المدنيات.","jerusalem_old",pause=3.0)

VIS="""jerusalem_old jaffa_old
doc_letter2 doc_mandate un_vote
jerusalem_old
jaffa_old village
market
london
london balfour2
balfour doc_letter
doc_letter doc_letter2
doc_letter2
balfour3 balfour doc_letter
london
league_ext
league doc_mandate
british_troops british_guard
jordan_river map_mandate
british_police
village market jerusalem_street
doc_mandate market
un_building
un_vote doc_181
british_guard british_troops
map_partition
map_jerusalem
jerusalem_celebrates un_arab
war48
state48
state48
western_wall jerusalem_old
western_wall immigrants2
market
immigrants telaviv_old
state48
league un_palestine
doc_letter2 doc_mandate doc_181
meeting
queue jerusalem_street
school_old market
arab_men arab_town
arab_mayor
dome church western_wall
farming oranges building
meeting queue
jerusalem_old
balfour2 doc_letter
league doc_mandate
un_vote map_partition
doc_letter2 doc_mandate map_partition
jerusalem_old jaffa_old""".strip().split("\n")
AL=[l for x in S for l in x["lines"]]; assert len(AL)==len(VIS),(len(AL),len(VIS))
for l,v in zip(AL,VIS): l["visual"]=v.split()

json.dump(dict(title="من وعد بلفور إلى قرار التقسيم",voice="ar-SA-HamedNeural",rate="-6%",scenes=S),open(pathlib.Path(__file__).with_name("project.json"),"w"),ensure_ascii=False,indent=1)
w=sum(len(l["say"].split()) for s in S for l in s["lines"]); c=sum(len(l["say"]) for s in S for l in s["lines"])
print("lines",sum(len(s["lines"]) for s in S),"words",w,"chars",c,"visuals",sorted({v for s in S for l in s["lines"] for v in l["visual"]}))
