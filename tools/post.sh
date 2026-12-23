#!/bin/bash
# tools/post.sh "текст" имя1 "подпись" ... — пуш кадров и сообщение в чат
set -e; T="$1"; shift; git add -A; git commit -qm "${MSG:-Update game}

Co-Authored-By: Claude Code <noreply@anthropic.com>" || true; git push -q 2>/dev/null; S=$(git rev-parse HEAD)
{ echo "**🕹️ Программист:** $T"; echo; while [ $# -gt 0 ]; do echo "![${2}](https://raw.githubusercontent.com/omskoe1776-cmyk/sdasg565/$S/docs/shots/$1.jpg)"; echo; shift 2; done; } > /tmp/post.md
gh issue comment 1 --body-file /tmp/post.md
