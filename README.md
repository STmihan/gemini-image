<img src=".claude-plugin/icon.jpg" alt="gemini-image icon" width="96" align="right">

# gemini-image

An [Agent Skill](https://agentskills.io) that lets your coding agent generate and edit images with Google Gemini image models (the Nano Banana family): concept art, character turnarounds for image-to-3D, textures, icons, UI art and references. It works in any agent that supports the open Agent Skills standard: Claude Code, OpenAI Codex, Google Antigravity, Gemini CLI, OpenCode, Cursor, GitHub Copilot and others.

The plugin icon was generated with this skill.

## Requirements

- [uv](https://docs.astral.sh/uv/getting-started/installation/). It installs Python and the `google-genai` package on the first run, so nothing else is needed.
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey), stored in the `GEMINI_API_KEY` environment variable:

  ```powershell
  [Environment]::SetEnvironmentVariable("GEMINI_API_KEY", "<your key>", "User")
  ```

  ```bash
  echo 'export GEMINI_API_KEY="<your key>"' >> ~/.zshrc
  ```

  Restart your agent afterwards so it sees the variable.

## Install

### Any agent (recommended)

The [`skills`](https://github.com/vercel-labs/skills) CLI installs into Claude Code, Codex, Antigravity, Gemini CLI, OpenCode, Cursor, Copilot and many more, and asks which agents to target:

```bash
npx skills add STmihan/gemini-image -g
```

Pick agents explicitly with `-a`, for example `npx skills add STmihan/gemini-image -g -a codex -a antigravity -a opencode`. Drop `-g` to install into the current project instead of your user folder.

### Claude Code plugin

```
/plugin marketplace add STmihan/gemini-image
/plugin install gemini-image@gemini-image
```

### Gemini CLI

```bash
gemini skills install https://github.com/STmihan/gemini-image
```

### Manual

Clone the repository into your agent's skills folder. The folder must be named `gemini-image`.

| Agent | User-wide folder | Project folder |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex | `~/.agents/skills/` | `.agents/skills/` |
| Google Antigravity | `~/.gemini/config/skills/` | `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` | `.agents/skills/` |
| OpenCode | `~/.config/opencode/skills/` | `.agents/skills/` |
| Cursor | `~/.cursor/skills/` | `.agents/skills/` |
| GitHub Copilot | `~/.copilot/skills/` | `.github/skills/` |

```bash
git clone https://github.com/STmihan/gemini-image ~/.agents/skills/gemini-image
```

## Usage

Ask your agent for an image in plain words, for example "generate a 2K 16:9 concept art of a desert outpost with Gemini" or "make a front view of this character for image-to-3D". The agent reads [SKILL.md](SKILL.md) and runs the bundled script. You can also run it yourself:

```bash
uv run --quiet scripts/gemini_image.py \
  --model gemini-nano-banana-3 --aspect 16:9 --size 2K \
  --out art/outpost.png \
  --prompt "Concept art of a desert outpost at dusk"
```

| Option | Values |
|---|---|
| `--model` | `gemini-nano-banana-3` (default choice), `gemini-3.1-flash-image`, `gemini-3.1-flash-lite-image`, `gemini-nano-banana-2.1`, `gemini-3-pro-image`, `gemini-2.5-flash-image` |
| `--aspect` | `1:1`, `2:3`, `3:2`, `3:4`, `4:3`, `4:5`, `5:4`, `9:16`, `16:9`, `21:9` |
| `--size` | `1K`, `2K`, `4K` (pixel area; `2K` at `16:9` is 2752×1536) |
| `--prompt` / `--prompt-file` | Prompt text, or a UTF-8 file with it |
| `--ref` | Reference image for editing or style matching; repeat for several |
| `--out` | Output path; the extension follows the returned image type |

Generation is billed to your Gemini API key. See [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing).

## License

[MIT](LICENSE)
