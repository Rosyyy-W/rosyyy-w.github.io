"""Download only public site content; preserve bundled data on network failure."""
import json
from pathlib import Path
from urllib.request import Request,urlopen
p=Path('site/data.json')
try:
    with urlopen(Request('https://rabbithole-ai-web.vercel.app/api/reading-snapshot',headers={'User-Agent':'RabbitHole-Pages/1.0'}),timeout=30) as response:
        payload=response.read(2_000_001)
    if len(payload)>2_000_000:raise ValueError('Snapshot exceeds limit')
    data=json.loads(payload)
    assert isinstance(data['items'],list) and data['items'] and len(data['items'])<=100
    assert isinstance(data['guides'],dict) and isinstance(data['editorial']['milestones'],list)
    assert isinstance(data.get('background'),list), 'Older snapshot schema; retain complete bundled snapshot'
    assert isinstance(data['updatedAt'],str)
    for x in data['items']:assert all(isinstance(x[k],str) for k in ['id','title','excerpt','url','kind','publishedAt','source'])
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print('Updated public reading snapshot:',len(data['items']),'articles')
except Exception as error:
    if not p.exists():raise
    print('Public source unavailable; using bundled snapshot:',type(error).__name__)
    assert json.loads(p.read_text())['items']
