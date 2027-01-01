# Agentice Community

**Three chats are running. Which one needs you?**

A Linux editor built on [Zed](https://zed.dev/) for people who work with several coding agents at once. Failed actions and
requests for approval rise to **Needs you** at the top of the chat list. Jump to the chat, quote the line you mean and check
the Git diff before you reply. Your file stays in view.

![A conversation about tab focus beside the Rust file it describes](preview/hero.png)

[Watch 18 seconds of the editor](preview/Sessions.mp4) · [Try it in the browser](https://gyber.org/agentice/#community-editor) ·
[Download the Linux preview](https://github.com/GyberExperiments/agentice-community/releases)

## Try it without a model key

Download `Agentice-Community-Native.tar.zst` from [Releases](https://github.com/GyberExperiments/agentice-community/releases).
You need x86-64 Linux with glibc 2.35 or newer (Ubuntu 22.04, Debian 12, Fedora 36 or later), Python 3, `zstd` and a graphical session.

```sh
sha256sum -c Agentice-Community-Native.tar.zst.sha256
tar --zstd -xf Agentice-Community-Native.tar.zst
cd Agentice-Community-Native
./Try-demo.sh
```

1. If the editor asks about trust, review the bundled example and choose **Trust and Continue** for that example alone.
2. Press **Ctrl+K**, release, then press **0**. Check that the chat says **Offline Tour**.
3. Ask *What happens after a tab moves?* Then ask *What about the last tab?* Press ↑ in the empty composer to recall your
   last question.

The tour uses scripted replies. It does not read your project, run commands or call a model. The editor itself may use the
network and your system keyring. A fresh profile starts with an empty chat list. The recording shows example chats.

## Work on your own project

Run `./run.sh /path/to/project` and press **+** to choose an agent. Set up its provider first, and check what the provider
charges and keeps. **Review changes**, **Trace a failure** and **Find a missing test** fill in a draft that you edit before
sending.

| Press Ctrl+K, then | Action |
| --- | --- |
| 1 | Show or hide chats |
| 2 | Focus the agent panel |
| 3 | Review the changes the agent made |
| 4 | Zoom the active pane |
| 5 | View the Git diff, including your own edits |
| 6 | Go to the next item that needs you |

Select part of an answer and choose **Quote in Reply**. The moon or sun in the title bar switches between Graphite and Paper.

The launcher keeps its data in `~/.local/share/agentice-community`, apart from a stock Zed. To stop using the preview, close
it, keep any drafts you need and remove that directory.

## Known limits

- This is a preview for x86-64 Linux. Other systems are untested.
- It does not update itself. A new version is a new download.
- The editor does not restrict what an agent may run. Use projects you can restore.

## Build it from source

The repository holds our changes to Zed as [one patch](source/community.patch) over
[a pinned commit](source/UPSTREAM). Install Zed's
[Linux build prerequisites](https://zed.dev/docs/development/linux), Rust 1.97.1 and mold, then run:

```sh
./source/build.sh /path/to/new-build
```

The script fetches that one Zed commit, applies the patch, checks that our changes are present and builds `bin/editor`.
`./source/apply.sh NEW_DIRECTORY` stops before the build, which is enough to read the code.

A program built this way runs on systems as new as yours. The released one is built on Ubuntu 22.04 with
[source/Containerfile](source/Containerfile).

## Take part

A reproducible case where the wrong chat asks for your attention is a useful first contribution. So is a missing test.
[How to contribute](CONTRIBUTING.md) · [Report a vulnerability](SECURITY.md)

Nothing more is asked of a contributor. If you would like to work with the Gybernaty team, create a
[Unit Passport](https://decentralizedsocial.dev/unit-profile?src=github) and show your accepted contribution there. Members
vouch for people whose work they know, and that is how the rank of Dev is given. A contribution alone does not give a rank.

**Did this help you catch a change?** A star helps other developers find the project.

## Agentice Community and AENV

This repository is the free editor. Gybernaty develops AENV, a separate closed product for teams of agents.
[See the AENV demo](https://aenv.run/). Nothing here depends on it.

## License

The editor and our changes to it are licensed under [GPL-3.0-or-later](LICENSE). Zed's individual packages keep their own
licenses, including [Apache 2.0](source/LICENSE-APACHE). The licenses of the libraries
compiled into the editor are in [source/licenses.md](source/licenses.md). The themes and icons in `extension/` are under the
[MIT license](extension/LICENSE), and the file icons adapt [Phosphor Icons](extension/LICENSE-phosphor).

The Agentice name and the mark in `brand/` belong to Gybernaty LLC. Please use your own name and mark for a modified version.

Zed is a trademark of Zed Industries. Agentice is a modified version of Zed and is not affiliated with or endorsed by
Zed Industries. Built by [Gybernaty](https://gyber.org/).
