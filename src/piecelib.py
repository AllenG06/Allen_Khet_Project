N, E, W, S, UP, DOWN = "N", "E", "W", "S", "UP", "DOWN"
Directions = (N, E, W, S, UP, DOWN)
OPPOSITE = {N: S, S: N, E: W, W: E, UP: DOWN, DOWN: UP}

PHOROAH = ("♚", "♔")
SPHINX = ("▲", "▼", "◀", "▶")
ANUBIS_frontside = {"△": N, "▷": E, "▽": S, "◁": W}

PYRAMID_reflect = {

    # the pyramid reflection directions - each pyramid reflects in 4 ways

    "┐": {"S": "W", "W": "S"},
    "└": {"N": "E", "E": "N"},
    "┘": {"N": "W", "W": "N"},
    "┌": {"S": "E", "E": "S"},
}

# dictionary indication which directions the scarab formats can reflect lazer where
SCARAB_reflect = {

    "╃": {"N": "W", "S": "E", "E": "S", "W": "N"},
    "╅": {"N": "E", "S": "W", "E": "N", "W": "S"},
    "╄": {"N": "E", "S": "W", "E": "N", "W": "S"},
    "╆": {"N": "W", "S": "E", "E": "S", "W": "N"},

}
# mirror will not be used as of now but wrote the code for later handins
MIRRORS_UP = {
    "➡": {"mirror_side": E, "exitdirection": E},
    "⬅": {"mirror_side": W, "exitdirection": W},
    "⬆": {"mirror_side": N, "exitdirection": N},
    "⬇": {"mirror_side": S, "exitdirection": S},

}

MIRROR_DOWN = {
    "⇨": {"mirror_side": E, "exitdirection": E},
    "⇦": {"mirror_side": W, "exitdirection": W},
    "⇧": {"mirror_side": N, "exitdirection": N},
    "⇩": {"mirror_side": S, "exitdirection": S},
}


def FirstCheck(result, directionOut=None, destroyPiece=False, end_game=False):
    # this is the primary check for each cell, what happens and if the game ends
    return {
        "result": result,  # first argument is what happens eg if piece blocks lazer fire
        "directionOut": directionOut,
        "destroyPiece": destroyPiece,
        "end_game": end_game,

    }


LAZER_CHECKS = {}

for d in Directions:
    LAZER_CHECKS[(".", d)] = FirstCheck("pass", directionOut=d,  # passes a cell containing a "." (empty)
                                        destroyPiece=False, end_game=False)

for s in SPHINX:
    for d in Directions:
        # sphinx blocks lazer from any direction
        LAZER_CHECKS[(s, d)] = FirstCheck(
            "block", destroyPiece=False, end_game=False)

for p in PHOROAH:
    for d in Directions:
        if d == UP:
            # cannot be destroyed from bottom
            LAZER_CHECKS[(p, d)] = FirstCheck(
                "block", destroyPiece=False, end_game=False)
        else:
            # FirstCheck(end_game=True)
            LAZER_CHECKS[(p, d)] = FirstCheck(
                "destroy", destroyPiece=False, end_game=True)

for sym, front in ANUBIS_frontside.items():
    for d in Directions:
        if d == UP or d == front:
            LAZER_CHECKS[(sym, d)] = FirstCheck(
                "block", destroyPiece=False, end_game=False)
        else:
            LAZER_CHECKS[(sym, d)] = FirstCheck(
                "destroy", directionOut=None, destroyPiece=True, end_game=False)

for sym, refl in PYRAMID_reflect.items():
    for d in Directions:
        if d in refl:
            LAZER_CHECKS[(sym, d)] = FirstCheck(
                "reflect", directionOut=refl[d], destroyPiece=False, end_game=False)
        else:
            LAZER_CHECKS[(sym, d)] = FirstCheck(
                "destroy", directionOut=None, destroyPiece=True, end_game=False)

for sym, refl in SCARAB_reflect.items():
    for d in Directions:
        if d in (UP, DOWN):
            LAZER_CHECKS[(sym, d)] = FirstCheck(
                "destroy", destroyPiece=True, end_game=False)
        else:
            LAZER_CHECKS[(sym, d)] = FirstCheck(
                "reflect", directionOut=refl[d], destroyPiece=False, end_game=False)

for sym, meta in MIRRORS_UP.items():
    mirror_side, exitdirection = meta["mirror_side"], meta["exitdirection"]
    for d in Directions:
        if d == OPPOSITE[mirror_side]:
            LAZER_CHECKS[(sym, d)] = FirstCheck(
                "reflect", directionOut=exitdirection, destroyPiece=False, end_game=False)
        elif d == DOWN:
            LAZER_CHECKS[(sym, d)] = FirstCheck(
                "reflect", directionOut=exitdirection, destroyPiece=False, end_game=False)
        elif d == UP and sym == "⬆":
            # ⬆ moves laser UP when hit from above
            LAZER_CHECKS[(sym, d)] = FirstCheck(
                "reflect", directionOut=UP, destroyPiece=False, end_game=False)
        elif d == UP and sym == "⬇":
            # ⬇ moves laser DOWN when hit from above
            LAZER_CHECKS[(sym, d)] = FirstCheck(
                "reflect", directionOut=DOWN, destroyPiece=False, end_game=False)
        else:
            LAZER_CHECKS[(sym, d)] = FirstCheck(
                "destroy", destroyPiece=True, end_game=False)

for sym, meta in MIRROR_DOWN.items():
    mirror_side, exitdirection = meta["mirror_side"], meta["exitdirection"]
    for d in Directions:
        if d == OPPOSITE[mirror_side]:
            LAZER_CHECKS[(sym, d)] = FirstCheck(
                "reflect", directionOut=exitdirection, destroyPiece=False, end_game=False)
        elif d == UP:
            LAZER_CHECKS[(sym, d)] = FirstCheck(
                "reflect", directionOut=exitdirection, destroyPiece=False, end_game=False)
        elif d == DOWN and sym == "⇩":
            # ⇩ moves laser UP when hit from below (DOWN direction)
            LAZER_CHECKS[(sym, d)] = FirstCheck(
                "reflect", directionOut=UP, destroyPiece=False, end_game=False)
        elif d == DOWN and sym == "⇧":
            # ⇧ moves laser DOWN when hit from below
            LAZER_CHECKS[(sym, d)] = FirstCheck(
                "reflect", directionOut=DOWN, destroyPiece=False, end_game=False)
        else:
            LAZER_CHECKS[(sym, d)] = FirstCheck(
                "destroy", destroyPiece=True, end_game=False)

all_symbols = (
    PHOROAH + SPHINX + tuple(ANUBIS_frontside) + tuple(PYRAMID_reflect) +
    tuple(MIRROR_DOWN) + tuple(MIRRORS_UP) + (".",)
)

for s in all_symbols:
    for d in Directions:
        assert (s, d) in LAZER_CHECKS, f"missing rule for {(s, d)}"
