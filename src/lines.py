"""Dialogue transcribed from the supplied hard-subbed source, in video frames."""

LINES = [
    (74, 227, "S", "This is your reward for the fingers. Come at me."),
    (229, 356, "S", "If you manage to land even a single blow on me,"),
    (358, 479, "S", "I'll work under you all."),
    (505, 764, "S", "For starters, how about I slaughter every human in Shibuya?"),
    (793, 933, "S", "Except for one."),
    (934, 1053, "S", "Is that all you've got..."),
    (1054, 1159, "J", "Not yet!"),
    (
        3454,
        3747,
        "J",
        "Geto, how strong would you say I am in terms of Sukuna’s fingers?",
    ),
    (3748, 3952, "", "A generous estimation would be about eight or nine fingers."),
    (4423, 4513, "J", "I knew."),
    (4561, 4699, "J", "I knew he was stronger."),
    (7390, 7593, "J", "I knew there was a gap in our strength."),
    (7594, 7714, "J", "But to think it was to this extent!"),
    (8509, 8665, "S", "The moonlight's shining all the way through."),
    (8701, 8932, "S", "It's helping me see your pathetic state more clearly."),
    (9049, 9265, "S", "Come on, now. Keep trying."),
    (9427, 9532, "S", "I'll play along with you again and again until I tire of this."),
    (9988, 10096, "J", "Supreme Art:"),
    (10123, 10171, "J", "Meteor!"),
    (11572, 11851, "J", "Even Sukuna shouldn't escape that unharmed."),
    (11905, 12013, "S", "If it had hit."),
    (12121, 12298, "S", "Why won’t you use your domain?"),
    (12415, 12682, "J", "I know I can't win a tug-of-war between domains."),
    (12685, 12856, "S", "Because that's how it went with Satoru Gojo?"),
    (12913, 13099, "S", "That's the epitome of a loser's spirit."),
    (13174, 13410, "S", "Though you have managed to pique my interest."),
    (13411, 13546, "S", "So I'll fight you with your own specialty."),
    (13567, 13807, "S", "■, Fuga (Open)."),
    (13927, 14002, "J", "Those are..."),
    (14116, 14218, "J", "flames?!"),
    (14287, 14545, "J", "I thought Sukuna's technique was severing and slicing."),
    (14584, 14836, "S", "Oh? I thought it was well-known,"),
    (14839, 15021, "S", "but I suppose you wouldn't know, cursed spirit."),
    (
        15022,
        15301,
        "S",
        "Don’t worry. I won’t do anything petty like revealing my technique.",
    ),
    (15379, 15463, "S", "Arm yourself."),
    (15616, 15751, "S", "Let's have a contest of firepower."),
]


def stamp(f):
    msec = round(f * 1000 / 60)
    return f"00:{msec // 60000:02}:{msec // 1000 % 60:02},{msec % 1000:03}"


if __name__ == "__main__":
    import textwrap

    with open("media/English.srt", "w") as out:
        for i, (a, b, _, s) in enumerate(LINES):
            print(
                i + 1,
                stamp(a) + " --> " + stamp(b),
                textwrap.fill(s, width=42),
                "",
                sep="\n",
                file=out,
            )
