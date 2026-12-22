// Node.js. Ejecuta el JS de la maqueta en un DOM mínimo para verificar los botones.
// No ejecuta un navegador ni valida el audio, CSS o gestos táctiles.
const fs=require('fs'),vm=require('vm'),path=require('path');
class Elemento{
 constructor(){this.children=[];this.style={};this.disabled=false;this.textContent=''}
 appendChild(e){this.children.push(e)}
 setAttribute(k,v){this[k]=v}
 add(e){this.children.push(e)}
 set innerHTML(v){this.children=[]}
 click(){if(!this.disabled)this.onclick()}
}
const nodos={},document={getElementById:(s)=>nodos[s]??=new Elemento(),createElement:()=>new Elemento()};
const file=fs.readFileSync(path.join(__dirname,'../Probar_Ruta_13.html'),'utf8');
const script=file.split('<script>')[1].split('</script>')[0];
const pruebas=`
if($('which').children.length!==140)throw Error('lista');
for(let j=0;j<all.length;j++){
 $('which').value=j;$('which').onchange({target:$('which')});
 if(trace()||clear)throw Error('inicio');
 $('hint').click();if(!L.moviles.includes(hint))throw Error('pista');
 grid.children[hint].click();
 if(!clear){$('undo').click();if(moves!==L.limite||ms.join()!=L.mascaras.join())throw Error('deshacer')}
 $('go').click();load(j);
 $('plus').click(); $('plus').click();if(moves!==L.limite+3)throw Error('extra');
 $('go').click();if(moves!==L.limite)throw Error('reinicio');
 for(let [i,k] of L.toques)for(let t=0;t<k;t++)grid.children[i].click();
 if(!clear||moves!==L.limite-L.minimo)throw Error('final '+j);
 $('go').click();if(idx!==(j+1)%140)throw Error('siguiente');
}
console.log('140 de 140 correctos. Selección, pista, deshacer si aplica, +3, reinicio, solución y siguiente.');
`;
vm.runInNewContext(script+pruebas,{document,Option:Elemento,console,setTimeout:()=>{}},{timeout:20000});
