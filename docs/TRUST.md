<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Who you trust, and what the libre build gives up

## Two builds

**Libre** is compiled here from source and contains nothing else.
**Checked** is the libre build plus a short list of vendor files that can't be
rebuilt in any useful way. They're downloaded from the maker while the build
runs, checked by full SHA-256 and the maker's signature, and never committed.

Where things stand today: no release of either build exists yet, and the
vendor files below are still in the repository, as upstream ships them.
Moving them to a check at build time is part of the release work that's next.

## What the libre build can't do

| Missing in libre | Why | Checked build |
|---|---|---|
| 64-bit UEFI Secure Boot | The shim only works with Microsoft's signature, and a rebuild loses it. | Uses Rocky Linux's Microsoft-signed shim and MokManager. |
| ImDisk on Windows (used for some Windows ISO and VHD boot modes) | Windows only loads drivers that carry the author's Authenticode signature. | Uses ImDisk 2.0.10 as signed by its author. |
| WinPE ISOs on legacy BIOS | Microsoft's bootmgr is closed source. | Not included either. Both builds will load bootmgr from inside your own Windows ISO once that code exists. |
| 32-bit UEFI Secure Boot | The Super-UEFIinSecureBoot-Disk files have no traceable source. | Dropped from both builds. |
| Booting Kerio appliance ISOs | Kerio's kernel config isn't public, so its dm-mod module can't be rebuilt. | Dropped from both builds. |

## Who you trust in the checked build

| File | Maker | Official source | Checked how | Current status |
|---|---|---|---|---|
| `BOOTX64.EFI`, `mmx64.efi` | Rocky Linux (Rocky Enterprise Software Foundation), signed by Microsoft | https://download.rockylinux.org/pub/rocky/9/BaseOS/x86_64/os/Packages/s/ (shim-x64 RPM) | RPM GPG signature from Rocky's key, plus the Microsoft UEFI signature, plus SHA-256 | **SHA-256 matches** `shim-x64-16.1-2.el9.x86_64.rpm` from Rocky's mirror (checked 23 December 2026). RPM GPG and Microsoft signature checks are still to do. |
| ImDisk 2.0.10 (6 files) | Olof Lagerkvist / LTR Data | http://static.ltr-data.se/files/imdiskinst_2.0.10.exe | SHA-256 against the installer's contents plus Authenticode signature | **SHA-256 matches** all 6 files inside `imdiskinst_2.0.10.exe` from LTR Data (checked 23 December 2026). Authenticode check is still to do. |

All 8 vendor files in the tree are byte-identical to the makers' own downloads.
The signature checks (Rocky's RPM key, Microsoft's UEFI signature, ImDisk's
Authenticode) aren't done yet. Until they are, treat these files as
hash-matched but not signature-verified.

Everything else, including BusyBox, smallz4cat, memdisk, ntfs-3g, the LiveCD
kernel and the vtloopex modules, is either built here from source or will
be. Libre doesn't trust any vendor for those. The plan in docs/BLOBS.md lists
what's built today and what's still pending.
