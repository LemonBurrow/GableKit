'use strict';
// Fixed, public code only. The interpreter receives JSON data, never source strings from the UI.
const base='https://cdn.jsdelivr.net/pyodide/v0.29.3/full/';
async function start(){
  importScripts(base+'pyodide.js');
  const [py,res]=await Promise.all([
    loadPyodide({indexURL:base,packages:['pillow']}),fetch('core-0.2.1.zip')
  ]);
  if(!res.ok||py.version!=='0.29.3')throw Error();
  py.unpackArchive(await res.arrayBuffer(),'zip',{extractDir:'/app'});
  py.runPython(`
import sys,json,base64,PIL
sys.path.insert(0,'/app/web/gablekit')
import studio,gablekit
assert PIL.__version__=='11.3.0' and gablekit.__version__=='0.2.1'
def build(raw):
    data=json.loads(raw)
    if 'design' in data:
        d=json.loads(data['design'])
        original=gablekit.replay(d)
        spec={k:d[k] for k in ('seed','door','lot','recipe','world','form','covering') if k in d}
        spec.setdefault('world','timber')
        item=studio.render(spec)
        item.update(legacy=base64.b64decode(item['png'])!=original or 'form' not in d,
                    design=data['design'],png=base64.b64encode(original).decode())
        return dict(items=[item],notes=[])
    fixed=data.get('fixed')
    try:
        spec,notes=(data['spec'],[]) if 'spec' in data else studio.interpret(data['prompt'],fixed)
    except studio.NeedsCustom:
        return dict(needsCustom=True)
    count=data.get('count',1)
    if count not in (1,3) or not 0<=spec['seed']<=2**53-count:
        raise ValueError()
    if fixed:
        spec.update(fixed)
    else:
        for k in ('form','covering'):
            if data.get(k,'auto')!='auto':spec[k]=data[k]
    items=[]
    for i in range(count):
        option=dict(spec,seed=spec['seed']+i)
        if i and 'spec' not in data:option['door']=1 if i==1 else spec['lot'][0]-2
        items.append(studio.render(option))
    return dict(items=items,notes=notes)
def invoke(raw):
    try:return json.dumps(build(raw),ensure_ascii=False)
    except (TypeError,KeyError,IndexError,ValueError,ArithmeticError,RecursionError):
        return '{"invalid":true}'
`);
  const invoke=py.globals.get('invoke');
  self.onmessage=({data:{id,input}})=>{
    try {postMessage({id,result:JSON.parse(invoke(JSON.stringify(input)))})}
    catch {postMessage({id,failed:true})}
  };
  postMessage({ready:true});
}
start().catch(()=>postMessage({failed:true}));
