# Project GrimbleWyre

A Fire TV remote control bridge using the local HTTPS remote API (community documented), without requiring ADB, Bluetooth hardware, developer mode, or the Home Assistant App.

Gimble is a helpful troll that lives under your bridge.

The project landing page is published at [truthencode.github.io/grimblewyre](https://truthencode.github.io/grimblewyre/).

<img src="docs/images/grimble_large.jpg" alt="A Picture of Grimble, the Helpful troll" width="1000">

## What this contains

This is a parent repository for exploring and centralizing the following evolving components:
* [Initial Python Script](https://github.com/adarro/firetv-remote/tree/grimble/dev)  ([Fork of ejq17's firetv-remote](https://ejq17.github.io/firetv-remote/))
* [Async Python Fire TV client](https://github.com/truthencode/grimblewyre-firetv) (also checked out here as the `firetv_client` submodule)
* Home Assistant App Harness (formerly known as Add-on)
* Home Assisatant Integration
* Lovelace Card (TBD)

Forks will should typically follow a `grimble/dev` branch where appropriate

Components will be added / removed as this project evolves.

This project's license is available in [LICENSE](LICENSE).

Licenses for submodules are available within their source repositories.

Nods:
[Grimble Children's Book](https://en.wikipedia.org/wiki/Grimble)