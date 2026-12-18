import json
from repere import D
a=json.loads((D/'v46.json').read_text())
lots=[9,10,11,12,13,23,25,26,33,35,36,45,49,1036,1261,1269,1270,1380,3643,3645,3723,3728,3730,3731,3732,3962,3963,*range(3982,3988)]
def selection(j,n,b):
    if j in lots:return True
    if j<=70 and j not in [1,3]:return True
    if j in (1,359):return True
    return (b[0]<-14 and b[1]<25 and b[3]>-67 and b[4]>-35 and b[5]>78.2 and b[2]<109 and j<4060)
liste=[n for j,(n,c,l,m,b,*_)in enumerate(a) if selection(j,n,b) and l>0]

# Profondeur de champ par l'ouverture du portail. Pour les deux vues dans l'axe,
# conserver les volumes du transept et les fermetures orientales de l'église.
choeur={a[j][0] for j in [*range(1282,1290),1332,1333,1408,1424,1431,1484,1502,1503] if a[j][2] and a[j][0] not in liste}
