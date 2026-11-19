# Pause and Leave Question - Test Checklist

Before testing: in Unity, menu **Eden > Build Main Scene** (adds the Pause button and the pop-up).
Then press **Play**. Tick each box; write what went wrong next to any box that fails.

## Test A - Where the Pause button shows

- [ ] Main menu, How to Play, briefing, language choice: **no** Pause button
- [ ] Level introduction, warning card, question, map, Boss Bug, final challenge: Pause button in the bottom-left corner
- [ ] Game over, victory and bad ending screens: **no** Pause button
- [ ] The Pause button never covers another button

## Test B - Pause on a question

- [ ] Open a question and wait until the timer shows about 20
- [ ] Click **Pause**: "Paused" pop-up, the question is hidden behind it
- [ ] Wait 30 seconds: nothing happens (the time does not run out)
- [ ] Click **Resume**: the question comes back and the timer goes on from the same number
- [ ] Do the same with **Esc** to pause and **Esc** to resume
- [ ] While paused, clicking where the answers were does nothing

## Test C - Pause on a result or warning card (the timer bug that was fixed)

- [ ] Answer a question, and on the Correct / Wrong result press **Esc**, then **Esc** again
- [ ] Wait 45 seconds on the result screen, then click Continue
- [ ] The next warning card shows the same number of Bugs as before (no Bug was added while waiting)

## Test D - Leave from the pause screen

- [ ] Pause, then **Back to Menu**: "Leave the Adventure?" appears
- [ ] **Stay**: back to the "Paused" pop-up (still paused)
- [ ] **Back to Menu** again, then **Leave**: main menu, no Pause button
- [ ] Start a new adventure: Beginner level, 0 Bugs
- [ ] Pause, Back to Menu, then **Esc**: back to "Paused"; **Esc** again: the game goes on

## Test E - Leave from the level introduction

- [ ] On the level introduction click **Back to Menu**: "Leave the Adventure?" appears
- [ ] **Stay**: the pop-up closes, still on the level introduction
- [ ] **Back to Menu**, then **Leave**: main menu

## Test F - Final challenge and test keys

- [ ] F10 to the Boss Bug, open the program, **Pause** and **Resume**: the program is unchanged
- [ ] While paused, F7 / F8 / F9 / F10 do nothing
- [ ] After the victory or bad ending, Main Menu goes straight to the menu (no question)

## Result

| Test | Pass / Fail | Notes |
|------|-------------|-------|
| A Where the button shows | | |
| B Pause on a question | | |
| C Pause on a result | | |
| D Leave from pause | | |
| E Leave from level introduction | | |
| F Final challenge and test keys | | |

Tested by: ____________  Date: ____________
