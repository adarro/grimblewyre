# Project GrimbleWyre

A Fire TV remote control bridge using the local HTTPS remote API (community documented), without requiring ADB, Bluetooth hardware, developer mode, or the Home Assistant App.

Gimble is a helpful troll that lives under your bridge.

The project landing page is published at [adarro.github.io/grimblewyre](https://adarro.github.io/grimblewyre/).

<img src="docs/images/grimble_large.jpg" alt="A Picture of Grimble, the Helpful troll" width="1000">

## What this contains

This is a parent repository for exploring and centralizing the following evolving components:
* [Initial Python Script](https://github.com/adarro/firetv-remote/tree/grimble/dev)  ([Fork of ejq17's firetv-remote](https://ejq17.github.io/firetv-remote/))
* [Async Python Fire TV client](https://github.com/adarro/grimblewyre-firetv) (also checked out here as the `firetv_client` submodule)
* Home Assistant App Harness (formerly known as Add-on)
* Home Assisatant Integration
* Lovelace Card (TBD)

Forks will should typically follow a `grimble/dev` branch where appropriate

Components will be added / removed as this project evolves.

This project's license is available in [LICENSE](LICENSE).

Licenses for submodules are available within their source repositories.

## Python client development

Initialize the client submodule and install its editable package with test dependencies:

```shell
git submodule update --init firetv_client
cd firetv_client
python -m pip install -e ".[test]"
```

See the client [development environment guide](firetv_client/README.md) for virtual-environment options and its [Podman test images](firetv_client/containers/README.md) for running isolated manager checks without installing extra environment managers on the host.

Nods:
[Grimble Children's Book](https://en.wikipedia.org/wiki/Grimble)