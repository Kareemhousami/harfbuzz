import re
k=0
for l in open('build/meson-logs/testlog.txt',errors='replace'):
    m=re.match(r'^(?:# )?((?:Test: |not ok |[-+] ).*)',l.rstrip())
    if m and 'checkSum' not in l and k<500: print(m.group(1)[:260].replace('/home/runner/work/harfbuzz/harfbuzz/test/subset/data/','')); k+=1
