using Eden.Core;

namespace Eden.UI
{
    /// <summary>All the words shown on the first screens, in one place so they are easy to edit.</summary>
    public static class GameText
    {
        public const string Title = "The Last Cipher of Eden";
        public const string Subtitle = "A Programming-Language Adventure";

        public static readonly string[] BriefingHeadings = { "The Story", "How the Adventure Works", "Warning" };

        /// <summary>
        /// What the Coder says on each briefing page (in his speech bubble). On the warning page
        /// the words are split between the Coder (WarningCoder) and the Byte Spider (WarningSpider).
        /// </summary>
        public static readonly string[] BriefingBodies =
        {
            "Long ago, every door in the garden-city of Eden was sealed by a cipher.\n\n" +
            "Then the Bugs came. Born from broken code, they crawled out of the roots of the city, " +
            "took the girl I love, and locked her in their prison.\n\n" +
            "Force cannot open her cell. Only someone who truly understands a language of the machines " +
            "can break the last cipher. Please... help me bring her home.",

            "Here is how we will do it:\n\n" +
            "1.  Choose ONE programming language. We keep it for the whole adventure.\n" +
            "2.  Pass four levels: Beginner (12 questions), Amateur (10), Professional (8) and Legend (5).\n" +
            "3.  Every question has a time limit. The harder the level, the less time we get.\n" +
            "4.  After each level we find a map that leads to the next one.\n" +
            "5.  At the end, the Boss Bug gives us a broken program. Fix it, and it reveals the passcode of her cell.",

            WarningCoder
        };

        /// <summary>The warning page: what the Coder says.</summary>
        public const string WarningCoder =
            "Please be careful. Every mistake brings her closer to danger.\n" +
            "Our progress is not saved if we leave the game, so think carefully before you answer.";

        /// <summary>The warning page: what the Byte Spider says about mistakes and game over.</summary>
        public const string WarningSpider =
            "Listen carefully. Every wrong answer allows one of us to enter her cell, and running out of time " +
            "counts as a wrong answer.\n\n" +
            "Three correct answers in a row will force one of us to leave.\n\n" +
            "However, when five of us fill the cell, she cannot be saved. Your adventure will begin again, " +
            "and all progress will be lost.";

        // ---- reactions on the question screen (ReactionUI). All formal English.

        /// <summary>The Byte Spider, after a wrong answer. One is chosen at random.</summary>
        public static readonly string[] SpiderWrong =
        {
            "Boy... be careful. One more of us has entered her cell.",
            "Boy... be careful. That answer was wrong, and her cell is becoming crowded.",
            "Boy... be careful. Every mistake brings us closer to her.",
        };

        /// <summary>The Byte Spider, when the time ran out.</summary>
        public const string SpiderTimeUp =
            "Boy... be careful. Your time has run out, and one more of us has entered her cell.";

        /// <summary>The Byte Spider, when the fourth Bug is in the cell: one more mistake ends the adventure.</summary>
        public const string SpiderLastWarning =
            "Boy... be careful. Four of us are in her cell. One more mistake, and she cannot be saved.";

        /// <summary>The Byte Spider, when the fifth Bug fills the cell.</summary>
        public const string SpiderGameOver =
            "The cell is full. You have failed her, boy.";

        /// <summary>The Coder, when three correct answers in a row drive a Bug out. One is chosen at random.</summary>
        public static readonly string[] CoderPraise =
        {
            "Excellent work. Three correct answers in a row have driven one Bug out of her cell.",
            "Well done. One Bug has been forced out of her cell. Please continue.",
            "Outstanding. Your knowledge is weakening the Bugs. One of them has left her cell.",
            "Thank you. One Bug is gone, and she is one step closer to safety.",
        };

