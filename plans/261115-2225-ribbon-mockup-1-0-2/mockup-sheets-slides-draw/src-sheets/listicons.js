const {APPS, CMD_BASE, GALLERIES, iconOf} = require('./data.js');
const need = new Set(); const missingCmd = [];
for (const [ak, a] of Object.entries(APPS)) {
  const CMD = Object.assign({}, CMD_BASE, a.cmd);
  const use = id => { if (['font','size','numfmt','|'].includes(id)) return; id = id.replace(/^\+/, ''); if (!CMD[id]) missingCmd.push(ak+':'+id); else need.add(iconOf(CMD[id])); };
  for (const t of Object.values(a.tabs)) { (t.quick||[]).forEach(use);
    for (const g of t.groups) { use(g.icon);
      for (const st of g.ladder) { if (st === 'C') continue; if (!g[st]) { missingCmd.push(ak+':'+g.id+':no '+st); continue; }
        for (const col of g[st]) { if (col[0]==='big') use(col[1]); else if (col[0]==='grid') col[1].forEach(use); else if (col[0].startsWith('rows')) col[1].forEach(r=>r.forEach(use)); else if (col[0]==='gal') { use(GALLERIES[col[1]].cmd); } } } } }
  ['newdoc','open','save','undo','redo','print','search'].forEach(use);
}
Object.values(GALLERIES).forEach(g => g.type==='icon' && g.tiles.forEach(t => need.add(t[1])));
console.log(JSON.stringify({icons:[...need].sort(), missingCmd}));
