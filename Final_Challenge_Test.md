# Final Challenge - Test Checklist (Python)

Tick each box while playing in the Unity editor. Write what went wrong next to any box that fails.

## How to get there fast

0. Once only, after the Try Again button was added to the Victory screen: in Unity, menu
   **Eden > Build Main Scene**, so the new button appears in the scene.
1. Open `Assets/Scenes/Main.unity` and press **Play**.
2. Start Adventure > go through the briefing > choose **Python** > Enter the level.
3. Close the warning card, then press **F10**. The Boss Bug screen appears with 0 bugs in the cell.
   (To arrive with bugs: press F8 a few times first, then F10.)
4. Press the Boss Bug button to open the program.

## The answers (Python)

| Line | Has an error? | Right fix (position in the list) |
|------|---------------|----------------------------------|
| 1 | Yes | 2nd: `import math` |
| 6 | Yes | 1st: `letters = []` |
| 7 | Yes | 3rd: `for n in numbers:` |
| 12 | Yes | 4th: `print(decode(cipher) + "-" + str(code))` |
| 3, 5, 8, 9, 11 | No | (picking one adds a bug) |
| 2, 4, 10 | Blank | cannot be clicked |

## Test A - Victory

- [ ] Click line 1: the line turns highlighted, and "Choose the fix for line 1" shows 4 fixes
- [ ] Choose the 2nd fix: the line turns green, shows `import math`, and "Errors fixed 1 / 4"
- [ ] A fixed line cannot be clicked again
- [ ] Fix lines 6, 7 and 12 the same way
- [ ] The message shows the passcode **HOPE-5040** and the button says "Open the Cell"
- [ ] Victory screen: passcode HOPE-5040, language Python, correct / wrong / bugs numbers look right
- [ ] Victory screen shows two buttons side by side: **Main Menu** (left) and **Try Again** (right)
- [ ] **Try Again** starts Python again at the Beginner level with 0 bugs
- [ ] Press F10 again: the program has all 4 errors again and 0 wrong fixes
- [ ] Win once more, then **Main Menu** goes back to the main menu

## Test B - Wrong fix

- [ ] Click line 1 and choose the 1st fix: red message "Wrong fixes used: 1 of 3 allowed"
- [ ] The wrong fix button turns red and cannot be clicked again
- [ ] The top bar shows "Wrong fixes 1 / 3"
- [ ] Choose the right fix after the wrong one: the line is fixed and the counter stays at 1

## Test C - Bad ending (4 wrong fixes)

- [ ] Make 3 wrong fixes (on any error lines): the counter shows 3 / 3 in red and you can still play
- [ ] Make a 4th wrong fix: message "That was the fourth wrong fix. The cipher is sealed." and a "Continue" button
- [ ] Line and fix buttons no longer react
- [ ] Continue opens the bad ending screen
- [ ] **Try Again** starts Python again at the Beginner level with 0 bugs
- [ ] (Play to the final again with F10) **Main Menu** on the bad ending goes back to the main menu

## Test D - Line with no error

- [ ] Click line 3: red message "Line 3 has no error. A Bug crawls into the cell."
- [ ] One bug dot turns red, and the wrong fixes counter does not change
- [ ] Line 3 turns grey and cannot be clicked again
- [ ] If line 1 was selected first, the fix list closes after clicking line 3

## Test E - Game over in the final challenge (5 bugs)

- [ ] Click lines 3, 5, 8, 9 and 11: after the 5th, message "The fifth Bug crawls into the cell." and a "Continue" button
- [ ] Continue opens the Game Over screen
- [ ] **Try Again** starts Python again at the Beginner level with 0 bugs
- [ ] **Main Menu** goes back to the main menu
- [ ] (Optional) Press F8 three times, then F10: the final starts with 3 red dots, and 2 lines with no error end the game

## Test F - Game over during the questions

- [ ] Press F8 five times on questions: the Game Over screen shows
- [ ] Try Again and Main Menu both work

## Test G - Hint (one, free)

- [ ] The final challenge shows a **Show Hint** button bottom-right
- [ ] Fix line 1 first, then click **Show Hint**: line 6 turns gold, and a gold message gives a clue for it
- [ ] The clue helps, but does not give the fix away
- [ ] The button now says **Hint Used** and cannot be clicked again
- [ ] Wrong fixes stay the same and no Bug is added by the hint
- [ ] Fix line 6: it turns green (no longer gold)
- [ ] When the challenge ends, the hint button is gone and the ending button shows
- [ ] Try one more language (for example Java with F10): its hint and clue look right
- [ ] How to Play and the Boss Bug screen now mention the hint, and the text fits

## Result

| Test | Pass / Fail | Notes |
|------|-------------|-------|
| A Victory | | |
| B Wrong fix | | |
| C Bad ending | | |
| D Line with no error | | |
| E Game over (final) | | |
| F Game over (questions) | | |
| G Hint | | |

Tested by: ____________  Date: ____________
