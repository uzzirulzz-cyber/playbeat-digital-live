import re

src = open('/home/z/my-project/pbwork/worker.final.js').read()
i = src.find('var ACCOUNT_PAGE_TEMPLATE')
if i < 0:
    print('ACCOUNT_PAGE_TEMPLATE not found')
    raise SystemExit
# The template string ends at the first occurrence of \n";  after start
j = src.find('\n";', i)
seg = src[i:j]
hits = [(m.start(), seg[max(0, m.start()-70):m.start()+70].replace('\n', ' '))
        for m in re.finditer(r'admin', seg, re.I)]
print('segment length:', len(seg))
print('total admin refs inside ACCOUNT_PAGE_TEMPLATE:', len(hits))
for pos, ctx in hits[:15]:
    print('---', ctx)
