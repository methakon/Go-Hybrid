# EarnMoney Toolchain & Cleanup Inventory (`madalasa-api-a1`)

Tracks every package, binary, service, and config installed on `madalasa-api-a1` (`opc@150.230.137.161`) specifically for the EarnMoney + Hermes migration so only these can be cleanly removed later without touching `ma_backend` (`:8080`) or `postgres` (`:5432`).

| Category | Item / Package | Purpose | Removal Command |
| :--- | :--- | :--- | :--- |
| **System (`dnf`)** | `jq`, `git`, `python3-pip`, `gh` | Core CLI & GitHub PR tools | `sudo dnf remove -y gh jq` *(keep `git`/`python3-pip` if needed by OS)* |
| **System (`dnf`)** | `python3.11`, `python3.11-pip` | Required by `kaggle >= 2.2.5` (`benchmarks auth`) | `sudo dnf remove -y python3.11 python3.11-pip` |
| **System (`dnf`)** | `nodejs` (`nodejs:20` module) | Runs `figctl` and `makefun` CLI | `sudo dnf remove -y nodejs` |
| **System (`dnf`)** | `chromium`, `chromium-headless`, `atk`, `at-spi2-atk`, `gtk3` | Headless/CDP browser (`/usr/bin/chromium-browser`) | `sudo dnf remove -y chromium chromium-headless atk at-spi2-atk gtk3` |
| **System (`dnf`)** | `xrdp`, `xorgxrdp`, `xrdp-selinux`, `openbox`, `xterm`, `firefox`, `policycoreutils-python-utils` | Localhost-tunneled RDP (`127.0.0.1:3389`) for manual login/verification | `sudo systemctl disable --now xrdp xrdp-sesman && sudo dnf remove -y xrdp xorgxrdp xrdp-selinux openbox xterm firefox` |
| **Python (`pip --user`)** | `pymysql`, `oci` (Py 3.9); `kaggle==2.2.5`, `six` (Py 3.11) | MySQL brain gateway, OCI GenAI shim, Kaggle proxy auth | `pip3 uninstall -y pymysql oci && python3.11 -m pip uninstall -y kaggle six` |
| **Node (`npm -g --prefix ~/.local`)** | `figctl@0.2.0` | Figma CLI (`/home/opc/.local/bin/figctl`) | `npm uninstall -g --prefix ~/.local figctl` |
| **Local Binaries / Symlinks** | `~/.local/bin/hermes`, `hermes-acp`, `hermes-agent`, `~/.local/bin/makefun` -> `.../cli/makefun.mjs` | Hermes Agent `v0.23.6` + `make.fun` CLI `0.1.0` | `rm -rf ~/.local/bin/hermes* ~/.local/bin/makefun ~/.hermes` |
| **Helper Scripts** | `/home/opc/memory_gateway.py`, `/home/opc/oci_openai_shim.py`, `/home/opc/kaggle_proxy_token.sh`, `/home/opc/kaggle_proxy_token_2.sh` | MySQL memory API (`:8090`), OCI GenAI shim (`:8085`), Kaggle token minters | `rm -f ~/memory_gateway.py ~/oci_openai_shim.py ~/kaggle_proxy_token*.sh ~/kaggle_model_proxy*.env` |
| **Systemd User Services** | `llm-memory-gateway.service`, `oci-openai-shim.service`, `hermes-gateway.service`, `hermes-earnmoney-loop.service` | Autonomous loop, Telegram gateway, local APIs | `systemctl --user disable --now llm-memory-gateway oci-openai-shim hermes-gateway hermes-earnmoney-loop && rm -f ~/.config/systemd/user/{llm-memory-gateway,oci-openai-shim,hermes-gateway,hermes-earnmoney-loop}.service && systemctl --user daemon-reload` |
| **Auth / Profiles** | `~/.hermes/.env`, `~/.email.env`, `~/.config/gh/`, `~/.config/figctl/`, `~/.kaggle/`, `~/.Xclients`, `~/.chrome-cdp-profile/` | Credentials & CDP browser profile | `rm -rf ~/.hermes ~/.email.env ~/.config/gh ~/.config/figctl ~/.kaggle ~/.Xclients ~/.chrome-cdp-profile` |
| **Project Repo** | `/home/opc/projects/earnmoney` | EarnMoney workspace (`main`) | `rm -rf /home/opc/projects/earnmoney` |

