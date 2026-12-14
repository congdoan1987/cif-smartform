import re,sys
src=sys.argv[1]; out=sys.argv[2]
s=open(src,encoding='utf-8').read()
scripts=re.findall(r'<script>(.*?)</script>',s,re.S)
main=max(scripts,key=len)
j=main.find('    const QREnc = (() =>')
open(out,'w').write(main[:j]+'\n;globalThis.__T={CardReader,VnFix,CardOCR,CardFind,toVietnameseTitleCase,toNameNoAccent,computeExpiry};\n')
