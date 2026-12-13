"""Editorial cue sheet, zero-indexed source frames."""

# Setting, then cut in, camera setup and optional movement.
data = {
    "hall": "0 entry,561 smirk",
    "night": """769 escape,924 tower,989 drop,1044 hands,1127 ignite,1197 throw,1222 smoke,1325 dive,1392 above,1462 dodge,1535 tower,1645 beam,1695 cloud,1760 street,1835 glass,1963 window,2073 shadow,2255 hallrun,2316 beams,2386 clash,2456 punch,2526 palms,2601 grin,2626 spark,2686 blink,2704 ray,2779 blown,2823 tumble,2926 daze,2946 road,3024 lamp,3094 chase,3166 skid,3239 hit,3316 hurt,3349 fade,3454 circle,3697 volcano,3992 cans,4052 crosswalk,4220 look,4267 inferno,4387 roar,4505 wall,4600 fire_top,4690 cascade,4795 run,4818 burst,4933 torrent,5023 pin,5068 jattack,5168 pillar,5213 trapped,5278 deflect,5353 glassfire,5463 rooftops,5571 observe,5688 rain,5816 fallfire,5919 rupture,6014 leap,6162 flare,6201 explode,6336 split,6459 scream,6539 stand,6574 impact,6667 impact2,6794 cross,6872 smile,6965 plume,7012 passage,7100 combo,7210 distant,7255 horizon,7350 freefall,7585 behind,7660 menace,7705 grab,7765 fling,7833 grab2,7893 tower2,7940 crash,8001 plunge,8055 fracture""",
    "ruins": """8133 boots,8211 dust,8298 bleeding,8453 moon,8761 floor,8964 broken,9096 both,9259 feet,9434 iris""",
    "meteor": """9652 room,9727 angle,9877 car,9967 approach,10110 teeth,10162 ground,10260 boulder,10425 drift,10515 flash,10570 shock,10608 shock2,10653 autos,10711 shock3,10751 sign,10833 white,10890 cloudburst,11134 skyline,11329 ashes""",
    "lava": """11614 plain,11840 surprise,12005 seated,12185 chin,12290 lookback,12388 overhead,13026 down,13162 profile,13557 whisper,13692 silent,13767 ember,13873 puzzled,13992 fist,14082 ribbon,14277 stare,14533 duel,15369 eyes,15454 eye,15574 clouds,15769 palm,15950 weave,16069 twist,16174 separate,16279 filaments,16429 sparks,16590 horizonfire,16715 closebow,16765 draw,16888 small,16933 counter,17060 groundfire,17286 pyre,17646 last,17873 black""",
    "forest": """18153 peaks,18331 cedar,18629 squirrel,18837 trunks,19008 mist,19049 grass,19462 blossom,19820 rock""",
}
SHOTS = []
for setting, table in data.items():
    for line in table.split(","):
        start, name = line.strip().split()
        SHOTS.append((int(start), setting, name))
SHOTS = [
    (a, SHOTS[i + 1][0] if i + 1 < len(SHOTS) else 19957, stage, name)
    for i, (a, stage, name) in enumerate(SHOTS)
]
