from repere import D
import json
a=json.load(open(D/'v46.json'))
def selection(j):
 if j in (0,1):return False
 if j<=71 or j in (1433,1434,1445,1446,1447,1448,3643,3644,3645,3646,1408,1417,1424,1431):return True
 if j in range(574,596)or j in range(1261,1290) or j in range(1292,1340):
    return not a[j][0].startswith(('Corbeille','Pile composée','Doubleau','Ogives','Quatre maquettes'))
 if j in range(3962,3988) or j in [3723,3724,3730,3731,3732]: return True
 return False
liste={n for j,(n,c,l,m,b,*_)in enumerate(a)if l and selection(j)}
choeur=set()

