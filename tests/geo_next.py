import json,sys
a,b=int(sys.argv[1]),int(sys.argv[2]);m,g=json.load(open('/tmp/pub.json'));g=g[a:b]
print(sum(x[0] for x in g));print(json.dumps([{"as":x[1],"path":"/home/user/haetae/"+x[1]} for x in g],separators=(',',':')))
