"""Shared objectives and feedback for the eight procedural versions of the fortress puzzles."""
from authoring import SC, E


def relay(lines, parity, sentinel, append):
    SC("The Gate Relay",
       "Read the relay digits from left to right. Skip odd digits and zeros. Print the remaining digits as one decimal number.",
       lines, [
           E(*parity, "An odd digit leaves a remainder of one when divided by two. The loop must skip that digit.",
             "Trace the first two digits. Which one should reach the gate?"),
           E(*sentinel, "Zero is even, so the parity test lets it through. A separate test must skip it.",
             "Which even digit represents a silent relay?"),
           E(*append, "Multiplication by ten shifts the previous digits one place to the left. Addition fills the empty units place.",
             "How would the number 24 change if the next digit were 8?")
       ], passcode="4826")


def watch(lines, threshold, reset, record):
    SC("The Watchtower",
       "Find the longest unbroken run of readings of at least 5. Print its length times 100 plus its final position, counting from 1.",
       lines, [
           E(*threshold, "A reading of exactly 5 starts or extends a run. A strict greater-than test loses that reading.",
             "Does a reading equal to the threshold count?"),
           E(*reset, "A low reading breaks the run. Reset the current length to zero so the next high reading starts at one.",
             "What is the length of the current run immediately after a low reading?"),
           E(*record, "The position counter advances before the test. It already holds the one-based position of the latest reading.",
             "Trace the position counter when the first reading arrives.")
       ], passcode="405")


def locks(lines, partner, match, product):
    SC("The Twin Locks",
       "Pair every two different key positions whose values sum to 10. Count each pair once. Print 100 times the pair count plus the sum of the pair products.",
       lines, [
           E(*partner, "Starting just after the first key prevents a key from pairing with itself and avoids counting a pair in both orders.",
             "Which position is the earliest valid partner for the key at index i?"),
           E(*match, "The lock opens only when the two values add up to exactly 10. The two separate keys marked 5 also form a pair.",
             "Test the rule on the keys marked 8 and 2, then on 8 and 4."),
           E(*product, "Each accepted pair contributes the product of its two values. Adding that product preserves the earlier contributions.",
             "How much should a pair marked 4 and 6 add to the total?")
       ], passcode="474")
