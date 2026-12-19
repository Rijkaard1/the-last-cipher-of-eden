from authoring import Q

Q("R0-04", "Which two characters start a comment that lasts until the end of the line in SQL?",
  right="--", wrong=["//", "#", "/*"],
  hint="SQL uses two identical characters, but they are not slashes.",
  why="Two hyphens start a comment that lasts until the end of the line. The symbols // and # belong to other languages, and /* starts a block comment.")
