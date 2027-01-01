<h1><img src="brand/icon.svg" alt="" width="36" align="top"> Agentice Community</h1>

**Three chats are running. Which one needs you?**

A Linux editor built on [Zed](https://zed.dev/) for people who work with several coding agents at once. Chats that failed or
wait for your approval move to the top of the list, and **Ctrl+K, 6** opens the next one.

![Three chats are running. One fails and one asks for approval, and both move to the top under "Needs you". Ctrl+K, 6 opens the chat that waits, Alt+Shift+A allows the edit, Ctrl+K, 3 shows the change.](preview/needs-you.gif)

<sub>Recorded in the editor with scripted agents, the same ones you get in the tour below. [As video](https://github.com/GyberExperiments/agentice-community/blob/main/preview/needs-you.mp4)</sub>

## Install

```sh
curl -fsSL https://raw.githubusercontent.com/GyberExperiments/agentice-community/main/install.sh | sh
```

For x86-64 Linux with glibc 2.35 or newer: Ubuntu 22.04, Debian 12, Fedora 36 or later. It needs Python 3 and `zstd`, checks the
download against a fixed SHA-256, and writes only to your home directory. [Read the script](install.sh) first if you like,
or take the archive from [Releases](https://github.com/GyberExperiments/agentice-community/releases).

To remove the program and keep your chats, add `-s -- --uninstall` to the end of the same command.

## Try it without a model key

```sh
agentice-community --tour
```

If the shell cannot find the command, use the full path that the installer printed.

The editor asks whether you trust the bundled example; choose **Trust and Continue**. Then press **Ctrl+K**, release, press
**0** to start a chat, and send one of these. Use a new chat for each.

| Send | What the chat does |
| --- | --- |
| `Explain the swap` | keeps writing for about a minute |
| `Add the missing test` | asks before it edits the example |
| `Check the closed tab` | fails on purpose |

Now press **Ctrl+K**, then **6**. The replies are scripted: the tour calls no model, runs no commands and edits only its own
copy of the example.

## What it adds to Zed

### Waiting and failed chats come first

The top of the sidebar counts what is running and lists up to three chats that need you: first requests for approval, then
failures, then finished replies you have not read.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="preview/ask-light.webp">
  <img alt="The sidebar shows 1 running and Needs you 2. The open chat proposes a test and waits for Allow or Reject." src="preview/ask-dark.webp" width="760">
</picture>

### The code stays next to the chat

Chats, the conversation and your file share one window. **Ctrl+K, 3** shows what the agent changed, and **Ctrl+K, 5** shows
the whole Git diff, including your own edits.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="preview/review-light.webp">
  <img alt="The chat on the left, the five added lines on the right with Keep and Reject." src="preview/review-dark.webp">
</picture>

### Answer one line of a long reply

Select the line and choose **Quote in Reply**. In an empty message box, ↑ brings back your last question.

## Use it on your project

```sh
agentice-community /path/to/project
```

Press **+** to choose an agent. Set up its provider first, and check what that provider charges and stores.

| Press Ctrl+K, then | Action |
| --- | --- |
| 1 | Show or hide chats |
| 2 | Go to the message box |
| 3 | Review the agent's changes |
| 4 | Zoom the active pane |
| 5 | Open the Git diff |
| 6 | Go to the next chat that needs you |

Chats and settings live in `~/.local/share/agentice-community`, apart from a stock Zed.

## Before you choose it

- It is a preview, and it runs on x86-64 Linux only. On macOS, look at [cmux](https://github.com/manaflow-ai/cmux).
- It does not isolate agents from each other or limit what they may run. If you want each agent in its own Git worktree,
  [Emdash](https://github.com/generalaction/emdash) and [Claude Squad](https://github.com/smtg-ai/claude-squad) do that.
- It does not update itself. Run the install command again to get a new version.

## Contribute

The most useful report is a case where the wrong chat asked for your attention.
[Open an issue](https://github.com/GyberExperiments/agentice-community/issues/new/choose), read
[how to contribute](CONTRIBUTING.md) or [build the editor from source](docs/build.md). Report vulnerabilities
[privately](SECURITY.md).

If it caught something you would have missed, a star helps other people find it.

## License

The editor and our changes to it are [GPL-3.0-or-later](LICENSE). Themes and icons in `extension/` are
[MIT](extension/LICENSE). [Other licenses and trademarks](docs/licenses.md).

Made by [Gybernaty](https://gyber.org/), which also develops [AENV](https://aenv.run/), a separate closed product for teams of
agents. This editor does not depend on it. Agentice is a modified version of Zed and is not affiliated with or endorsed by Zed Industries.
