[Download compatibility release v1.0.3](https://github.com/TheNINJALLO/endstone-manhunt/releases/tag/v1.0.3).

> Compatibility update **1.0.3** targets **Endstone 0.11.16 / BDS 1.26.65.1**, protocol **2225**, Python **3.11+**. API level remains **0.11**. Keep configuration and player data when replacing the wheel. Earlier acceptance records below describe their original builds; current qualification is tracked in the workspace upgrade report.

<!-- endstone-professional-header:start -->
<p align="center">
  <img src="docs/assets/banner.svg" width="100%" alt="Endstone Manhunt &mdash; A simple Manhunt mini-game plugin for Endstone servers">
</p>

<p align="center">
  <a href="https://github.com/TheNINJALLO/endstone-manhunt/actions/workflows/wheel-release.yml"><img alt="Build" src="https://img.shields.io/github/actions/workflow/status/TheNINJALLO/endstone-manhunt/wheel-release.yml?branch=main&amp;style=for-the-badge&amp;logo=githubactions&amp;logoColor=white&amp;label=Build"></a>
  <a href="https://github.com/TheNINJALLO/endstone-manhunt/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/TheNINJALLO/endstone-manhunt?display_name=tag&amp;style=for-the-badge&amp;label=Release"></a>
</p>

<p align="center">
  <img alt="Endstone 0.11.16" src="https://img.shields.io/badge/Endstone-0.11.16-52b7a8?style=flat-square">
  <img alt="API 0.11" src="https://img.shields.io/badge/API-0.11-63b8ff?style=flat-square">
  <img alt="BDS 1.26.65.1" src="https://img.shields.io/badge/BDS-1.26.65.1-8b7dff?style=flat-square">
  <img alt="Python >=3.11" src="https://img.shields.io/badge/Python-%3E=3.11-3776AB?style=flat-square&amp;logo=python&amp;logoColor=white">
</p>

<p align="center">
  <strong>A simple Manhunt mini-game plugin for Endstone servers.</strong>
</p>

<p align="center">
  <a href="#what-it-does">What it does</a> &bull;
  <a href="#how-to-use">How to use</a> &bull;
  <a href="#commands-and-permissions">Commands</a> &bull;
  <a href="#install">Install</a> &bull;
  <a href="https://github.com/TheNINJALLO/endstone-manhunt/releases">Releases</a>
</p>

## Overview

A simple Manhunt mini-game plugin for Endstone servers. This release is aligned with Endstone 0.11.14 and Minecraft Bedrock Dedicated Server 1.26.52.3, and is distributed as a Python wheel for direct installation in an Endstone server.

## What it does

- Runs a one-runner-versus-hunters Manhunt session for all online players.
- Gives hunters tracking compasses and updates the runner's tracked location every second.
- Handles death, respawn, start, stop, and cleanup for the match lifecycle.

## How to use

1. Choose an online runner with `/manhunt setrunner <player>`.
2. Run `/manhunt start`; every other online player becomes a hunter and receives a compass.
3. Run `/manhunt stop` when the round ends so tracking tasks and match state are cleaned up.

## Commands and permissions

| Command / usage | What it does | Access |
|---|---|---|
| `/manhunt setrunner <player_name: str>`<br>`/manhunt start`<br>`/manhunt stop` | Manhunt game management | `manhunt.admin` |

## Compatibility

| Component | Supported version |
|---|---|
| Endstone | `0.11.14` |
| Endstone API | `0.11` |
| Bedrock Dedicated Server | `1.26.52.3` |
| Python | `>=3.11` |
| Plugin release | `v1.0.2` |

## Install

Download the wheel from the matching GitHub release:

```bash
gh release download v1.0.3 --repo TheNINJALLO/endstone-manhunt --pattern "*.whl"
```

Copy the downloaded wheel into the server's `plugins/` directory, remove any older wheel for the same plugin, and restart Endstone.

> [!IMPORTANT]
> Use Endstone `0.11.14` with BDS `1.26.52.3`. Back up worlds and plugin data before upgrading a production server.

## Configuration and secrets

Runtime databases, logs, local `.env` files, server directories, and root `config.toml` files are excluded from source releases. When an example configuration is provided, copy it locally and keep live tokens, passwords, webhook URLs, and server identifiers out of Git.

## Release automation

Every `v*` tag runs [the wheel release workflow](.github/workflows/wheel-release.yml), builds the package in a clean GitHub runner, stores the wheel as a workflow artifact, and attaches it to the matching GitHub release.
<!-- endstone-professional-header:end -->
