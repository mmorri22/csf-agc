# Building the image

**Build.** `virtualagc.zip` is already in `docker/`. The same commands work in WSL on Windows and in Terminal on a Mac:

    cd image-build
    ./csf-build-image docker amd64     # Intel/AMD: Windows, older Macs
    ./csf-build-image docker arm64     # Apple processors: M1 and later

You can run both on one computer. The one that doesn't match its processor runs under emulation and can take an hour or more.

**Check** on each kind of computer, after building its image there:

    ../csf-run-docker --check

**Publish.** Both images have to be on the computer you publish from. You need a classic GitHub personal access token with the `write:packages` scope:

    docker login ghcr.io -u mmorri22
    ./csf-build-image push

The first time only, make the package public: on GitHub open **Packages**, then **csf-agc**, then **Package settings**, then **Change visibility**. The image carries a label that links it to the `csf-agc` repository.

**Test as a student,** without your login:

    docker logout ghcr.io
    cd ~
    git clone https://github.com/mmorri22/csf-agc.git student-test
    cd student-test
    ./csf-build-docker
    ./csf-run-docker --check

**Kept out of the repository** (see `.gitignore`): `docker/virtualagc.zip`, because students download the finished image and do not need it.

**What differs from the CSE machines**

- wxWidgets and Allegro come from Ubuntu packages. Your two source archives and `wxWidgets_install.sh` are not needed.
- `docker/csf-hooks.py` adds two test hooks to yaAGC. They do nothing unless a test script turns them on.
- The HTML source listings are left out to save about 400 MB, so the simulator's two Browse Source Code buttons do nothing. The `.agc` source files are all there, under `/opt/agc/Resources/source`.
