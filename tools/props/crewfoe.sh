# the game may hold 512 files, so the foe pack rides at the end of crew.js: bash crewfoe.sh <skin folder>
cd "$1"; python3 - <<'P'
a=open('crew.js').read().split('\n/*foe*/\n')[0]; open('crew.js','w').write(a.rstrip('\n')+'\n/*foe*/\n'+open('foe.js').read())
P
rm foe.js; ls -la crew.js
