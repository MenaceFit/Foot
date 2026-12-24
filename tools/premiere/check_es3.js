// node check_es3.js host.jsx (needs acorn). Strict check for Adobe's ES3 engine: reserved words even as names, nested ?:, mixed &&/|| .
const a=require('acorn'),fs=require('fs');const s=fs.readFileSync(process.argv[2],'utf8');let bad=0;const say=(n,m)=>{bad++;console.log('L'+s.slice(0,n).split('\n').length,m)};
const R=new Set('abstract boolean break byte case catch char class const continue debugger default delete do double else enum export extends false final finally float for function goto if implements import in instanceof int interface long native new null package private protected public return short static super switch synchronized this throw throws transient true try typeof var void volatile while with'.split(' '));
for(const t of a.tokenizer(s,{ecmaVersion:3}))0;
const T=a.parse(s,{ecmaVersion:3,preserveParens:true});(function w(n,p){if(!n||typeof n.type!='string')return;
if(n.type=='Property'&&n.key.type=='Identifier'&&R.has(n.key.name))say(n.start,'mot réservé en clé : '+n.key.name);
if(n.type=='MemberExpression'&&!n.computed&&R.has(n.property.name))say(n.start,'mot réservé en propriété : .'+n.property.name);
if(n.type=='Identifier'&&R.has(n.name)&&p.type!='Property'&&p.type!='MemberExpression')say(n.start,'mot réservé : '+n.name);
if(n.type=='ConditionalExpression'&&[n.test,n.consequent,n.alternate].some(x=>x.type=='ConditionalExpression'))say(n.start,'?: imbriqué');
if(n.type=='LogicalExpression'&&[n.left,n.right].some(x=>x.type=='LogicalExpression'&&x.operator!=n.operator))say(n.start,'&& et || mélangés');
for(const k in n){const v=n[k];Array.isArray(v)?v.forEach(x=>w(x,n)):v&&v.type&&w(v,n)}})(T,{});
console.log(bad?bad+' problèmes':'propre','| non-ASCII :',(s.match(/[^\x00-\x7f]/g)||[]).length);
