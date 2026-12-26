# J.A.R.V.I.S. 2.1.0

A Windows desktop assistant with a local Ollama chat model, voice input and output,
system monitoring, persistent memory, and voice or typed computer commands.

## Install

1. Install [Ollama for Windows](https://ollama.com/download).
2. Download and run `JARVIS-Setup.exe` from the **JARVIS-Setup** artifact in the
   latest successful **Build JARVIS** GitHub Actions run.
3. Launch JARVIS and download a model in **Settings → AI Model**. The default is
   `qwen3.5:4b`; Ollama must be running locally.

The first use of **Talk** downloads the English speech-recognition model. Online
text-to-speech requires an internet connection; choose **Offline Windows voice**
in settings to use Windows speech instead. The installer is unsigned, so Windows
SmartScreen may display a warning.

## Build the installer

The installer is built on Windows 2022 by the included GitHub Actions workflow.
To build locally, use Windows 10/11 x64 with Python 3.11, Inno Setup 6, and the
Microsoft WebView2 Runtime:

```bat
Build-JARVIS.cmd
```

The script installs the bounded major-version dependency ranges, packages the
application with PyInstaller, creates `release\JARVIS-Setup.exe`, and writes its
SHA-256 checksum to `release\SHA256SUMS.txt`.

## Supported commands

JARVIS can open applications, websites, and common folders; search the web; play
music through YouTube or Spotify; control volume and display brightness; open
Windows settings; create files and folders; remember and forget notes; and report
the time, battery, and system status. Closing applications, shutting down,
restarting, and sleeping require a confirmation.

Type a request in the input box or select **Talk** to dictate. The quick-action
buttons offer common commands. Chat uses the configured local Ollama model and
does not perform computer actions.

## Requirements and limitations

- Windows 10/11 x64, a microphone for voice input, and WebView2 Runtime.
- Ollama running at `http://127.0.0.1:11434` with enough memory for the selected
  model.
- Internet for initial speech-model download and online speech synthesis.

JARVIS does not include a wake word, general GUI clicking or typing, reminders,
weather, or bundled Ollama. User settings and memory are stored under
`%LOCALAPPDATA%\JARVIS`.