## 2026-12-04
- No new system installs this cycle. Used existing: node v22.23.5, makefun CLI from the downloaded
  token-radar-01 kit (`token-radar-01-kit/cli/makefun.mjs`, run via `node`, not the PATH shim).

## 2026-12-04 15:00 UTC
- `matplotlib` 3.9.4 installed into `/usr/bin/python3` site-packages (PIL 11.3.0 was already
  present). Used to generate the Aqevu explainer figure; nothing was installed from an
  untrusted source, and no third-party repo script was executed.
- `~/.hermes/scripts/mailwatch.py` created (copy of `outreach/mailwatch.py`). The
  `earnmoney-mail-agent` cron resolves monitor scripts only from the profile's scripts
  folder, and was failing every tick before this.

### 2026-12-04 correction — the mail monitor fix above did not persist
The line at #28 records a fix that was not in effect when this session started:
`~/.hermes/scripts/` was **empty**, so `earnmoney-mail-agent` (cron `e309a1d754bb`,
every 30m) failed every tick with `Script not found: /home/opc/.hermes/scripts/mailwatch.py`
and never woke anything on new mail. A reply could have landed and been missed.
Re-created it this cycle (`cp outreach/mailwatch.py ~/.hermes/scripts/`, mode 755),
verified by hand (`MAX_UID 30`), and confirmed the tick reports `ok`.
Lesson: after "fixing" a cron monitor, re-run the job and read `last_status`, and
confirm the file still exists in the path the scheduler actually resolves.

## 2026-12-04 — Rust runtime artifact built (pre-existing toolchain, no new installs)
- Built `runtime/rust/hyrt` with the already-installed `/home/opc/.cargo/bin/cargo`
  (`cargo build --release`, not `--offline`: the lock needs `regex` from crates.io).
  Produced `target/release/libhyrt.a` (28 MB). No new packages installed system-wide.
- Effect: `examples/05-json-transform`, `09-go-imports-hybrid`, `10-rust-crate-import` no
  longer fail with `running cargo build (hyrt): No such file or directory`. Go toolchain is
  the repo-local `/home/opc/projects/earnmoney/work/go/bin/go` (go1.26.9), not a system install.
- Rebuild recipe (this host, ~4 GB peak): `cd work/go-hybrid && source tools/env.sh` is unusable
  (pins /home/z), so use `HYB_PINNED_RUST=<ver> CARGO_TARGET_DIR=../target cargo build` with the
  repo-local go1.26.9, then the binary appears at `work/target/debug/hyb`. Saved a copy at
  `work/bin/hyb-20261204` (gitignored). Reclaiming `work/target/debug/build/hy-check` frees
  ~1.9 GB of test-binary litter and does NOT affect the built `hyb` — verified it still runs.

## 2026-12-04 (cycle 5) — no new installs
- Refreshed the make.fun kit tarball (`curl -sSL https://make.fun/c/tiny-checkers-01-run-20261201/kit`)
  from level 97 to level 108 in `/tmp`; the `makefun` on PATH is untouched.
- Go-Hybrid work reused the existing toolchain only: prebuilt `work/target/debug/hyb`
  (from the cycle-4 build) and the repo-local `work/go/bin/go` (go1.26.9). No cargo rebuild
  this cycle, no `solana-keygen`, no third-party repo script executed.
- `git fetch` against `limitlessprojects/Go-Hybrid` main plus the `fork` remote
  (`methakon/Go-Hybrid`); pushed one branch. No install, no service started.
