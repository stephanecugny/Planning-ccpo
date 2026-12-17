// Faux client Supabase : aucune donnée réelle n'est lue ni écrite
window.__store={id:1,data:{routes:['Tournée A','Tournée B'],vehicles:['Camion 1'],drivers:['Dupont'],loaders:['Martin','Durand'],agents:['Dupont','Martin','Durand'],assignments:[],messages:{},maintenance:[]}};
window.__calls=[];
window.supabase={createClient(){function q(t){const c={select(){return c},eq(){return c},
 single(){__calls.push(['select',t]);return Promise.resolve({data:{data:structuredClone(__store.data)},error:null})},
 upsert(row){__calls.push(['upsert',t]);__store.data=structuredClone(row.data);return Promise.resolve({error:null})}};return c}
 return {from:q,auth:{signInWithPassword(c){__calls.push(['login',c.email]);return Promise.resolve({error:c.password==='ok'?null:{message:'bad'}})},signOut(){return Promise.resolve({})}}}}};
