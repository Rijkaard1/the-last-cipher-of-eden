# Screen Fades and the Timer Pulse - Test Checklist

Before testing: in Unity, menu **Eden > Build Main Scene** (this adds the fade cover to the scene).
Then press **Play**. Tick each box; write what looks wrong next to it.

## Screen fades

- [ ] Main menu to How to Play and back: each new screen fades in softly from the dark night colour (about a third of
      a second), with no flash and no black frame
- [ ] Start Adventure: the briefing, the language choice and the level introduction each fade in
- [ ] The warning card and then the question each fade in
- [ ] After answering, the Correct or Wrong result appears **without** a fade (it is the same screen)
- [ ] The map, the story scenes, the final program, the victory, game over and bad ending screens fade in
- [ ] Buttons can be clicked at once, even while a screen is still fading in
- [ ] The Pause button and the pause pop-up still work and are not covered

## The timer pulse

- [ ] In a question, the timer number stays still while more than 5 seconds are left
- [ ] In the last 5 seconds the number is red, and at the start of each second it **swells and settles back**,
      in time with the louder tick
- [ ] Pause in the last 5 seconds: the number stops pulsing; Resume: it pulses again
- [ ] After answering, or when the time runs out, the number is still and normal size

## Result

| Part | Pass / Fail | Notes |
|------|-------------|-------|
| Screen fades | | |
| Timer pulse | | |

Tested by: ____________  Date: ____________
