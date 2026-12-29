<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![LibreVentoy: a Ventoy you can rebuild and check](assets/banner.svg)

# LibreVentoy

**A Ventoy you can rebuild and check.**

[Ventoy](https://github.com/ventoy/Ventoy) turns a USB stick into a boot menu
for your ISO files. It ships with prebuilt binaries that run before your
operating system does. LibreVentoy is my fork. I'm rebuilding those binaries
from source, checking the ones I can't rebuild against the people who made
them, and leaving out the rest. It isn't a criticism of Ventoy, and I have no
evidence that anything in it is bad.

> **There's no LibreVentoy release to install yet.** The only download so far is
> [`ventoy-verify`](https://github.com/tilas01/LibreVentoy/releases/tag/verify-v0.1.0),
> my checking tool. If you need a working stick today, use upstream Ventoy.

The website has a map of every file:
[tilas01.github.io/LibreVentoy](https://tilas01.github.io/LibreVentoy/)

## Where it stands

I track 227 prebuilt files. Each one is in
[`blob-sources.tsv`](tools/build/blob-sources.tsv) with its SHA-256, and I
haven't finished building or checking any of them yet.

| Files | State today |
|---:|---|
| 153 | Ventoy documents how to build these. I still have to build each one twice and compare the results. |
| 59 | Someone else's binaries, such as BusyBox and kernel modules. I'll ship my own builds, made from their source. |
| 8 | They only work with their maker's signature. All 8 match the makers' own downloads by SHA-256. I haven't checked the signatures yet. |
| 6 | Removed, because they were closed source or impossible to trace. |
| 1 | A placeholder from OpenWrt that holds 12 digits and no code. |

**The checked build** has been running in GitHub Actions since 28 December 2026.
Each run builds everything twice, and no finished run has given me two matching
copies yet. The last difference I know of was in the boot archives inside
`ventoy.disk.img`. I've pushed a fix for it that still has to prove itself in a
full run. The results are private drafts. They also still contain two downloads
that aren't on my list: 7-Zip for Windows, and parts of Porteus Kiosk in the
LiveCD.

**The libre build** isn't finished. My first draft of it still had 105 of
upstream's prebuilt files inside, so I can't call it source only yet.

**Following upstream** half works. A job looks for new Ventoy commits every
thirty minutes and merges them. The rebuild that should follow each merge fails,
because it's missing some of its compilers.

## Two builds in every release

Once releases start, each one will have both. The libre build is compiled from
source and contains nothing else. The checked build adds the 8 files that only
work with their maker's signature.

This is what I plan for each build to support:

| Feature | Libre | Checked | Why |
|---|---|---|---|
| 64-bit UEFI Secure Boot | No | Yes | The first boot file needs Microsoft's signature, and a rebuild loses it. |
| ImDisk, for some Windows ISO and VHD boot modes | No | Yes | Windows only loads the driver with its author's signature. |
| Windows PE ISOs on legacy BIOS | Later | Later | I removed Microsoft's boot manager. I plan to load it from your own ISO, and that code isn't written yet. |
| 32-bit UEFI Secure Boot | No | No | I couldn't trace those files to any source. |
| Kerio appliance ISOs | No | No | Kerio doesn't publish its kernel config, so I can't rebuild the module. |

The libre build will also leave out Ventoy's LiveCD and DragonFly BSD support
until I've rebuilt them from source.

Two things on that list are further away than they look:

- **Secure Boot doesn't work in my drafts.** They don't sign their own boot
  files yet, and the certificate on the stick is still Ventoy's.
- **32-bit UEFI machines** won't start from a stick made with Secure Boot
  support on, which is the default setting.

## Who you'd be trusting

This only matters for the checked build. I compared the 8 files with the makers'
downloads on 23 December 2026, and every byte matched.

- **Rocky Linux** makes the Secure Boot shim, which Microsoft signed, and
  MokManager, which Rocky signed itself.
- **Olof Lagerkvist, LTR Data** makes ImDisk 2.0.10, a Windows driver. Six of
  the files come from there.

They're in this repository today, as upstream ships them. The plan is to
download them from their makers during the build and never commit them.
[`docs/TRUST.md`](docs/TRUST.md) has the details for each file.

## How a release will be made

1. **Build twice.** GitHub Actions compiles every file twice, in two different
   folders, with pinned tools.
2. **Compare.** If the two results differ by one byte, that file fails.
3. **Fetch and check.** For the checked build, the job downloads the maker files
   and tests their hashes and signatures.
4. **Sign at home.** I sign the list of hashes on my own computer, so the key
   for new releases never goes on GitHub.

Each release stays a draft until I've checked it, because I can't change it once
it's out. [`docs/RELEASING.md`](docs/RELEASING.md) has the steps.

## What you can check today

Count the binaries yourself, with git and Python 3:

```bash
git clone https://github.com/tilas01/LibreVentoy
cd LibreVentoy
python3 tools/inventory/inventory.py --print-counts
```

This counts executables only, so it says 196. My list of 227 also has the
archives and disk images, plus the 6 files I removed.

Build the checking tool, with Rust:

```bash
cd tools/ventoy-verify
cargo build --release --locked
./target/release/ventoy-verify --help
```

For a window instead of a terminal, run this in the same folder:

```bash
cargo build --release --locked -p ventoy-verify-gui
./target/release/ventoy-verify-gui
```

The tool takes exactly one key file. `gpg --verify` accepts any key you've ever
imported, which is easy to miss. [`docs/VERIFYING.md`](docs/VERIFYING.md)
explains its output and each way a check can fail.

## What this can't prove

- **That the source is safe.** A matching build shows a binary came from its
  source. I haven't audited Ventoy's C code.
- **That the compiler is honest.** Three of the seven toolchains I pin are
  prebuilt, and a backdoored compiler would add the same backdoor every time.
- **That GitHub is safe.** The builds run on its servers. Signing on my own
  computer limits the damage a break-in could do, but doesn't rule one out.
- **That upstream's changes are good.** The job that merges Ventoy's commits
  stops on any new binary I haven't accounted for, but nobody reads every source
  change first.

The [white paper](docs/WHITEPAPER.md) has the full threat model.

## My signing keys

| What it signed | Fingerprint | Compare it with |
|---|---|---|
| The `ventoy-verify` v0.1.0 download | `4E5F DAEA DF0E 4EB5 749F  7AB1 4FFA 1EB9 69BE 7BBD` | [`docs/SIGNING.md`](docs/SIGNING.md) |
| My commits | `2F7D B931 4196 855C A494  57E5 27C0 C250 44CC EC81` | my [keys on GitHub](https://github.com/tilas01.gpg) |

A key that sits next to the file it signed doesn't prove much by itself. I'll
name the key for LibreVentoy releases here before I sign the first one.

## Documentation

Some of these pages still use the old name, Ventoy-Reproducible, or describe the
finished pipeline as if it were running. Where one disagrees with this page, go
by this page.

- [`docs/TRUST.md`](docs/TRUST.md): what the libre build gives up, and every maker the checked build trusts
- [`docs/BLOBS.md`](docs/BLOBS.md): the binaries that are left, and what I can do about each one
- [`docs/BUILDS.md`](docs/BUILDS.md): the two builds, and where every file comes from
- [`docs/REPRODUCIBLE_BUILDS.md`](docs/REPRODUCIBLE_BUILDS.md): what makes a build differ, and how I pin it
- [`docs/SECURE_BOOT.md`](docs/SECURE_BOOT.md): how Secure Boot is meant to work, step by step
- [`docs/VERIFYING.md`](docs/VERIFYING.md): checking a release by hand or with `ventoy-verify`
- [`docs/UPSTREAM_SYNC.md`](docs/UPSTREAM_SYNC.md): how I stay level with Ventoy
- [`docs/SIGNING.md`](docs/SIGNING.md): the key that signed `ventoy-verify`
- [`docs/RELEASING.md`](docs/RELEASING.md): draft first, then publish

## Credits

Ventoy is written and maintained by **longpanda** and its contributors, and all
of the actual functionality is their work. I've added a build pipeline, a
verifier and documentation around it, and I don't claim any credit for Ventoy
itself.

I maintain this fork and hold the copyright in what I've added. I wrote a lot
of it with help from Claude, Anthropic's AI assistant, and I review, build and
test every change before it goes in.

## Licence

**GPL-3.0-or-later.** See [`COPYING`](COPYING). Please read the
[legal notice](legal-policies/NOTICE.md) too. It covers the warranty, what this
project does and doesn't prove, and the third-party files.

Ventoy's own source files carry the wording "either version 3 of the License,
or (at your option) any later version", so distributing this fork under
GPL-3.0-or-later is permitted by the licence upstream chose. The material this
fork adds is under the same terms.

The maker files are each under their own licence and belong to their own
projects.
