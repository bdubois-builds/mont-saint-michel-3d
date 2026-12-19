import json,numpy as np
class GLB:

    def __init__(self,path):
        self.path=path
        with open(path,'rb') as f:
            f.seek(12);n=int.from_bytes(f.read(4),'little')
            f.seek(20)
            self.json=json.loads(f.read(n))
            self.offset=f.tell()+8
    def acc(self,i):
        a=self.json['accessors'][i];b=self.json['bufferViews'][a['bufferView']]
        offset=self.offset + b.get('byteOffset',0)+a.get('byteOffset',0)
        shape=(a['count'],) if a['type']=='SCALAR' else (a['count'],int(a['type'][-1]))
        return np.memmap(self.path,{5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],mode='r',shape=shape,offset=offset)
    def chunks(self):
        for mesh in self.json['meshes']:
            for prim in mesh['primitives']:
                yield self.acc(prim['attributes']['POSITION']),self.acc(prim['indices']).reshape(-1,3)



M=np.array([[0.9912210949506641, 0.05659347669111735, 0.0012971888418600165, 122.18846572454511], [-0.05660239148736664, 0.9911865077592192, 0.008321027104056697, 65.49466508250892], [-0.0008207196783229601, -0.00838144439625448, 0.9928005042238427, 10.642920740414517], [0.0, 0.0, 0.0, 1.0]])
