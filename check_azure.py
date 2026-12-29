from agent import answer
docs=[dict(name='A'),dict(name='B')]
rows=[dict(k='edit',s='Policy',v=[dict(n=1,t='Keep logs 30 days'),dict(n=1,t='Keep logs 60 days')])]
if __name__=='__main__':
    result=answer(rows,docs,0,1,model='gpt-4.1')
    print(result['message'],[t['name'] for t in result['trace']])
    assert result['refs']==[0]
