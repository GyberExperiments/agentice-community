# Contributing

Small, reproducible changes are the easiest to review. Use sample data in issues and tests.

1. Describe the problem in an issue: the steps, what happened and what you expected.
2. To change the launcher, the tour or the example, edit the files here and run the checks below.
3. To change the editor, run `./source/apply.sh ../editor`, edit the code there and regenerate `source/community.patch` with
   `git add -A && git diff --cached --binary HEAD` in that directory. Add a Rust test for a change in behaviour and run `../repository/source/test.sh`,
   with the path of your clone in place of `../repository`.

```sh
python3 -I tests/desktop_test.py
python3 -I tests/profile_test.py
python3 -I tests/tour_test.py
rustc --edition 2021 --test example/src/restore.rs -o /tmp/tab_check && /tmp/tab_check
```

In the pull request, say what you ran and what it printed. You keep the copyright to your work and license it under the
license of the part you change: GPL-3.0-or-later for the editor, MIT for `extension/`.

Problems that also exist in stock Zed belong in [Zed's repository](https://github.com/zed-industries/zed).

## Working with the Gybernaty team

Nothing more is asked of a contributor. If you would like to work with the team, create a
[Unit Passport](https://decentralizedsocial.dev/unit-profile?src=github) and show your accepted contribution there. Members
vouch for people whose work they know, and that is how the rank of Dev is given. A contribution alone does not give a rank.
