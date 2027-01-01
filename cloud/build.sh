#!/bin/bash
# puts the site together in cloud/public: the testers' bundle (no maker's panel) and the owner's bundle, both minified
set -e
cd "$(dirname "$0")"; SRC=..; B=build.py; [ -f ../tools/build.py ] && B=../tools/build.py; [ -f "$B" ] || B="$BUILD_PY"
rm -rf public .own; mkdir -p public/js/mech/swift .own
python3 "$B" $SRC public --public; python3 "$B" $SRC .own
npx esbuild public/js/game.js --minify --legal-comments=none --charset=utf8 --allow-overwrite --outfile=public/js/game.js --log-level=warning
npx esbuild .own/js/game.js --minify --legal-comments=none --charset=utf8 --outfile=public/js/game-owner.js --log-level=warning
rm -rf .own; cp -r $SRC/geo $SRC/skin public/; cp $SRC/js/mech/swift/gutpack.js $SRC/js/mech/swift/sheet.js public/js/mech/swift/; cp me.js public/me.js
python3 - <<'P'
p='public/index.html'; h=open(p).read(); a='<script type="module">\n'; assert h.count(a)==1
h=h.replace(a,'<script src="me.js"></script>\n'+a); b="window.THREE = {"; assert h.count(b)==1
h=h.replace(b,'await window.CLOUD;\n'+b); open(p,'w').write(h)
P
# which commit this is: public, so a deploy can be checked from outside without signing in
# git first: a build retried from the dashboard puts the branch name in WORKERS_CI_COMMIT_SHA
(git rev-parse HEAD 2>/dev/null || echo "${WORKERS_CI_COMMIT_SHA:-unknown}") > public/geo/build.txt
