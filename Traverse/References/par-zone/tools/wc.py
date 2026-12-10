import json,subprocess,time,urllib.parse,sys
UA='msm-refs-par-zone/1.0 (https://github.com/bdubois-builds/mont-saint-michel-3d; reference research)'
def api(**kw):
    q=urllib.parse.urlencode(dict(format='json',**kw))
    for i in range(5):
        o=subprocess.run(['curl','-sS','-m','40','-A',UA,'https://commons.wikimedia.org/w/api.php?'+q],capture_output=True,text=True).stdout
        try: return json.loads(o)
        except Exception: time.sleep(5*(i+1))
    return {}
