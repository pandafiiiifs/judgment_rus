"""Translate visible inspection point labels; leave test placeholders untouched."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {
"Garbage Dump":"свалка", "Entrance to Taihei Boulevard":"вход на бульвар тайхэй",
"Entrance to Tenkaichi Street":"вход на улицу тэнкаити", "Businessman":"бизнесмен",
"Face":"лицо", "Glass":"стекло", "Drone":"дрон", "Kaito":"кайто",
"Lovey-dovey Couple":"влюблённая пара", "Security Camera":"камера наблюдения",
"Shintani's Face":"лицо синтани", "Bloodless Area on Floor":"участок пола без крови",
"Shintani's Chest":"грудь синтани", "Smartphone":"смартфон", "Bed":"кровать",
"Entrance":"вход", "Sealed Window":"заклеенное окно", "Shrine":"святилище",
"Shono":"сёно", "Researcher":"исследователь", "Air Duct":"вентиляционный канал",
"Outdoor Unit":"наружный блок", "Kyushu No. 1 Star Sign":"вывеска «звезда кюсю № 1»",
"Commercial Trash Can":"мусорный контейнер", "Pocket Tissues":"карманные салфетки",
"Ayumu-kun":"аюму-кун", "Sashimi":"сашими", "Carp":"карп", "Bowl":"миска",
"White Powder":"белый порошок", "Yellow Wristwatch":"жёлтые наручные часы",
"Kaneda's Sandals":"сандалии канэды", "Kaneda's White Pants":"белые брюки канэды",
"Kaneda's Bag":"сумка канэды", "Trash Can":"мусорный бак",
"Kumakura's Bag":"сумка кумакуры", "Kumakura's White Pants":"белые брюки кумакуры",
"Nishimura's White Pants":"белые брюки нисимуры", "Nishimura's Bag":"сумка нисимуры",
"Fridge":"холодильник", "Jeweled Necklace":"ожерелье с камнями",
"Clothes":"одежда", "Finger":"палец", "Hair":"волосы", "Zhuang Shi":"чжуан ши",
"Detective?":"детектив?", "Man Concerned About Time":"мужчина, следящий за временем",
"Picture-taking Man":"фотографирующий мужчина", "Smoker":"курильщик",
"Man on the Phone":"мужчина с телефоном", "Bored Guy":"скучающий парень",
"Pervert?":"извращенец?", "Deguchi":"дэгути", "Signboard Light":"подсветка вывески",
"Recyclables ":"вторсырьё", "Kaneda's Heel":"пятка канэды",
"Ono Michio's Bag":"сумка оно митио", "Full-Body Costume":"ростовой костюм",
"Knife":"нож", "Pouch":"мешочек", "Door in the Back":"дверь в глубине",
"Charles Receptionist":"администратор «шарля»",
"Security Camera that Recorded the Incident":"камера, записавшая происшествие",
"Woman with Mole under Eye":"женщина с родинкой под глазом",
"Light Switch":"выключатель", "Blueprints":"чертежи", "Notes":"записки",
"Safe":"сейф", "Sticky Note":"стикер", "Necklace":"ожерелье",
"Receipt":"чек", "Cash Register":"касса", "Cigarette Buds":"окурки",
"Restroom Door":"дверь туалета", "KJ Art 1st Floor":"кей-джей арт, 1-й этаж",
"KJ Art 2nd Floor":"кей-джей арт, 2-й этаж", "KJ Art 3rd Floor":"кей-джей арт, 3-й этаж",
"KJ Art 4th Floor":"кей-джей арт, 4-й этаж", "KJ Art 5th Floor":"кей-джей арт, 5-й этаж",
"Murase":"мурасэ", "Murase's Whereabouts":"местонахождение мурасэ",
"Exquisite Screw":"изящный винт", "Dagger":"кинжал", "Bat":"бита",
"Steel Knuckles":"стальные кастеты", "Terasawa's Face":"лицо тэрасавы",
"Terasawa's Chest":"грудь тэрасавы", "Terasawa's Posterior":"ягодицы тэрасавы",
"Shintani's Attorney Badge":"значок адвоката синтани",
"Daisuke's Sandals":"сандалии дайсукэ", "Kumakura's Boots":"ботинки кумакуры",
"Nishimura's Boots":"ботинки нисимуры", "Sink":"раковина",
"Milk Carton":"пакет молока", "Saori's Desk":"стол саори",
"Yagami's Nameplate":"табличка ягами", "Researchers":"исследователи",
"Neck Injury":"травма шеи", "Key":"ключ", "Police Baton":"полицейская дубинка",
"Wristwatch":"наручные часы", "Gold Keycard":"золотая ключ-карта",
"Outlet":"розетка", "Coffee Maker":"кофеварка", "Potted Plant":"растение в горшке",
"Coffee Cup":"чашка кофе", "Ashtray":"пепельница", "Cup with Water":"стакан воды",
"Detective":"детектив", "Stray Cat":"бродячая кошка",
"Office Worker Rubbing Shoulders":"сотрудник, разминающий плечи",
"Nyan Nyan Café Employee":"работник кафе «нян-нян»",
"Smoking Office Lady":"курящая сотрудница", "Jacket Button":"пуговица на пиджаке",
"Red Bag":"красная сумка", "Earrings":"серьги", "Bust":"грудь", "Bangs":"чёлка",
"Amane's Chest":"грудь аманэ", "Amane's Hips":"бёдра аманэ",
"Beer Case":"ящик пива", "Hiyama?":"хияма?", "Woman with Glasses":"женщина в очках",
"Blonde Woman":"блондинка", "Deguchi?":"дэгути?", "Meguro?":"мэгуро?",
"Suspicious Little Man":"подозрительный невысокий мужчина",
"Filthy Bum":"грязный бродяга", "Suspicious Man":"подозрительный мужчина",
"Suspect?":"подозреваемый?", "Ishimatsu":"исимацу",
"Man in Gray Suit":"мужчина в сером костюме",
"Man in Black Gloves":"мужчина в чёрных перчатках",
"Tsukino":"цукино", "Yosuke":"ёсукэ", "Right Hand":"правая рука",
"Daisuke":"дайсукэ", "Security Camera in Front of Elevator":"камера перед лифтом",
"Security Camera for Hyper Win Game":"камера у «хайпер вин гейм»",
"Security Camera for Bar Ozakeyo":"камера у бара «одзакэё»",
"Kido":"кидо", "Receptionist":"администратор",
"Sticky Note 02":"стикер 02", "Sticky Note 03":"стикер 03",
"Matsugane Family Member":"член семьи мацуганэ", "Closet":"шкаф",
"Chair":"стул", "Table":"стол", "Sofa":"диван",
}


def main():
    out=[]
    seen=set()
    with open(os.path.join(ROOT,"catalog","strings.tsv"),encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f,delimiter="\t"):
            if row["file"] != "en/verification_survey_3d.bin" or row["en"] not in NAMES:
                continue
            seen.add(row["en"])
            out.append({"category":"непереведённое","file":row["file"],"id":row["id"],
                        "en":row["en"],"current_raw":row["ru_raw"],
                        "proposed_ru":qa.esc(NAMES[row["en"]]),"explanation":"точка осмотра"})
    assert seen==set(NAMES),set(NAMES)-seen
    with open(os.path.join(ROOT,"edits","survey01.tsv"),"w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,delimiter="\t",fieldnames=list(out[0]));w.writeheader();w.writerows(out)
    print(len(out),'inspection labels')


if __name__=="__main__":main()
