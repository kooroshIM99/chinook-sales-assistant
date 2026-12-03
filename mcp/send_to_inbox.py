"""Reset helper matching the course lab workflow."""

from __future__ import annotations

import argparse

from mail_store import reset


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--reset", action="store_true", help="restore the demo inbox and clear drafts"
    )
    args = parser.parse_args()
    if not args.reset:
        parser.error("Only --reset is supported in the mock lab")
    print(reset())


if __name__ == "__main__":
    main()
