import json,yaml,copy,subprocess
from pathlib import Path
from jsonschema import Draft202012Validator,FormatChecker
P=Path(__file__).resolve().parent
doc=yaml.safe_load((P/'openapi.yaml').read_text())
def resolve(x):
 if isinstance(x,list):return [resolve(k) for k in x]
 if isinstance(x,dict):
  if '$ref' in x:
   v=doc
   for k in x['$ref'][2:].split('/'):v=v[k]
   return resolve(v)
  return {k:resolve(v) for k,v in x.items()}
 return x
resolved=resolve(doc)
n=0
for k,s in resolved['components']['schemas'].items():
 Draft202012Validator.check_schema(s)
 if 'example' in s:
  Draft202012Validator(s,format_checker=FormatChecker()).validate(s['example'])
  n+=1
for path,item in resolved['paths'].items():
 for method,op in item.items():
  for code,result in op['responses'].items():
   for media,c in result.get('content',{}).items():
    if 'example' in c:
     Draft202012Validator(c['schema'],format_checker=FormatChecker()).validate(c['example'])
     n+=1
print('JSON Schema: перевірено',n,'прикладів без помилок')
script=r"""
import fs from 'node:fs';
import coverage from './functions/designCoverage.js';
import post from './functions/postCreatesResource.js';
import paging from './functions/pagedCollections.js';
import clients from './functions/clientErrors.js';
import problems from './functions/problemDetails.js';
const d=JSON.parse(fs.readFileSync(0,'utf8'));
const checks=[...coverage(d.paths),...clients(d)];
for(const [p,item] of Object.entries(d.paths)){
  checks.push(...post(item,{}, {path:['paths',p]}));
  for (const [m,op] of Object.entries(item)){
    if(m==='get')checks.push(...paging(op,{}, {path:['paths',p,m]}));
    checks.push(...problems(op.responses,{}, {path:['paths',p,m,'responses']}));
  }
}
console.log('Перевірка п’яти функцій правил курсу:',checks.length,'помилок');
if(checks.length){console.log(checks);process.exit(1)}
const bad=structuredClone(d); const created=bad.paths['/rooms'].post;
created.responses['200']=created.responses['201']; delete created.responses['201'];
console.log('Навмисна заміна 201 на 200:',post(bad.paths['/rooms'],{},{path:['paths','/rooms']}).length,'помилка (копія специфікації)');
const verb=/\/(get|create|update|delete|remove|add|list|fetch|save|edit|new)([-/]|$)/;
console.log('Навмисний маршрут /create-room:',verb.test('/create-room')?'виявлено дієслово':'не виявлено');
"""
res=subprocess.run(['node','--input-type=module','-e',script],cwd=P,input=json.dumps(resolved),text=True,capture_output=True)
print(res.stdout,res.stderr);res.check_returncode()
# Validate course regexp for all actual paths.
import re
for path,item in resolved['paths'].items():
 assert re.fullmatch(r'(/([a-z0-9]+(-[a-z0-9]+)*|\{[a-z][a-zA-Z0-9]*\}))+$',path),path
 assert not re.search(r'/(get|create|update|delete|remove|add|list|fetch|save|edit|new)([-/]|$)',path),path
 for method,op in item.items():
  assert op['summary'] and op['operationId'] and op['tags']
  if method=='delete':assert '204' in op['responses']
print('Перевірено URI, summary, operationId, tags і DELETE: успішно')
