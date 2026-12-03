# The Last Cipher of Eden

A programming-language adventure quiz game for Windows. DTI413 Innovation Project,
Digital Technology Innovation, Kasem Bundit University.

Team: Paing Htoo Kyaw, Kaung Htoo Tint, Htin Lin Aung, Linn Thant

The player helps the Coder rescue the Girl of Eden by answering programming questions in one of nine
languages (Python, Java, C#, JavaScript, TypeScript, C++, Rust, SQL, PHP), then fixes the Overlord's
broken program to open her cell. Made with Unity 6 (6000.6.9f1) and C#.

## Play

Download the Windows game from the Releases page, unzip the whole folder and run
`The Last Cipher of Eden.exe`.

## What is in this repository

| Folder or file | What it is |
|----------------|------------|
| `TheLastCipherOfEden` | The Unity project (open it with Unity 6000.6.9f1); see its README |
| `Characters` | All character drawings (SVG), design options and the scripts that make them |
| `Logo`, `logo_final`, `logos` | The final logo and the logo ideas |
| `Game_Procedure.pdf` | How the game was built and how it works |
| `The_Last_Cipher_of_Eden_Abstract*.pdf` | The report: Abstract and Chapter 1 |
| `Eden_Design_Diagrams.md` / `.html` | Use case, sequence, activity and class diagrams (Mermaid) |
| `Project_Track.md` / `.pdf` | What is done and what is left |
| `*_Test.md` | The test checklists played in Unity |
| `*.py` in this folder | Scripts that make the report PDFs, the logo and the diagram preview |

## Build the Windows game

Open `TheLastCipherOfEden` in Unity and choose **Eden > Build Windows Game**.
The game is written to `TheLastCipherOfEden/Build/Windows`.

## Build the Android game

Install **Android Build Support** for Unity 6000.6.9f1 in Unity Hub, then choose
**Eden > Build Android Game (APK)**. The app is written to `TheLastCipherOfEden/Build/Android/TheLastCipherOfEden.apk`.
