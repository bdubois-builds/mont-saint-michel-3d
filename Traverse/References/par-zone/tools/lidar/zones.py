from zonelib import *
Z={}
if __name__=='__main__':
    # 1 pignon nord / transept nord / flanc nord de la nef
    Z['pignon-nord']=fig_zone('abbaye/exterieur/pignon-nord','lidar_pignon-nord','Pignon nord et bras nord du transept',(-32,14,-4,40),
      elev=[dict(hax=0,hmin=-32,hmax=14,zmin=60,zmax=112,depthax=1,sign=+1,dlim=(0,40),label='elevation vue du NORD (couleur = profondeur y)'),
            dict(hax=1,hmin=-4,hmax=40,zmin=60,zmax=112,depthax=0,sign=-1,dlim=(-20,-3),label='coupe vue de l\'OUEST, tranche x=-20..-3 (bras nord)')],extra={'Transept N':(-6.8,13.2)},vminmax=(80,112))
    # 2 flanc nord nef
    Z['nef-flanc-nord']=fig_zone('abbaye/exterieur/nef-flancs','lidar_flanc-nord-nef','Flanc nord de la nef (côté cloître)',(-48,-8,-8,32),
      elev=[dict(hax=0,hmin=-48,hmax=-8,zmin=60,zmax=105,depthax=1,sign=+1,dlim=(-8,32),label='elevation vue du NORD'),
            dict(hax=0,hmin=-48,hmax=-8,zmin=60,zmax=105,depthax=1,sign=-1,dlim=(-8,32),label='elevation vue du SUD')],vminmax=(75,105))
    # 3 Merveille face nord
    Z['merveille-face-nord']=fig_zone('abbaye/exterieur/merveille-faces','lidar_merveille-face-nord','La Merveille, face nord et rocher',(-30,60,8,70),
      elev=[dict(hax=0,hmin=-30,hmax=60,zmin=20,zmax=105,depthax=1,sign=+1,dlim=(8,70),res=0.25,hfill=40,label='elevation vue du NORD (couleur = profondeur y)'),
            dict(hax=1,hmin=8,hmax=70,zmin=20,zmax=105,depthax=0,sign=-1,dlim=(0,12),res=0.25,hfill=40,label='coupe x=0..12 vue de l\'OUEST')],extra={'La Merveille (OSM)':(0.9,24.7)},cls_panel=False)
    # 4 tourelle d'escalier
    Z['tourelle-escalier']=fig_zone('abbaye/exterieur/tourelle-escalier','lidar_tourelle-escalier','Base de la tour de la croisée, angle sud-ouest (tourelle d\'escalier)',(-20,8,-20,8),
      elev=[dict(hax=0,hmin=-20,hmax=8,zmin=75,zmax=125,depthax=1,sign=-1,dlim=(-20,8),label='elevation vue du SUD'),
            dict(hax=1,hmin=-20,hmax=8,zmin=75,zmax=125,depthax=0,sign=-1,dlim=(-20,8),label='elevation vue de l\'OUEST')],vminmax=(80,125))
    json.dump(Z,open('/workspace/msm-lidar/metrics_abbaye.json','w'),ensure_ascii=False,indent=1)
    for k,v in Z.items():
        print(k,v['points'],v['verticalite'],v['pts_par_m2_emprise'])
