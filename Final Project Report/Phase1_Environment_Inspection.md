# Phase 1 – Environment Inspection Log

Date: 2026-11-03 (inspected from inside the Ubuntu guest)

## Findings

| Item | Result |
|---|---|
| Guest OS | Ubuntu 22.04.5 LTS (jammy), kernel 6.8.0-138-generic, x86_64 |
| CPU / RAM | 4 vCPU, 19 GiB RAM, 2 GiB swap |
| Free disk | 7.5 GB free on / (24 GB disk, 68 % used) |
| Desktop session | GNOME Shell 42.9 on **Wayland** |
| Graphics | VMware SVGA II (vmwgfx driver) |
| ROS 2 | **Not installed** (`/opt/ros` absent) |
| Gazebo | **Not installed** (no `gz`, `gazebo`, `ign`) |
| Python | 3.10.12 (Pillow 9.0.1 present, pip not installed) |
| sudo | User is in the `sudo` group; sudo needs a password |
| Internet | Reachable (packages.ros.org responds) |
| Guest Additions | Only the in-kernel `vboxguest` module; `vboxsf` kernel module is available; `virtualbox-guest-utils` not installed |
| Shared folders | **None mounted** (`/media` empty, no vboxsf mounts) |
| Screenshot tools | None installed; GNOME D-Bus screenshot returns `AccessDenied: Screenshot is not allowed` (Wayland restriction) |
| Recording tools | None installed (no ffmpeg/OBS); gstreamer present |
| Report tools | LibreOffice present (HTML→PDF possible); pandoc absent |
| Other | git missing; curl present; zstd present |

## CAD model found inside the VM

`/home/vboxuser/Downloads/Harinath-ros.f3d` (1,028,434 bytes, Fusion 360 archive, zstd-compressed entries).

The embedded preview (`Previews/big.png`) shows:
- rectangular box chassis with "Harinath" engraved on the front face
- two large drive wheels on the left and right sides
- a cylindrical LiDAR housing on the top centre
- a small cube (camera) on the top front
- a caster visible under the chassis

No STL files exist inside the VM. The STL exports are on the Windows host at
`C:\Users\Dell\Downloads\ROS FInal Assignment\fushion-model`, which the guest cannot see yet.
