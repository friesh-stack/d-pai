import urllib.request,sys,re;sys.path.insert(0,'scripts');import seiten_bauen as s
for n,l,*_ in s.KANAELE:
    try:
        r=urllib.request.urlopen(f'https://www.youtube.com/oembed?url=https://www.youtube.com/playlist?list={l}&format=json',timeout=20).read().decode();print('OE',n,r[:200])
    except Exception as e: print('OE',n,e)
    try:
        x=urllib.request.urlopen(urllib.request.Request('https://www.youtube.com/channel/UC'+l[2:],headers={'User-Agent':'Mozilla/5.0','Accept-Language':'en'}),timeout=20).read().decode('utf8','replace')
        print('CH',n,re.search(r'og:description" content="([^"]{0,140})',x)[1],set(re.findall(r'(?:unitree|agibot|ubtrobot|bostondynamics|figure|1x|neura-robotics)\.(?:com|ai|tech)',x)))
    except Exception as e: print('CH',n,e)
