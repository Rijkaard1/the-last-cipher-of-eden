namespace Eden.Core
{
    /// <summary>
    /// Countdown for one question. It does not read the clock itself:
    /// the game calls Tick() every frame with the time that passed.
    /// </summary>
    public class CountdownTimer
    {
        public float TimeLimit { get; private set; }
        public float TimeLeft { get; private set; }
        public bool IsRunning { get; private set; }

        /// <summary>True while a running countdown is held by Pause().</summary>
        public bool IsPaused { get; private set; }

        public bool IsTimeUp
        {
            get { return TimeLimit > 0f && TimeLeft <= 0f; }
        }

        public void Start(float timeLimit)
        {
            TimeLimit = timeLimit;
            TimeLeft = timeLimit;
            IsRunning = true;
            IsPaused = false;
        }

        public void Stop()
        {
            IsRunning = false;
            IsPaused = false;
        }

        /// <summary>Holds the countdown. Does nothing when no countdown is running.</summary>
        public void Pause()
        {
            if (!IsRunning) return;
            IsRunning = false;
            IsPaused = true;
        }

        /// <summary>
        /// Goes on only with a countdown that Pause() held. A timer that was already stopped
        /// (for example on the result of an answer) stays stopped.
        /// </summary>
        public void Resume()
        {
            if (!IsPaused) return;
            IsPaused = false;
            if (TimeLeft > 0f) IsRunning = true;
        }

        /// <summary>Returns true on the tick where the time runs out.</summary>
        public bool Tick(float deltaSeconds)
        {
            if (!IsRunning) return false;

            TimeLeft -= deltaSeconds;
            if (TimeLeft > 0f) return false;

            TimeLeft = 0f;
            IsRunning = false;
            return true;
        }
    }
}
