import re
src = open("mini_search.py").read()
src = re.sub(r'SEARX\s*=\s*["\'][^"\']*["\']',
             'SEARX = "https://agents-las-recognised-halifax.trycloudflare.com/search"',
             src)
open("mini_search.py", "w").write(src)
print("SEARX now:", re.search(r'SEARX\s*=\s*["\'][^"\']*["\']', src).group(0))
