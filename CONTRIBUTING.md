# Contributing to copper-and-code-enclosures

Thank you for your interest. This is a personal project, kept by one person: answers may take some
days, and not every proposal will be taken.

## Reporting a problem

Open an issue. Say:

- the case (wall or desk) and the layout you built (`wall_v13_logo`, `desk_v13_logo`, ...), or
  the files of a release you printed;
- the commit or the release;
- the printer, the material and the slicer settings that matter (layer height, nozzle);
- what did not fit or print well, and what you measured, with the instrument;
- a photo if it helps to understand the part. A photo explains, it does not give a dimension.

A problem of the boards' firmware belongs to
[copper-and-code-mcu-boards](https://github.com/Copper-And-Code/copper-and-code-mcu-boards).

A security problem is not reported in an issue: see [SECURITY.md](SECURITY.md).

## Building and testing

```bash
uv sync
uv run pytest
uv run python -m cc_enclosures build <layout> --out build/
```

Each build runs its checks and writes them into `manifest.json`; a part is ready to print only
when they all pass. Before a pull request:

- run `uv run pytest`;
- build every layout your change touches, and say how many checks passed;
- for a change of geometry, look at the parts (front, back, side and a section) and say what
  changed, with its measure.

## Pull requests

- One change per pull request, with a description of what it changes, why, and how you checked
  it.
- Code, comments, commit messages and documents in English.
- **No invented dimension.** Every number in a part file is measured (who, when, with which
  instrument) or taken from a datasheet (which one). An unknown value stays `None`: the build
  refuses and names it. A reading given as approximate says so.
- No drawing, STEP or STL of a manufacturer is added to the repository.
- What you write in a document is what you checked: a claim that was not verified stays out, or
  says that it was not verified.
- The code is MIT ([LICENSE](LICENSE)); the models and the part data are CC BY 4.0
  ([LICENSE-models](LICENSE-models)). A contribution is accepted under the license of the files
  it changes. The Copper and Code name, logo and wordmark are under neither, and stay the
  author's.

## Contributions written with an AI assistant

They are welcome: most of this repository was written by AI agents under the author's direction
(the commits say so with `Co-Authored-By`). Say so in the pull request, with the tool you used,
and read and test what you submit as if you had written it yourself: you answer for it.

## Code of conduct

This project follows the [Contributor Covenant](CODE_OF_CONDUCT.md).