        public const string HowToPlay =
            "GOAL\nSave your girlfriend from the prison of the Bugs by answering programming questions.\n\n" +
            "QUESTIONS\nMultiple choice, find the error, pick the correct module, the correct loop or the " +
            "correct data structure, and short quick questions. A warning card appears before each one.\n\n" +
            "BUGS\nWrong answer or time up: +1 Bug in the cell.  Three correct in a row: -1 Bug.  " +
            "Five Bugs: the adventure is lost.\n\n" +
            "HINTS\nOne hint per question, only in the Professional and Legend levels. " +
            "In the final challenge, one free hint points to a wrong line.\n\n" +
            "FINAL CHALLENGE\nFind the wrong lines in the Boss Bug's program and choose the right fix. " +
            "Accusing a correct line adds a Bug. You may choose a wrong fix 3 times; the 4th ends the adventure.";

        /// <summary>The name of a language as players know it.</summary>
        public static string Name(Language language)
        {
            switch (language)
            {
                case Language.CSharp: return "C#";
                case Language.CPlusPlus: return "C++";
                default: return language.ToString();
            }
        }

        public const string BossBriefing =
            "The Boss Bug has broken the program that prints the passcode of her cell.\n\n" +
            "Click a line that you believe is wrong, then choose its fix.\n" +
            "Accusing a line that has no error adds a Bug to her cell.\n" +
            "You may choose a wrong fix 3 times. The 4th seals the cipher forever.\n\n" +
            "There is no timer. One free hint shows you a wrong line and a clue. Read carefully.";

        public const string VictoryStory =
            "You enter the passcode. The lock turns and the door of the cell swings open.\n" +
            "The Bugs scatter into the dark. She is free, and the last cipher of Eden is broken.";

        public const string BadEndingStory =
            "Four wrong fixes. The Boss Bug seals the passcode inside the broken program forever.\n" +
            "She cannot be saved this time. All progress is lost.";

        /// <summary>The name of a question type as shown on the warning card.</summary>
        public static string Name(QuestionType type)
        {
            switch (type)
            {
                case QuestionType.MultipleChoice: return "Multiple Choice";
                case QuestionType.FindError: return "Find the Error";
                case QuestionType.CorrectModule: return "Correct Module";
                case QuestionType.CorrectLoop: return "Correct Loop";
                case QuestionType.CorrectDataStructure: return "Correct Data Structure";
                default: return "Quick Question";
            }
        }

        /// <summary>What the map says after a level is finished.</summary>
        public static string MapMessage(Difficulty finished)
        {
            if (GameRules.IsLastLevel(finished))
                return "Among the ruins you find the last map. It leads to the heart of the prison, " +
                       "where the Boss Bug guards her cell.";
            return "You found a map. It shows the way to the " + (finished + 1) + " level.";
        }

        // ---- the map screen: the Coder speaks while he walks to the next stop (MapWalker)

        /// <summary>What the Coder says on the map after a level is finished.</summary>
        public static string MapCoderLine(Difficulty finished)
        {
            switch (finished)
            {
                case Difficulty.Beginner:
                    return "You have done it! The map shows the way to the Amateur level. Let us continue.";
                case Difficulty.Amateur:
                    return "You have done it! The next stop is the Professional level. Please stay with me.";
                case Difficulty.Professional:
                    return "You have done it! Only the Legend level remains. We are very close now.";
                default:
                    return "You have done it! The last map leads to her cell. I believe Eden is saved!";
            }
        }

        // ---- story scenes (StoryUI). Each line is one beat; the Next button moves to the next one.

        /// <summary>Before the Professional level: the Coder, serious, then smiling.</summary>
        public static string[] ProfessionalScene()
        {
            int proQuestions = GameRules.QuestionCount(Difficulty.Professional);
            int proSeconds = (int)GameRules.TimeLimit(Difficulty.Professional);
            int legendQuestions = GameRules.QuestionCount(Difficulty.Legend);
            int legendSeconds = (int)GameRules.TimeLimit(Difficulty.Legend);
            return new[]
            {
                "We have passed the Beginner and Amateur levels, but the hardest part of the adventure begins now.",
                "The next two levels are far more difficult. The Professional level has " + proQuestions +
                " questions with " + proSeconds + " seconds each, and the Legend level has only " + legendQuestions +
                " questions with " + legendSeconds + " seconds each. Every question will test you.",
                "There is good news, however. From now on, one hint is available for every question. " +
                "Please use it wisely.",
            };
        }

