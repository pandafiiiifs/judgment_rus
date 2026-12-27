"""Translate the full player-facing hanafuda string table."""
import csv
import os
import sys

sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import qa

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT={
"Snappy Tanekasu":"бойкий танэкасу", "Infamous Aoyama":"печально известный аояма",
"Loony Tanuki":"безумный тануки", "Four Lights Aoki":"аоки — четыре огня",
"Moon Viewing/Cherry Blossom Viewing":"любование луной / цветами сакуры",
"Rounds":"раунды", "Month ${count_a}":"месяц ${count_a}",
"${count} pts.":"${count} очк.", "Total: ${count} pts.":"всего: ${count} очк.",
"Total: ${count} x 2 = ${count_sum} pts.":"всего: ${count} x 2 = ${count_sum} очк.",
"Five Lights":"пять огней", "Four Lights":"четыре огня",
"Rainy Four Lights":"четыре огня с дождём", "Three Lights":"три огня",
"Cherry Blossom Viewing":"любование сакурой", "Moon Viewing":"любование луной",
"Boar, Deer, Butterfly":"кабан, олень, бабочка",
"Red Poetry Ribbons":"красные ленты со стихами",
"Blue Poetry Ribbons":"синие ленты со стихами",
"Variety":"разные", "Poetry Ribbons":"ленты со стихами", "Junk":"простые карты",
"Four of a Kind":"четыре одинаковые", "Four Pairs":"четыре пары",
"Seasons":"сезоны", "Results":"результаты", "${count}-round match":"матч из ${count} раундов",
"You won!":"вы победили!", "You lost.":"вы проиграли.", "Draw.":"ничья.",
"Wager":"ставка", "Total: ${count1} x ${count2} = ${count_sum} pts.":"всего: ${count1} x ${count2} = ${count_sum} очк.",
"Change the settings.":"изменить настройки.",
"Pick a card to determine the dealer.":"выберите карту, чтобы определить сдающего.",
"You are the dealer.":"вы сдаёте карты.", "Your opponent is the dealer.":"сдаёт соперник.",
"No hands were formed. Dealer changes.":"комбинаций нет. сдающий меняется.",
"Start Game":"начать игру", "Change Settings":"изменить настройки",
"View Rules":"посмотреть правила", "Hands":"комбинации",
"<Sign:D> OK <Sign:C> Back":"<Sign:D> подтвердить <Sign:C> назад",
"<Sign:C> Back":"<Sign:C> назад", "Your Points":"ваши очки",
"Difficulty":"сложность", "Double pts. for 7+":"двойные очки за 7+",
"Check Settings":"проверить настройки", "Rules":"правила",
"View Hands":"посмотреть комбинации", "Close":"закрыть",
"Call Koi":"объявить кои", "Don't Call Koi":"не объявлять кои",
"Try for a koi-koi again?":"снова попытаться сделать кои-кои?",
"Quit":"выйти", "You don't have enough points to play.":"недостаточно очков для игры.",
"January":"январь", "February":"февраль", "March":"март", "April":"апрель",
"May":"май", "June":"июнь", "July":"июль", "August":"август",
"September":"сентябрь", "October":"октябрь", "November":"ноябрь", "December":"декабрь",
"Advanced difficulty unlocked.":"открыта высокая сложность.",
"Expert difficulty unlocked.":"открыта сложность «эксперт».",
"Junk Modifier":"множитель простых карт", "Hand Guide":"список комбинаций",
"You're close to":"вы близки к", "Opponent's close to":"соперник близок к",
"Others":"другие", "Possible":"возможно", "Formed":"собрано",
"Impossible":"невозможно",
"Count Sake Cup as junk? <symbol=case_file_right_arrow> Form junk hands.":"считать чашу саке простой картой? <symbol=case_file_right_arrow> соберите комбинации простых карт.",
"Count Sake Cup as junk? <symbol=case_file_right_arrow> Junk will change from ${count_b} to ${count_a} points.":"считать чашу саке простой картой? <symbol=case_file_right_arrow> очки за простые карты: с ${count_b} до ${count_a}.",
"Yes":"да", "No":"нет", "Beginner":"новичок", "Intermediate":"средний",
"Advanced":"сложный", "Expert":"эксперт",
"Need at least 200 points to play Beginner.\nPayout: 10 x score difference.":"для уровня «новичок» нужно не менее 200 очков.\nвыигрыш: разница в счёте x 10.",
"Need at least 800 points to play Intermediate.\nPayout: 10 x score difference.":"для среднего уровня нужно не менее 800 очков.\nвыигрыш: разница в счёте x 10.",
"Need at least 1,400 points to play Advanced.\nPayout: 10 x score difference.":"для сложного уровня нужно не менее 1 400 очков.\nвыигрыш: разница в счёте x 10.",
"Need at least 2,000 points to play Expert.\nPayout: 100 x score difference.":"для уровня «эксперт» нужно не менее 2 000 очков.\nвыигрыш: разница в счёте x 100.",
"You don't have enough points to play.\nYou need at least 200 points.":"недостаточно очков для игры.\nнужно не менее 200 очков.",
"The Lucky Hanafuda Card's effect has worn off.":"действие счастливой карты ханафуды закончилось.",
"You have Four of a Kind. You win!":"у вас четыре одинаковые карты. победа!",
"You have Four Pairs. You win!":"у вас четыре пары. победа!",
"Opponent has Four of a Kind. You lose.":"у соперника четыре одинаковые карты. поражение.",
"Opponent has Four Pairs. You lose.":"у соперника четыре пары. поражение.",
}


def main():
    out=[];seen=set()
    with open(os.path.join(ROOT,"catalog","strings.tsv"),encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f,delimiter="\t"):
            if row["file"]!="en/minigame_hanafuda_string_hanafuda.bin":continue
            en=qa.unesc(row["en"])
            seen.add(en)
            ru=TEXT[en]
            out.append({"category":"непереведённое","file":row["file"],"id":row["id"],
                        "en":row["en"],"current_raw":row["ru_raw"],
                        "proposed_ru":qa.esc(ru),"explanation":"ханафуда"})
    assert len(out)==98,len(out)
    assert seen==set(TEXT),set(TEXT)-seen
    with open(os.path.join(ROOT,"edits","hanafuda01.tsv"),"w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,delimiter="\t",fieldnames=list(out[0]));w.writeheader();w.writerows(out)
    print(len(out),'hanafuda edits')


if __name__=="__main__":main()
