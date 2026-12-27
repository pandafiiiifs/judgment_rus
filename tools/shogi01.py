"""Translate both shogi text tables while preserving paths to game data."""
import csv
import os
import re
import sys

sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import qa

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES={"en/minigame_shogi_menu.bin","en/minigame_shogi_shogi.bin"}
NAMES={
"Zenji Watanabe":"дзэндзи ватанабэ", "Hiroshi Tsurugami":"хироси цуругами",
"Yasumitsu Izumi":"ясумицу идзуми", "Toshiyuki Iwama":"тосиюки ивама",
"Manabu Kubota":"манабу кубота", "Toshiaki Murakami":"тосиаки мураками",
"Daichi Ogata":"дайти огата", "Tatsuya Iguchi":"тацуя игути",
"Takahiko Shiomura":"такахико сиомура", "Akira Kawakami":"акира каваками",
"Kazuki Koto":"кадзуки кото", "Daisuke Koshimizu":"дайсукэ косимидзу",
"Satoshi Yano":"сатоси яно", "Hiroyuki Tsuji":"хироюки цудзи",
"Kenta Someya":"кэнта сомэя", "Kouichi Inada":"коити инада",
"Akira Kai":"акира кай", "Osamu Kikuchi":"осаму кикути",
"Bungo Bando":"бунго бандо", "Nobuyuki Kobayashi":"нобуюки кобаяси",
"Suguru Hanatani":"сугуру ханатани", "Kenji Kato":"кэндзи като",
"Shinryu Utsunomiya":"синрю уцуномия", "Tadahisa Yoshida":"тадахиса ёсида",
"Yasuaki Onishi":"ясуаки ониси", "Takeshi Hayashi":"такэси хаяси",
"Torahiko Hyodo":"торахико хёдо", "Teruichi Yuki":"тэруити юки",
"Michio Inoue":"митио иноуэ", "Yoshikazu Saito":"ёсиказу сайто",
"Seichou Kawaguchi":"сэйтё кавагути", "Amane":"аманэ",
}
STYLES={
"Beginner":"новичок", "Slow Starter":"медленный старт", "Slow Defense":"медленная защита",
"Reckless":"безрассудный", "Balanced":"сбалансированный", "Fortress":"крепость",
"Breakthrough Center":"прорыв в центре", "Defensive":"защитник",
"Adaptable":"гибкий", "Drawn-out":"затяжная игра", "Temperamental":"непредсказуемый",
"Relentless":"неумолимый", "Major Piece Lover":"любит старшие фигуры",
"Rook User":"играет ладьёй", "Counterattacker":"контратакующий",
"Weak Point Striker":"бьёт по слабым местам", "Berserker":"берсерк",
"Defensive Master":"мастер защиты", "Tactician":"тактик",
"Offensive Master":"мастер атаки", "Speed Demon":"молниеносный",
"Defensive Demon":"демон защиты", "Central Rook User":"играет центральной ладьёй",
"Well-rounded":"универсальный", "Genius":"гений", "Offensive Demon":"демон атаки",
}
UI={
"Toss pieces to determine who goes first.":"подбросьте фигуры, чтобы определить первого игрока.",
"Press <symbol=button_decide> to stop the pieces.":"нажмите <symbol=button_decide>, чтобы остановить фигуры.",
"There are more <color=yellow>pawns</color>. You go <color=red>first</color>.":"<color=yellow>пешек</color> больше. вы ходите <color=red>первым</color>.",
"There are more <color=yellow>promoted pawns</color>. Your opponent goes <color=blue>first</color>.":"<color=yellow>перевёрнутых пешек</color> больше. соперник ходит <color=blue>первым</color>.",
"You go <color=red>first</color>.":"вы ходите <color=red>первым</color>.",
"Opponent goes <color=blue>first</color>.":"соперник ходит <color=blue>первым</color>.",
"Wait until the turn order is decided.":"дождитесь определения очерёдности ходов.",
"On":"вкл.", "Off":"выкл.", "Shogi King":"король сёги",
"Final Challenge":"финальное испытание", "Old Man":"старик",
"Promote":"перевернуть", "Don't Promote":"не переворачивать",
"Promote this piece?":"перевернуть эту фигуру?",
"Use a Take Back?":"отменить ход?", "Yes":"да", "No":"нет",
"Use a Super Take Back?":"применить суперотмену?",
"Checkmate. Use a Take Back?":"мат. отменить ход?",
"Shogi Points":"очки сёги", "Take Backs Left: ${value}Times (${value} x 50)":"осталось отмен: ${value} (${value} x 50)",
"Unused Super Take Backs":"неиспользованные суперотмены",
"Name: ${name}　　　Playing Style: ${kifu} \nPlay against this opponent?":"имя: ${name}　　　стиль: ${kifu}\nсыграть с этим соперником?",
"${value} pts.":"${value} очк.", "Assist Mode":"режим помощи",
"x ${value}":"x ${value}", "Use The Basics of Shogi?":"использовать «основы сёги»?",
"Turn: ${num}":"ход: ${num}",
"Could not checkmate opponent. Use a Take Back?":"не удалось поставить мат. отменить ход?",
}


def translate(en):
    if en in UI:return UI[en]
    if en in STYLES:return STYLES[en]
    if en in NAMES:return NAMES[en]
    m=re.fullmatch(r"(.+?) \[(Shogi King|\d+(?:st|nd|rd|th) (?:Dan|Kyu))\]",en)
    if m:return NAMES[m[1]]+" ["+translate(m[2])+"]"
    m=re.fullmatch(r"(\d+)(?:st|nd|rd|th) (Dan|Kyu)",en)
    if m:return m[1]+(" дан" if m[2]=="Dan" else " кю")
    m=re.fullmatch(r"Challenge \[(First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth)\]",en)
    if m:return "испытание " + str(["First","Second","Third","Fourth","Fifth","Sixth","Seventh","Eighth","Ninth","Tenth"].index(m[1])+1)
    m=re.fullmatch(r"Puzzle Shogi (\d+) \((One|Three) Move Mate\)",en)
    if m:return f"задача сёги {m[1]} (мат за {1 if m[2]=='One' else 3} ход.)"
    raise KeyError(en)


def main():
    out=[];skipped=[]
    with open(os.path.join(ROOT,"catalog","strings.tsv"),encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f,delimiter="\t"):
            if row["file"] not in FILES:continue
            en=qa.unesc(row["en"])
            if en.startswith("data/minigame/shogi/"):
                skipped.append(row["id"]);continue
            ru=translate(en)
            if ru==en:
                continue
            out.append({"category":"непереведённое","file":row["file"],"id":row["id"],
                        "en":row["en"],"current_raw":row["ru_raw"],
                        "proposed_ru":qa.esc(ru),"explanation":"сёги"})
    with open(os.path.join(ROOT,"edits","shogi01.tsv"),"w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,delimiter="\t",fieldnames=list(out[0]));w.writeheader();w.writerows(out)
    print(len(out),'shogi edits;',len(skipped),'paths skipped')


if __name__=="__main__":main()
