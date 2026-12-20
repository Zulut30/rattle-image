#!/usr/bin/env python3
"""Link this checkout's skills without replacing unrelated user files."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
NAMES = ('rattle-upscale', 'rattle-art-cuts', 'rattle-media')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, default=Path.home()/'.agents/skills',
                        help='skill directory (default ~/.agents/skills)')
    parser.add_argument('--remove', action='store_true', help='remove only links to this checkout')
    args = parser.parse_args()
    directory = args.directory.expanduser().absolute()
    jobs = []
    for name in NAMES:
        source = ROOT/'skills'/name
        dest = directory/name
        linked = dest.is_symlink() and dest.resolve() == source
        if args.remove:
            if linked:
                jobs.append((source,dest))
            continue
        if not (source/'SKILL.md').is_file():
            sys.exit(f'Missing skill at {source}')
        if linked:
            print(f'Already linked {dest}')
        elif dest.is_symlink() or dest.exists():
            sys.exit(f'Existing path left unchanged: {dest}')
        else:
            jobs.append((source,dest))
    if not args.remove:
        directory.mkdir(parents=True,exist_ok=True)
    for source,dest in jobs:
        if args.remove:
            dest.unlink()
            print(f'Removed {dest}')
        else:
            dest.symlink_to(source, target_is_directory=True)
            print(f'Linked {dest}')
    if not args.remove:
        print('Keep the checkout in place. Check the runtime with python3 scripts/art.py assets/gallery/art/panda.png')


if __name__ == '__main__':
    main()
