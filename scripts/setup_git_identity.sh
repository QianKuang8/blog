#!/bin/sh
# Use one commit identity in this repository and, where present, in blog-pdfs and blog-sources.
set -eu

repo_root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
for repo in "$repo_root" "$repo_root/static/pdfs" "$repo_root/sources/archive"; do
    [ -e "$repo/.git" ] || continue
    git -C "$repo" config --local user.name QianKuang8
    git -C "$repo" config --local user.email 71264725+QianKuang8@users.noreply.github.com
    git -C "$repo" config --local user.useConfigOnly true
    echo "$repo"
    git -C "$repo" var GIT_AUTHOR_IDENT
    git -C "$repo" var GIT_COMMITTER_IDENT
done
