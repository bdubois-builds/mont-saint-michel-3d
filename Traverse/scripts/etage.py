def etage(u,v):
    """Hauteur dans l'espace libre, en mètres. Marges pour les colonnes, le mobilier et les murs."""
    if 17.37<=u<=49.19 and .12<=v<=6.89:
        if 42.62<u<47.79 and 2.796<v<4.201:return
        return 0.,'Réfectoire des moines'
    if 12.8<=u<=17.67 and 3.073<=v<=3.905:return 0.,'Passage du réfectoire'
    d=min((v+7.695-(u+9.878)*.080265)*.996795,
          11.227-u,7.620-.000806*u-v,u+9.859-.002415*v)
    if -2.224<=d<=-.404:return 0.,'Cloître de la Merveille'
    if d>=.894:
        return (.294 if d<1.18 else .397),'Jardin du cloître'
    x=u-4.6865;y=v+6.51435
    if -.51<d<1.13 and abs(.997*x+.08*y)<.142 and abs(y)<1.20:
        return (0. if d<-.20 else .146 if d<.244 else .294),'Marches du jardin'
