# burrow-php

Static PHP builds (CLI and FPM) for [Burrow](https://burrow-website-steel.vercel.app),
built with [static-php-cli](https://github.com/crazywhalecc/static-php-cli).

- PHP 8.1 – 8.5, newest patch release of each, for Linux x86_64 / aarch64 and macOS (Apple Silicon).
- Extensions: see [`extensions.txt`](extensions.txt). Compared with static-php's
  "common" builds this adds **intl**, **opcache** and **sodium**.
- Every build is smoke-tested (all extensions load, `intl` formats numbers,
  `php-fpm` starts) before it is published.

Files are in the [`builds` release](../../releases/tag/builds), with
`index.json` listing each file's size and SHA-256. Burrow downloads from there
by default and checks every file against `index.json`.

The workflow checks php.net every hour and builds any patch release that isn't
published yet, so security fixes ship within about an hour of php.net. When
nothing is new, only a short planning job runs. Before building, it checks the
PHP source tarball against the SHA-256 that php.net publishes for it. A failed
build is retried on the next hourly run, and the workflow keeps a
"PHP builds failing" issue open until it succeeds. You can also run it by hand
from the Actions tab, for some versions only or to force a rebuild.

## Valkey for macOS

Valkey has no official macOS builds, so the **Build Valkey (macOS)** workflow
compiles it from source (TLS off, system libraries only, checked with `otool`
and a start + `PING`) and publishes it to the [`valkey` release](../../releases/tag/valkey).
It runs hourly and builds the newest release on the 9.1 line when the release
lacks it, after checking the source against the SHA-256 in `valkey-io/valkey-hashes`.
A failed build is retried hourly and keeps a "Valkey (macOS) build failing" issue
open. Burrow pins the SHA-256 in its service catalog.
