# Install and render your first video

Try the bundled binary search example first. It includes an approved storyboard, four Manim scenes,
and a [finished video](../projects/binary-search/out/binary-search.mp4). You can render it without
a model account, API key, or LaTeX install.

## 1. Clone and install

Install Git and [uv](https://docs.astral.sh/uv/getting-started/installation/), then open a terminal.

```sh
git clone https://github.com/raguram-venkat/manim-studio.git
cd manim-studio
```

### Ubuntu, Debian, or Windows with WSL2

For WSL2, run `wsl --install` from PowerShell first and follow the Linux steps inside Ubuntu.
Clone inside the Linux home directory for faster rendering.

```sh
sudo apt-get update
sudo apt-get install -y ffmpeg libcairo2-dev libpango1.0-dev pkg-config build-essential fonts-dejavu
```

### macOS

Install [Homebrew](https://brew.sh/) and run:

```sh
brew install ffmpeg cairo pango pkgconf
brew install --cask font-dejavu
```

### Native Windows

From PowerShell, install FFmpeg with `winget install --id Gyan.FFmpeg -e`. Reopen PowerShell
so `ffmpeg` and `ffprobe` are on PATH. Install DejaVu Sans and DejaVu Sans Mono from the
[DejaVu fonts releases](https://github.com/dejavu-fonts/dejavu-fonts/releases).
Use x64 Python 3.12. WSL2 is the documented route for the full optional Linux toolchain.

### Create the Python environment on any platform

Run these from the clone. Use `uv run` to run commands without activating the environment.

```sh
uv venv --python 3.12
uv pip install -e .
uv run --no-project studio doctor
```

`doctor` checks for Manim, FFmpeg, FFprobe, and the theme fonts. Warnings for LaTeX and
voice engines are expected on a minimal install.

## 2. Render the included project

The example uses Kokoro for spoken narration. For a captions-only first run, edit
`projects/binary-search/storyboard.yaml` and change `engine: kokoro` to `engine: none` and
set `speed: 1.35` in the same voice block to match the example’s timing. To keep spoken narration, install the extra and download the model files (about 120 MB):

```sh
uv pip install -e ".[voice]"
uv run --no-project studio fetch-voice
```

Then check, render, stitch and open the review page:

```sh
uv run --no-project studio check binary-search
uv run --no-project studio render binary-search
uv run --no-project studio stitch binary-search
uv run --no-project studio review binary-search --serve
```

The commands print the output paths. With default settings, the MP4 and SRT are in
`projects/binary-search/out/`. The last command starts a local review server. Stop it with
Ctrl+C. See the [review tour](REVIEW_TOUR.md) for how to mark a range and leave a note.

## 3. Make your own video

1. Run `uv run --no-project studio new my-video` and fill in `projects/my-video/script.md`.
2. Ask your coding agent to draft the storyboard for `my-video` using [AGENTS.md](../AGENTS.md).
   Review the result and set `status: approved` yourself.
3. Ask the agent to build and check the scenes, then render and stitch them. You can also
   write scenes yourself and run the commands from step 2 with your project slug.
4. Review the result with `studio review my-video --serve`. Notes are saved to `review.yaml`.
   Ask the agent to revise those notes, then stitch the updated video.

For a captions-only project, set `format.voice.engine: none` in its storyboard. For equations,
install LaTeX and `dvisvgm` before enabling `format.latex`. The [setup reference](SETUP.md) covers
optional dependencies, Claude Code, and cloud workflows. The [example config](../.env.example)
shows how to move large outputs outside the clone.
