# Sound - Test Checklist

Before testing: in Unity, menu **Eden > Build Main Scene** (adds the Sound On/Off buttons).
Turn on the computer's speakers or headphones, then press **Play**.
Tick each box; write what sounded wrong (too loud, too quiet, annoying, missing) next to any box.

## Test A - Menus and music

- [ ] The main menu plays calm music, and it loops without a click or gap (wait about 25 seconds)
- [ ] Every button makes a short click
- [ ] Top-right of the main menu: **Sound: On**. Click it: everything goes silent, it now says **Sound: Off**
- [ ] Click it again: sound comes back, **Sound: On**
- [ ] Press **M**: sound off; press **M** again: sound on
- [ ] Turn sound off, stop Play, press Play again: it is still off (the choice is saved). Turn it back on.

## Test B - Questions

- [ ] A correct answer: a bright two-note chime
- [ ] A wrong answer: a low falling buzz
- [ ] On a question: a soft tick-tock every second, quiet enough to think
- [ ] The last 5 seconds (5, 4, 3, 2, 1): a louder, higher tick
- [ ] Let the time run out: three quick alarm beeps (not the wrong-answer buzz)
- [ ] No ticking on the warning card, on the result, or while paused
- [ ] Get a Bug, then answer 3 correct in a row: a rising sparkle (the Bug is driven out) instead of the chime
- [ ] Finish a level (F9 is quicker): a short happy jingle on the map
- [ ] F8 five times: a sad falling sound for game over, and the music stops

## Test B2 - Music for each level

- [ ] Beginner and Amateur: the calm music from the menu
- [ ] After the Amateur map, Follow the Map: the music fades into the Professional music (steadier, a pulse)
- [ ] Legend: faster and darker music
- [ ] Final Boss Bug: the most intense music, with drums
- [ ] Each one loops without a click or gap
- [ ] F9 is the quickest way to move from level to level

## Test C - Pause

- [ ] Pause during a question: the music gets much quieter
- [ ] The pause screen has a **Sound** button under the box; it works the same as on the main menu
- [ ] The "Leave the Adventure?" question has **no** Sound button
- [ ] Resume: the music comes back to normal

## Test D - Final challenge

- [ ] F10 to the Boss Bug: a low growing rumble, then the boss music with drums starts
- [ ] A right fix: the chime. A wrong fix: the buzz. A line with no error: the buzz
- [ ] Fix every line: a victory fanfare, the music stops
- [ ] Main Menu: the calm music comes back
- [ ] Play again to the bad ending (4 wrong fixes): the sad sound, the music stops

## Overall

- [ ] No sound is too loud compared to the others
- [ ] The music is quiet enough to think

## Result

| Test | Pass / Fail | Notes |
|------|-------------|-------|
| A Menus and music | | |
| B Questions | | |
| C Pause | | |
| D Final challenge | | |
| Overall | | |

Tested by: ____________  Date: ____________
