import json, math, re, argparse
from pathlib import Path
from collections import Counter

def train():
    return json.loads(Path(__file__).with_name('model.json').read_text(encoding='utf-8'))

def classify(model,message):
    tokens=re.findall(r'(?u)\b\w\w+\b',message.lower())
    terms=tokens+[' '.join(pair) for pair in zip(tokens,tokens[1:])]
    counts=Counter(model['vocabulary'][t] for t in terms if t in model['vocabulary'])
    values={i:n*model['idf'][i] for i,n in counts.items()}
    norm=math.sqrt(sum(v*v for v in values.values())) or 1
    score=model['bias']+sum(v/norm*model['weights'][i] for i,v in values.items())
    p=1/(1+math.exp(-max(-700,min(700,score))))
    return {'label':'phishing' if p>=.5 else 'legitimate','phishing_score':p,'matched_features':len(values)}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('message');print(classify(train(),parser.parse_args().message))
