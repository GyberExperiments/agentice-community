# Build from source

The repository holds our changes to Zed as [one patch](../source/community.patch) over
[a pinned commit](../source/UPSTREAM). Install Zed's
[Linux build prerequisites](https://zed.dev/docs/development/linux), Rust 1.97.1 and mold, then run:

```sh
./source/build.sh /path/to/new-build
```

The script fetches that one Zed commit, applies the patch, checks that our changes are present and builds `bin/editor`.
`./source/apply.sh NEW_DIRECTORY` stops before the build, which is enough to read the code.

A program built this way runs on systems as new as yours. The released one is built on Ubuntu 22.04 with
[source/Containerfile](../source/Containerfile).
