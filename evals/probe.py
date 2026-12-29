"""Check native function calling using a synthetic request only."""
from concurrent.futures import ThreadPoolExecutor
from bench import HERE, agent, json

def probe(model):
    spec=dict(name='read_context',description='Read a document row',parameters=dict(type='object',properties={'row':dict(type='integer')},required=['row']))
    req=dict(model=model,tools=[dict(type='function',function=spec)],messages=[dict(role='user',content='Call read_context for row 2 now. Do not answer in text.')])
    try:
        msg,_=agent.complete(dict(req,max_completion_tokens=1200))
        call=msg['tool_calls'][0]['function']
        if call['name']=='read_context' and json.loads(call['arguments'])=={'row':2}:
            return 'verified'
        return 'Unexpected arguments'
    except Exception as e:
        return str(e)[:150]

if __name__=='__main__':
    cache=HERE/'private'/'support.json'
    previous=json.loads(cache.read_text()) if cache.exists() and '--retry' in __import__('sys').argv else {}
    models=[m for m in agent.models() if previous.get(m)!='verified']
    with ThreadPoolExecutor(max_workers=4) as pool:
        results=previous | dict(zip(models,pool.map(probe,models)))
    print(results)
    (HERE/'private').mkdir(exist_ok=True)
    (HERE/'private'/'support.json').write_text(json.dumps(results))