        /// <summary>After the Legend level: the Coder, the darkness, and the Overlord. In order, one per beat.</summary>
        public static readonly string[] BossScene =
        {
            // the Coder, happy
            "We have done it! The Legend level is complete. Eden is saved, and she will soon be free!",
            // the screen goes black: the Overlord speaks in the dark
            "Do you truly believe this is the end, little coder?",
            "How very naive. Her cell is still locked, and only my cipher can open it.",
            // the Overlord appears; the Coder panics
            "Allow me to introduce myself. I am the Overlord, master of every Bug in Eden.",
            "The Overlord? But... I answered every question. Why is she still locked in her cell?",
            "Because I wrote the program that guards her cell, and I have broken it with my own hands. " +
            "You will never repair it.",
            "Please, let her go. She has done nothing to you.",
            "Then prove your worth, little coder. Repair my program, if you are able.",
            // the Coder, shivering, asks the player for help
            "I... I cannot do this alone. Please, help me repair the final program. You are her only hope.",
            // black again: the Overlord explains the final program
            "Listen carefully. My program prints the passcode of her cell, but I have placed several errors in it.",
            "Click a line that you believe is wrong, then choose its fix. If you accuse a correct line, " +
            "a Byte Spider enters her cell.",
            "You may choose a wrong fix three times. The fourth will seal the cipher forever. " +
            "I will even grant you one hint, and there is no timer. Take all the time you need... it will not help you.",
        };

        // ---- the endings

        /// <summary>Victory, part 1: the Coder's power ball and the injured Overlord.</summary>
        public static string[] VictoryBattle(string passcode)
        {
            return new[]
            {
                "Your program is repaired, Overlord. It is time to end this.",
                "Impossible... A mere coder has defeated me!",
                "Very well. The passcode of her cell is " + passcode + ". Take it, and leave me in peace.",
                "Thank you. Now I must go to her.",
            };
        }

        /// <summary>The Coder on the map, walking to her cell after the battle.</summary>
        public const string VictoryMapLine = "The passcode is ours. Her cell is just ahead!";

        public const string VictoryMapTitle = "The Way to Her Cell";

        /// <summary>Victory, part 2: her cell, the passcode, and their reunion (the last beat has no words).</summary>
        public static string[] VictoryRescue(string passcode)
        {
            return new[]
            {
                "I have found her. Please wait a moment; I will enter the passcode.",
                "The passcode is " + passcode + ".",
                "You came for me! Thank you, thank you so much.",
                "I promised that I would bring you home. Eden is free at last.",
            };
        }

        /// <summary>Defeat: the Coder panics and cries; the Overlord speaks.</summary>
        public static string[] DefeatScene(bool cipherSealed)
        {
            return new[]
            {
                "No... no, this cannot be happening.",
                "I am so sorry... I could not save her.",
                (cipherSealed ? "The cipher is sealed, little coder. " : "Her cell is full, little coder. ") +
                "She can never be saved now. She belongs to me forever.",
            };
        }

        // ---- the final program: the Overlord watches from the corner (BossWatcher)

        public const string BossWatching = "I am watching you, little coder.";

        public const string BossLineIsFine = "That line was correct. Another Byte Spider enters her cell.";

        /// <summary>After a wrong fix: how many wrong fixes are still allowed.</summary>
        public static string BossWrongFix(int stillAllowed)
        {
            if (stillAllowed <= 0) return "Wrong again. One more mistake, and the cipher is sealed forever.";
            if (stillAllowed == 1) return "Wrong. You may make only one more mistake.";
            return "Wrong. You may make only " + stillAllowed + " more mistakes.";
        }

        public const string BossWins = "The cipher is sealed. She belongs to me forever.";

        public const string BossCellFull = "Her cell is full. You have failed her, little coder.";

        public static string LevelDetails(Difficulty level)
        {
            return GameRules.QuestionCount(level) + " questions   |   " +
                   (int)GameRules.TimeLimit(level) + " seconds each   |   " +
                   (GameRules.HintAllowed(level) ? "hints available" : "no hints");
        }
    }
}
