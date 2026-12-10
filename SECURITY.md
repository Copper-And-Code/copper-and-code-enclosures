# Security

## Reporting a vulnerability

Report it in private, by email to **copper.e.code@gmail.com**, not in a public issue. Say what
is affected, the commit or release, and how to reproduce it. This is a personal project kept by
one person, and there is no bounty.

## What is in scope

- The library `cc_enclosures` and its command line, which read the part files and write STEP,
  STL, 3MF and a manifest.
- The scripts in `logo/`, run by hand.

## What is not

- build123d, OpenCASCADE and the other projects the library is built on: report to them.
- The firmware of the boards: report it to
  [copper-and-code-mcu-boards](https://github.com/Copper-And-Code/copper-and-code-mcu-boards),
  at the same address.
- The physical safety of a printed case (heat, mains power): these cases are for low-voltage
  boards powered over USB-C.

## Supported versions

Only the latest commit of `main`.
